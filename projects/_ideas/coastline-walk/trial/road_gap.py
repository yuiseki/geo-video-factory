"""海岸線のどれだけが、道 (OSM の highway) から遠いかを見積もる。

データ:
  - 海岸線: <cache_dir>/coast.geojsonseq (measure_coast.py の docstring の osmium 手順で作る)
  - 道: osm-japan-src-2026-08 の planet_osm_line.parquet (highway が空でない線、EPSG:3857)
方法:
  1. 道の頂点 (DuckDB spatial に ST_Segmentize が無いので頂点だけ) を 3857 の 100 単位 (実距離 約 80 m) のマスに丸めて重複を落とす。頂点の間が 1 km を超える道 (長い直線、橋、トンネル) では「遠い」を多めに数えうる。
  2. 海岸線を 3857 に移し、約 250 m ごとに点を取る (各点は 250 m の海岸を代表する)。
  3. cKDTree で各点から最も近い道のマスまでの距離を出し、緯度で実距離に直す (x cos(lat))。
  4. 「全部の道」と「車の道 (path、footway、steps、track、cycleway、bridleway を除く)」の 2 通り。
  5. 道から 1 km 以上離れた海岸の延長を、都道府県 (最寄り) と 0.5 度のマスごとに出す。
使い方:
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    uv run --no-project --with 'duckdb>=1.5.5' --with scipy --with shapely --with pyarrow --with numpy \
    python -I trial/road_gap.py <cache_dir> <out_dir>
出力: <out_dir>/road_gap.json
"""
import json
import os
import sys
from collections import Counter, defaultdict

import duckdb
import numpy as np
import pyarrow.parquet as pq
import shapely
from scipy.spatial import cKDTree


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
LINE = "/sata_hdd_24tb/hf_data/__published/osm-japan-src-2026-08/data/parquet/planet_osm_line.parquet"
PREF = "/sata_hdd_24tb/hf_data/__published/jp-admin-2026-09/data/prefectures.parquet"
R = 6378137.0
FOOT = "('path','footway','steps','track','cycleway','bridleway','pedestrian','corridor','via_ferrata')"

cells = {}
for kind, cond in [("all", "highway is not null"), ("car", f"highway is not null and highway not in {FOOT}")]:
    fn = f"{CACHE}/roadcells_{kind}.parquet"
    if not os.path.exists(fn):
        con = duckdb.connect()
        con.execute("install spatial; load spatial; set memory_limit='3GB'; set threads=2")
        con.execute(f"""copy (
          with p as (select unnest(st_dump(st_points(way))).geom g from '{LINE}' where {cond})
          select distinct floor(st_x(g)/100)::int cx, floor(st_y(g)/100)::int cy from p
        ) to '{fn}'""")
    t = pq.read_table(fn)
    cells[kind] = np.column_stack([t.column("cx").to_numpy() * 100 + 50, t.column("cy").to_numpy() * 100 + 50]).astype(float)
    print(kind, "cells", len(cells[kind]))

# 海岸線の点 (約 250 m ごと)
pts = []
for raw in open(f"{CACHE}/coast.geojsonseq"):
    f = json.loads(raw.lstrip("\x1e"))
    if f["geometry"]["type"] != "LineString":
        continue
    c = np.asarray(f["geometry"]["coordinates"], dtype=float)
    lat = np.radians(c[:, 1])
    x = R * np.radians(c[:, 0])
    y = R * np.log(np.tan(np.pi / 4 + lat / 2))
    k = np.cos(lat)  # 3857 の 1 単位の実距離
    d = np.hypot(np.diff(x), np.diff(y)) * (k[:-1] + k[1:]) / 2
    cum = np.concatenate([[0], np.cumsum(d)])
    L = cum[-1]
    if L <= 0:
        continue
    s = np.arange(125, L, 250) if L > 250 else np.array([L / 2])
    xs, ys = np.interp(s, cum, x), np.interp(s, cum, y)
    w = np.full(len(s), L / len(s))
    lons = np.interp(s, cum, c[:, 0]); lats = np.interp(s, cum, c[:, 1])
    pts.append(np.column_stack([xs, ys, w, lons, lats]))
P = np.vstack(pts)
coslat = np.cos(np.radians(P[:, 4]))
print("coast samples", len(P), "km", P[:, 2].sum() / 1000)

prefs, labeler = pref_labeler(PREF)
pa = labeler(P[:, 3:5])

res = {"coast_km": P[:, 2].sum() / 1000}
for kind, C in cells.items():
    dist, _ = cKDTree(C).query(P[:, :2], k=1, workers=2)
    real = dist * coslat
    out = {}
    for th in [300, 1000, 3000]:
        far = real >= th
        out[f">={th}m_km"] = float(P[far, 2].sum() / 1000)
    far = real >= 1000
    bp = defaultdict(float); tp = defaultdict(float)
    for a, w, f in zip(pa, P[:, 2], far):
        name = prefs[a] if a >= 0 else "(なし)"
        tp[name] += w
        if f:
            bp[name] += w
    out["by_pref_far1km"] = sorted(((k, round(v / 1000, 1), round(v / tp[k], 3)) for k, v in bp.items()), key=lambda x: -x[1])[:20]
    g = Counter()
    for lo, la, w, f in zip(P[:, 3], P[:, 4], P[:, 2], far):
        if f:
            g[(round(lo * 2) / 2, round(la * 2) / 2)] += w
    out["top_cells_far1km"] = [(k[0], k[1], round(v / 1000, 1)) for k, v in g.most_common(25)]
    res[kind] = out
    print(kind, {k: v for k, v in out.items() if k.startswith(">=")})
json.dump(res, open(f"{OUT}/road_gap.json", "w"), ensure_ascii=False, indent=1)
