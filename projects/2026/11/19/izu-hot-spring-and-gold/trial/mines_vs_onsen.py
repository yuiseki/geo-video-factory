"""Distance from each mineral deposit to the nearest hot spring, by commodity, for the whole of Japan.

Data: tmp/.cache/gsj-mine-localities/localities.csv (GSJ「国内の鉱床・鉱徴地に関する位置データ集」, made by
fetch_gsj_mines.py) and tmp/.cache/osm-onsen/onsen_260831.csv (OSM hot springs and bath houses, made by osm_onsen.py).
Method: haversine distance to the nearest OSM onsen feature (natural=hot_spring kept apart from all features);
median and share within 2 km / 5 km per commodity. A control: the same for random land points is NOT made here,
so read the commodities against each other, not against "chance".
Usage: systemd-run --user --scope -q -p MemoryMax=4G -p MemorySwapMax=0 -p CPUQuota=200% -- \
  uv run --no-project --with numpy --with scipy python trial/mines_vs_onsen.py
"""
import csv, collections, json, pathlib
import numpy as np
from scipy.spatial import cKDTree

REPO = pathlib.Path(__file__).resolve().parents[6]
M = list(csv.DictReader(open(REPO / 'tmp/.cache/gsj-mine-localities/localities.csv', encoding='utf-8')))
O = list(csv.DictReader(open(REPO / 'tmp/.cache/osm-onsen/onsen_260831.csv', encoding='utf-8')))


def xyz(lon, lat):
    lon, lat = np.radians(lon), np.radians(lat)
    return np.c_[np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)]


def tree(rows):
    a = np.array([(float(r['lon']), float(r['lat'])) for r in rows])
    return cKDTree(xyz(a[:, 0], a[:, 1]))


springs = [r for r in O if r['natural'] == 'hot_spring']
T_all, T_spring = tree(O), tree(springs)
m = [r for r in M if r['longitude'] and r['latitude']]
p = xyz(np.array([float(r['longitude']) for r in m]), np.array([float(r['latitude']) for r in m]))
km = lambda chord: 2 * 6371.0088 * np.arcsin(np.clip(chord / 2, 0, 1))
d_all, d_spring = km(T_all.query(p)[0]), km(T_spring.query(p)[0])
by = collections.defaultdict(list)
for r, a, b in zip(m, d_all, d_spring):
    by[r['mineral_j']].append((a, b))
out = {'onsen_features': len(O), 'hot_springs': len(springs), 'deposits': len(m), 'by_mineral': {}}
rows = []
for k, v in by.items():
    v = np.array(v)
    rows.append((k, len(v), float(np.median(v[:, 0])), float((v[:, 0] <= 2).mean()), float((v[:, 0] <= 5).mean()), float(np.median(v[:, 1])), float((v[:, 1] <= 5).mean())))
v = np.c_[d_all, d_spring]
rows.append(('全部', len(v), float(np.median(v[:, 0])), float((v[:, 0] <= 2).mean()), float((v[:, 0] <= 5).mean()), float(np.median(v[:, 1])), float((v[:, 1] <= 5).mean())))
rows.sort(key=lambda r: r[2])
for r in rows:
    if r[1] >= 100:
        print(f"{r[0]:<10} n={r[1]:5d}  温泉の地物まで 中央値 {r[2]:5.1f} km  2km以内 {r[3]*100:4.1f}%  5km以内 {r[4]*100:4.1f}%  源泉まで 中央値 {r[5]:5.1f} km  5km以内 {r[6]*100:4.1f}%")
    out['by_mineral'][r[0]] = dict(n=r[1], median_km=round(r[2], 2), within2=round(r[3], 4), within5=round(r[4], 4), median_spring_km=round(r[5], 2), spring_within5=round(r[6], 4))
(pathlib.Path(__file__).parent / 'mines_vs_onsen.json').write_text(json.dumps(out, ensure_ascii=False, indent=1))
