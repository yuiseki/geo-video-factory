"""都道府県ごとに、海岸線を物差し (divider) で測り直し、ぎざぎざの度合い (フラクタル次元) を出す。

measure_coast.py の物差しは、つないだ線 (島の輪) ごとに県を 1 つ決めていたため、本州の輪
(約 1.1 万 km) が丸ごと 1 県に入ってしまった。ここでは輪を県の境で切ってから測る。

データ: <cache_dir>/coast.geojsonseq (measure_coast.py の docstring の osmium 手順)、
        jp-admin-2026-09 の prefectures.parquet (約 100 m で簡略化した頂点の cKDTree で最寄りの県を決める)
方法:
  1. LineString の way を shapely.linemerge で輪にする。
  2. 輪の頂点を 20 個ずつの塊に分け、塊の中央の頂点に最も近い県をその塊の県とする。
  3. 同じ県が続く区間ごとに切り、区間の中心を原点にした正距方位図法でコンパス法で歩く
     (長さ = 歩数 x r + 区間の終わりまでの残り)。輪が 1 県だけなら輪のまま歩く。
  4. 県ごとに足し、100 m から 10 km の log-log の傾きで D = 1 - slope。
  5. 本州、北海道、九州、四国の本島の輪の長さも出す (輪の中で 10 m の長さが大きい順に上位)。
使い方:
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    uv run --no-project --with shapely --with pyproj --with numba --with scipy --with pyarrow --with numpy \
    python -I trial/pref_rulers.py <cache_dir> <out_dir>
出力: <out_dir>/pref_rulers.json
"""
import json
import sys
from collections import defaultdict

import numpy as np
import pyarrow.parquet as pq
import shapely
from numba import njit
from pyproj import Transformer
from shapely.ops import linemerge


def pref_labeler(path):
    """県の形の頂点 (約 100 m で簡略化) を cKDTree に入れ、最も近い頂点の県を返す関数を作る。"""
    import pyarrow.parquet as _pq
    from scipy.spatial import cKDTree as _K
    _t = _pq.read_table(path, columns=["pref", "geometry"])
    _names = _t.column("pref").to_pylist()
    _g = shapely.simplify(shapely.from_wkb(_t.column("geometry").to_pylist()), 0.001)
    _xy, _ix = shapely.get_coordinates(_g, return_index=True)
    _tree = _K(_xy * [np.cos(np.radians(36)), 1.0])
    def lab(pts):
        _, j = _tree.query(np.asarray(pts) * [np.cos(np.radians(36)), 1.0], k=1, workers=2)
        return _ix[j]
    return _names, lab


CACHE, OUT = sys.argv[1], sys.argv[2]
PREF = "/sata_hdd_24tb/hf_data/__published/jp-admin-2026-09/data/prefectures.parquet"
RULERS = [10, 30, 100, 300, 1000, 3000, 10000, 30000, 100000]


@njit(cache=True)
def walk(x, y, r):
    ax, ay = x[0], y[0]
    n = len(x)
    i = 1
    cnt = 0
    while True:
        j = i
        while j < n and (x[j] - ax) ** 2 + (y[j] - ay) ** 2 < r * r:
            j += 1
        if j >= n:
            return cnt * r + np.sqrt((x[n - 1] - ax) ** 2 + (y[n - 1] - ay) ** 2)
        bx, by = x[j - 1], y[j - 1]
        dx, dy = x[j] - bx, y[j] - by
        fx, fy = bx - ax, by - ay
        A = dx * dx + dy * dy
        B = 2 * (fx * dx + fy * dy)
        Cc = fx * fx + fy * fy - r * r
        disc = max(B * B - 4 * A * Cc, 0.0)
        tt = (-B + np.sqrt(disc)) / (2 * A)
        ax, ay = bx + tt * dx, by + tt * dy
        cnt += 1
        i = j


def measure(c):
    lon0, lat0 = (c[:, 0].min() + c[:, 0].max()) / 2, (c[:, 1].min() + c[:, 1].max()) / 2
    tr = Transformer.from_crs("EPSG:4326", f"+proj=aeqd +lat_0={lat0} +lon_0={lon0} +ellps=WGS84", always_xy=True)
    x, y = tr.transform(c[:, 0], c[:, 1])
    x, y = np.ascontiguousarray(x), np.ascontiguousarray(y)
    return np.array([walk(x, y, float(r)) for r in RULERS])


lines = []
for raw in open(f"{CACHE}/coast.geojsonseq"):
    f = json.loads(raw.lstrip("\x1e"))
    if f["geometry"]["type"] == "LineString":
        lines.append(shapely.linestrings(f["geometry"]["coordinates"]))
merged = linemerge(shapely.multilinestrings(lines))
rings = [np.asarray(p.coords) for p in merged.geoms]
print("rings", len(rings), flush=True)

prefs, labeler = pref_labeler(PREF)

CH = 20
mids, owner = [], []
for ri, c in enumerate(rings):
    for s in range(0, len(c), CH):
        mids.append(c[min(s + CH // 2, len(c) - 1)])
        owner.append(ri)
lab = labeler(np.array(mids))
print("assigned", flush=True)

by_pref = defaultdict(lambda: np.zeros(len(RULERS)))
ring_tot = []
pos = 0
for ri, c in enumerate(rings):
    nch = (len(c) + CH - 1) // CH
    L = lab[pos : pos + nch]
    pos += nch
    if (L == L[0]).all():
        v = measure(c)
        by_pref[prefs[L[0]] if L[0] >= 0 else "(なし)"] += v
        ring_tot.append((float(v[0]), [prefs[L[0]]], float(c[:, 0].mean()), float(c[:, 1].mean())))
        continue
    # 県が変わる塊の境で切る (輪の始点が県の途中でもよい、端の切れ目は 1 か所増えるだけ)
    vlab = np.repeat(L, CH)[: len(c)]
    cuts = np.flatnonzero(np.diff(vlab)) + 1
    starts = np.concatenate([[0], cuts])
    ends = np.concatenate([cuts, [len(c) - 1]])
    tot10 = 0.0
    names = set()
    for s, e in zip(starts, ends):
        seg = c[s : e + 1]
        if len(seg) < 2:
            continue
        v = measure(seg)
        name = prefs[vlab[s]] if vlab[s] >= 0 else "(なし)"
        by_pref[name] += v
        names.add(name)
        tot10 += v[0]
    ring_tot.append((tot10, sorted(names), float(c[:, 0].mean()), float(c[:, 1].mean())))

ring_tot.sort(key=lambda r: -r[0])
lr = np.log10(RULERS)
res = {"rulers_m": RULERS, "by_pref_km": {}, "top_rings": [(round(a / 1000, 1), b[:6], round(x, 2), round(y, 2)) for a, b, x, y in ring_tot[:15]]}
for k, v in sorted(by_pref.items(), key=lambda kv: -kv[1][0]):
    D = 1 - np.polyfit(lr[2:7], np.log10(np.maximum(v[2:7], 1e-6)), 1)[0]
    res["by_pref_km"][k] = {"km": [round(x / 1000, 1) for x in v], "D_100m_10km": round(float(D), 3),
                            "ratio_100m_over_10km": round(float(v[2] / v[6]), 2) if v[6] > 0 else None}
tot = sum(by_pref.values())
res["total_km"] = [round(x / 1000, 1) for x in tot]
json.dump(res, open(f"{OUT}/pref_rulers.json", "w"), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False)[:3000])
