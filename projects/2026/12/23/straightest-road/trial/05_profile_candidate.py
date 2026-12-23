"""上位の候補について、弦に沿って 1 km ごとに、どんな道 (種類、名前、ref、舗装) が回廊を通っているか、
どこに切れ目があるかを出す。

データ: OSM 日本の抽出 2026-08-31 の planet_osm_line.parquet
方法: 04_verify_corridor.py と同じ回廊 (心射図法、片側 HALF_M) で元の線を切り抜き、弦に沿った位置で 1 km ごとに集計する。
      surface は tags の JSON から読む。切れ目 (回廊の中に道が無い区間) は位置と長さを出す。
使い方:
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    uv run --no-project --with 'duckdb>=1.5.5' --with pyproj --with shapely --with numpy python -I 05_profile_candidate.py
"""
import json
import pathlib
from collections import defaultdict

import duckdb
import numpy as np
import shapely
from pyproj import Transformer
from shapely.geometry import LineString

REPO = pathlib.Path(__file__).resolve().parents[6]
P = "/sata_hdd_24tb/hf_data/__published/osm-japan-src-2026-08/data/parquet/planet_osm_line.parquet"
HALF = 20.0
EXCL = "('footway','path','steps','cycleway','pedestrian','corridor','proposed','construction','elevator','bridleway','platform','services','rest_area','raceway','abandoned','bus_stop','via_ferrata','emergency_bay','planned')"
CANDS = {
    "higashi3sen": (43.31345, 143.31330, 43.04107, 143.25195),
    "r12": (43.55339, 141.92568, 43.30013, 141.85108),
    "shamo_r244_r334": (43.90680, 144.79873, 43.89098, 144.44941),
    "higashi5sen": (43.05531, 143.26901, 43.29487, 143.32301),
}
con = duckdb.connect(); con.execute("load spatial")
merc = Transformer.from_crs(4326, 3857, always_xy=True)
for nm_, (la1, lo1, la2, lo2) in CANDS.items():
    lon0, lat0 = (lo1 + lo2) / 2, (la1 + la2) / 2
    crs = f"+proj=gnom +lat_0={lat0} +lon_0={lon0} +R=6371008"
    gn = Transformer.from_crs(4326, crs, always_xy=True)
    m2g = Transformer.from_crs(3857, crs, always_xy=True)
    g2l = Transformer.from_crs(crs, 4326, always_xy=True)
    (ax, bx), (ay, by) = gn.transform([lo1, lo2], [la1, la2])
    chord = LineString([(ax, ay), (bx, by)]); L = chord.length
    u = np.array([bx - ax, by - ay]) / L
    band = chord.buffer(HALF, cap_style="flat")
    (mx0, mx1), (my0, my1) = merc.transform([min(lo1, lo2), max(lo1, lo2)], [min(la1, la2), max(la1, la2)])
    rows = con.execute(f"""
      select osm_id, highway, name, ref, json_extract_string(tags,'$.surface'), ST_AsWKB(way::GEOMETRY) from '{P}'
      where bbox.xmax >= {mx0-200} and bbox.xmin <= {mx1+200} and bbox.ymax >= {my0-200} and bbox.ymin <= {my1+200}
        and highway is not null and highway not in {EXCL}""").fetchall()
    per_km = defaultdict(lambda: defaultdict(float)); iv = []
    for oid, hw, name, ref, surf, wkb in rows:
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
            a, b = max(0, t.min()), min(L, t.max())
            if b - a < 1:
                continue
            iv.append((a, b))
            for k in range(int(a // 1000), int(b // 1000) + 1):
                ov = min(b, (k + 1) * 1000) - max(a, k * 1000)
                if ov > 0:
                    per_km[k][f"{hw}|{name or ''}|{ref or ''}|{surf or ''}"] += ov
    iv.sort(); cur = 0.0; gaps = []
    for a, b in iv:
        if a > cur + 1:
            gaps.append((cur, a))
        cur = max(cur, b)
    if cur < L - 1:
        gaps.append((cur, L))
    print(f"== {nm_}  {L/1000:.2f} km")
    for a, b in gaps:
        x, y = chord.interpolate((a + b) / 2).coords[0]
        lo, la = g2l.transform(x, y)
        print(f"  gap at {a/1000:.2f}-{b/1000:.2f} km ({b-a:.0f} m) near {la:.5f},{lo:.5f}")
    for k in sorted(per_km):
        top = sorted(per_km[k].items(), key=lambda kv: -kv[1])[:2]
        print(f"  {k:>2} km: " + " / ".join(f"{key} {v:.0f}m" for key, v in top))
