"""候補のまっすぐな区間を、単純化しない元の線で確かめる (回廊の検査)。

データ:
  - 02_chain_straight.py の出力 straight_runs_tol{TOL}.parquet (候補の始点と終点)
  - OSM 日本の抽出 2026-08-31 の planet_osm_line.parquet (元の頂点)

方法:
  1. 候補の始点と終点を結ぶ大円を、中点の心射図法で直線にする。
  2. その直線の両側 HALF_M (既定 20 m) の帯 (回廊) で、同じ種類 (道路 / 鉄道) の元の線を切り抜く。
  3. 切り抜いた線を直線の向きに射影し、その区間の和が直線の長さの何割を覆うか (coverage) と、
     覆われていない最大の切れ目 (max_gap_m) を出す。交差する道は回廊を横切るだけなので覆う長さはほぼ 0。
  4. coverage が 0.98 以上かつ max_gap_m が 100 m 以下なら、「幅 40 m の帯の中を、道が切れずに通っている」とみなす。

使い方:
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    uv run --no-project --with 'duckdb>=1.5.5' --with pyproj --with shapely --with pandas --with pyarrow python -I 04_verify_corridor.py [TOL] [TOPN] [HALF_M]
出力: REPO/tmp/.cache/straightest-road/verified_tol{TOL}_h{HALF}.csv
"""
import pathlib
import sys

import duckdb
import numpy as np
import pandas as pd
import shapely
from pyproj import Transformer
from shapely.geometry import LineString

REPO = pathlib.Path(__file__).resolve().parents[4]
C = REPO / "tmp/.cache/straightest-road"
P = "/sata_hdd_24tb/hf_data/__published/osm-japan-src-2026-08/data/parquet/planet_osm_line.parquet"
TOL = int(sys.argv[1]) if len(sys.argv) > 1 else 20
TOPN = int(sys.argv[2]) if len(sys.argv) > 2 else 30
HALF = float(sys.argv[3]) if len(sys.argv) > 3 else 20.0
EXCL = "('footway','path','steps','cycleway','pedestrian','corridor','proposed','construction','elevator','bridleway','platform','services','rest_area','raceway','abandoned','bus_stop','via_ferrata','emergency_bay','planned')"

runs = pd.read_parquet(C / f"straight_runs_tol{TOL}.parquet")
cand = pd.concat([runs[runs.kind == k].head(TOPN) for k in ["road", "rail"]])
con = duckdb.connect(); con.execute("load spatial")
merc = Transformer.from_crs(4326, 3857, always_xy=True)
out = []
for _, c in cand.iterrows():
    lon0, lat0 = (c.start_lon + c.end_lon) / 2, (c.start_lat + c.end_lat) / 2
    gn = Transformer.from_crs(4326, f"+proj=gnom +lat_0={lat0} +lon_0={lon0} +R=6371008", always_xy=True)
    m2g = Transformer.from_crs(3857, f"+proj=gnom +lat_0={lat0} +lon_0={lon0} +R=6371008", always_xy=True)
    (ax, bx), (ay, by) = gn.transform([c.start_lon, c.end_lon], [c.start_lat, c.end_lat])
    chord = LineString([(ax, ay), (bx, by)])
    L = chord.length
    u = np.array([bx - ax, by - ay]) / L
    band = chord.buffer(HALF, cap_style="flat")
    (mx0, mx1), (my0, my1) = merc.transform([min(c.start_lon, c.end_lon), max(c.start_lon, c.end_lon)],
                                            [min(c.start_lat, c.end_lat), max(c.start_lat, c.end_lat)])
    pad = 200
    cond = f"highway is not null and highway not in {EXCL}" if c.kind == "road" else \
        "highway is null and railway in ('rail','narrow_gauge','light_rail')"
    rows = con.execute(f"""
      select highway, railway, name, ref, ST_AsWKB(way::GEOMETRY) from '{P}'
      where bbox.xmax >= {mx0-pad} and bbox.xmin <= {mx1+pad} and bbox.ymax >= {my0-pad} and bbox.ymin <= {my1+pad} and {cond}
    """).fetchall()
    iv = []
    for hw, rw, nm, rf, wkb in rows:
        g = shapely.from_wkb(bytes(wkb))
        xs, ys = m2g.transform(*np.array(g.coords).T)
        gg = LineString(np.c_[xs, ys])
        if not gg.intersects(band):
            continue
        cl = gg.intersection(band)
        for part in getattr(cl, "geoms", [cl]):
            if part.is_empty or part.geom_type != "LineString":
                continue
            t = (np.array(part.coords) - [ax, ay]) @ u
            iv.append((max(0, t.min()), min(L, t.max())))
    iv.sort()
    cov, gaps, cur = 0.0, [], 0.0
    for a, b in iv:
        if a > cur:
            gaps.append(a - cur)
        if b > cur:
            cov += b - max(a, cur); cur = b
    if cur < L:
        gaps.append(L - cur)
    out.append(dict(kind=c.kind, length_km=round(L / 1000, 2), coverage=round(cov / L, 4),
                    max_gap_m=round(max(gaps) if gaps else 0, 0), start=f"{c.start_lat:.5f},{c.start_lon:.5f}",
                    end=f"{c.end_lat:.5f},{c.end_lon:.5f}", highway=c.highway, refs=c.refs, names=c.names))
    print(out[-1], flush=True)
pd.DataFrame(out).to_csv(C / f"verified_tol{TOL}_h{int(HALF)}.csv", index=False)
