"""日本の海岸線を OSM の natural=coastline で測り、物差し (divider) を変えて測り直す。

データ:
  - OSM 日本の抽出 japan-260831.osm.pbf (/sata_hdd_24tb/hf_data/__published/osm-japan-src-2026-08/data/)
    planet_osm_line.parquet は osm2pgsql の既定で coastline を落としているので、PBF から取り直す。
      osmium tags-filter -O -o $CACHE/coast.osm.pbf japan-260831.osm.pbf w/natural=coastline
      osmium export -O -f geojsonseq -o $CACHE/coast.geojsonseq $CACHE/coast.osm.pbf \
          --geometry-types=linestring,polygon -a id
    (閉じた way は LineString と MultiPolygon の両方で出るので LineString だけを使う)
  - 都道府県の境界 jp-admin-2026-09/data/prefectures.parquet (way を 40 頂点ごとに切り、
    中央の頂点に最も近い都道府県へ割り当てる)

方法:
  1. 総延長: pyproj.Geod (WGS84 楕円体) で各 way の測地線長を足す。
  2. 物差し: shapely.linemerge でつないだ線ごとに、線の bbox の中心を原点にした正距方位図法へ移し、
     コンパス (divider) 法で歩く。長さ = 歩数 x r + 最後の端までの残り。閉じた島は r が島より大きいと 0 になる。
  3. 都道府県別の総延長と物差し別の長さ、log-log の傾きからフラクタル次元 D = 1 - slope。

使い方:
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    uv run --no-project --with shapely --with pyproj --with numba --with pyarrow --with numpy \
    python -I trial/measure_coast.py <cache_dir> <out_dir>
出力: <out_dir>/coast_by_pref.json, coast_rulers.json
"""
import json
import sys
from collections import defaultdict

import numpy as np
import pyarrow.parquet as pq
import shapely
from numba import njit
from pyproj import Geod, Transformer
from shapely.ops import linemerge

CACHE, OUT = sys.argv[1], sys.argv[2]
PREF = "/sata_hdd_24tb/hf_data/__published/jp-admin-2026-09/data/prefectures.parquet"
RULERS = [10, 30, 100, 300, 1000, 3000, 10000, 30000, 100000]
geod = Geod(ellps="WGS84")

lines = []
for raw in open(f"{CACHE}/coast.geojsonseq"):
    f = json.loads(raw.lstrip("\x1e"))
    if f["geometry"]["type"] == "LineString":
        lines.append(np.asarray(f["geometry"]["coordinates"], dtype=float))
print("ways", len(lines), "vertices", sum(len(c) for c in lines), flush=True)

# 都道府県
t = pq.read_table(PREF, columns=["pref", "geometry"])
prefs = t.column("pref").to_pylist()
pgeoms = shapely.from_wkb(t.column("geometry").to_pylist())
# 最寄りの計算を速くするため、県の形を約 100 m で簡略化する (割り当てにだけ使う)
pgeoms = shapely.simplify(pgeoms, 0.001)
print("prefs simplified", shapely.get_num_coordinates(pgeoms).sum(), flush=True)
tree = shapely.STRtree(pgeoms)

# 1. 総延長 (測地線) と都道府県別
CH = 40
chunk_len, chunk_pt = [], []
for c in lines:
    for s in range(0, len(c) - 1, CH):
        seg = c[s : s + CH + 1]
        chunk_len.append(geod.line_length(seg[:, 0], seg[:, 1]))
        chunk_pt.append(seg[len(seg) // 2])
chunk_len = np.array(chunk_len)
pts = shapely.points(np.array(chunk_pt))
idx = tree.query_nearest(pts, max_distance=0.5, all_matches=False, return_distance=False)
assign = np.full(len(pts), -1)
assign[idx[0]] = idx[1]
total = chunk_len.sum()
by_pref = defaultdict(float)
for a, L in zip(assign, chunk_len):
    by_pref[prefs[a] if a >= 0 else "(どの県にも近くない)"] += L
# 北方四島の目安 (東経 145.4 度より東、北緯 43.3 度より北、または国後の範囲)
nb = 0.0
for c in lines:
    m = c.mean(axis=0)
    if (m[0] > 145.4 and m[1] > 43.35) or (145.2 < m[0] and m[1] > 43.6 and m[0] < 146.2 and m[1] < 44.6):
        nb += geod.line_length(c[:, 0], c[:, 1])
seglen_all = np.concatenate([np.array(geod.inv(c[:-1, 0], c[:-1, 1], c[1:, 0], c[1:, 1])[2]) for c in lines])
res = {
    "total_km": total / 1000,
    "northern_territories_like_km": nb / 1000,
    "vertex_spacing_m": {"median": float(np.median(seglen_all)), "mean": float(seglen_all.mean()),
                         "p90": float(np.percentile(seglen_all, 90))},
    "by_pref_km": dict(sorted(((k, v / 1000) for k, v in by_pref.items()), key=lambda x: -x[1])),
}
json.dump(res, open(f"{OUT}/coast_by_pref.json", "w"), ensure_ascii=False, indent=1)
print("total km", total / 1000, "northern", nb / 1000, flush=True)


# 2. 物差し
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
        disc = B * B - 4 * A * Cc
        if disc < 0:
            disc = 0.0
        tt = (-B + np.sqrt(disc)) / (2 * A)
        ax, ay = bx + tt * dx, by + tt * dy
        cnt += 1
        i = j


merged = linemerge(shapely.multilinestrings([shapely.linestrings(c) for c in lines]))
parts = list(merged.geoms) if hasattr(merged, "geoms") else [merged]
print("merged parts", len(parts), "closed", sum(p.is_closed for p in parts))
ruler_total = np.zeros(len(RULERS))
ruler_pref = defaultdict(lambda: np.zeros(len(RULERS)))
part_info = []
for p in parts:
    c = np.asarray(p.coords)
    lon0, lat0 = (c[:, 0].min() + c[:, 0].max()) / 2, (c[:, 1].min() + c[:, 1].max()) / 2
    tr = Transformer.from_crs("EPSG:4326", f"+proj=aeqd +lat_0={lat0} +lon_0={lon0} +ellps=WGS84", always_xy=True)
    x, y = tr.transform(c[:, 0], c[:, 1])
    x, y = np.ascontiguousarray(x), np.ascontiguousarray(y)
    vals = np.array([walk(x, y, float(r)) for r in RULERS])
    # 線の中央の点で都道府県を決める (線ごと。県境をまたぐ長い線は代表点の県になる)
    mid = c[len(c) // 2]
    k = tree.query_nearest(shapely.points(mid), max_distance=0.5, return_distance=False)
    pname = prefs[k[0]] if len(k) else "(なし)"
    ruler_total += vals
    ruler_pref[pname] += vals
    part_info.append((pname, float(vals[0]), bool(p.is_closed), float(lon0), float(lat0)))
part_info.sort(key=lambda x: -x[1])
out = {
    "rulers_m": RULERS,
    "total_km": (ruler_total / 1000).tolist(),
    "by_pref_km": {k: (v / 1000).tolist() for k, v in ruler_pref.items()},
    "n_parts": len(parts),
    "n_closed": int(sum(p.is_closed for p in parts)),
    "top_parts": part_info[:30],
    "parts_over_100m_closed": int(sum(1 for q in part_info if q[2] and q[1] >= 100)),
}
json.dump(out, open(f"{OUT}/coast_rulers.json", "w"), ensure_ascii=False, indent=1)
for r, v in zip(RULERS, ruler_total):
    print(r, round(v / 1000))
