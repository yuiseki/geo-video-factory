"""陸で接する都道府県の組と、県境の線を作る。

データ (置き場は環境変数で渡す):
  N03_DIR   国土数値情報 行政区域 N03 2021-01-01 の GeoJSON 47 本 (陸だけの形)
  ADMIN     jp-admin-2026-09 の prefectures.parquet (国勢調査 2020 の境界から)
  OSM_POLY  osm-japan-src-2026-08 の planet_osm_polygon.parquet (admin_level=4、海も含む)
  OUT       中間の物の置き場
出力: OUT/borders.pkl、OUT/pairs.csv

方法:
  - 県ごとに市区町村を溶かして陸の形を作る (N03)。
  - 県 A の外周のうち、県 B の形から 30 m 以内にある部分を A と B の県境とする。
    市区町村の線がぴったり重ならない所と、境界未定の所のすき間を 30 m まで許す。
  - jp-admin の形でも同じ計算をして、組の一覧と長さを照らし合わせる。
  - 長さは楕円体の上で測る。

全体の順: 01、02、03 (osm と n03)、05、06、07、08。04 と 09 は中身を見るための補助。

使い方:
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
    env N03_DIR=... ADMIN=... OSM_POLY=... OUT=... python3 01_borders.py
"""
import csv
import glob
import json
import os
import pickle

import duckdb
import numpy as np
import pyproj
import shapely
from shapely.geometry import shape

OUT = os.environ["OUT"]
GEOD = pyproj.Geod(ellps="GRS80")
DEG = 1 / 111000


def length_km(g):
    return sum(abs(GEOD.geometry_length(p)) for p in shapely.get_parts(g)) / 1000


def polys(g):
    """make_valid が混ぜる線や点を落として、面だけにする。"""
    return shapely.multipolygons([q for p in shapely.get_parts(g) for q in shapely.get_parts(p)
                                  if q.geom_type == "Polygon"])


def shared(a, b, tol):
    """a の外周のうち b から tol m 以内の線。東西は緯度の分だけ縮むので、36 度で広げて近似。"""
    s = np.cos(np.radians(36))
    sc = lambda g, x: shapely.transform(g, lambda c: c * [x, 1])
    box = shapely.box(*b.bounds).buffer(.01)
    la = sc(shapely.intersection(a.boundary, box), s)
    if la.is_empty:
        return la
    bb = shapely.box(*a.bounds).buffer(.01)
    pb = sc(shapely.intersection(b, bb), s)
    if pb.is_empty:
        return pb
    r = la.intersection(pb.buffer(tol * DEG))
    r = shapely.union_all([p for p in shapely.get_parts(r) if "Line" in p.geom_type])
    return sc(shapely.line_merge(r) if r.geom_type == "MultiLineString" else r, 1 / s)


def main():
    land = {}
    for f in sorted(glob.glob(os.environ["N03_DIR"] + "/*.geojson")):
        d = json.load(open(f))
        gs = [shapely.make_valid(shape(x["geometry"])) for x in d["features"]]
        try:
            g = shapely.coverage_union_all(gs)
        except shapely.errors.GEOSException:
            g = shapely.union_all(gs, grid_size=1e-7)
        g = polys(shapely.make_valid(g))
        if not g.is_valid or g.is_empty:
            raise SystemExit(f)
        land[d["features"][0]["properties"]["N03_001"]] = g
    assert len(land) == 47
    con = duckdb.connect()
    con.execute("set memory_limit='2GB'")
    ad = {p: polys(shapely.make_valid(shapely.from_wkb(bytes(w)))) for p, w in con.execute(
        f"select pref, geometry from '{os.environ['ADMIN']}'").fetchall()}
    osm = {}
    for n, w in con.execute(f"""select name, way from '{os.environ['OSM_POLY']}'
            where admin_level='4' and boundary='administrative'""").fetchall():
        osm.setdefault(n, []).append(shapely.from_wkb(bytes(w)))
    inv = pyproj.Transformer.from_crs(3857, 4326, always_xy=True).transform
    osm = {n: shapely.transform(shapely.union_all(v), lambda c: np.stack(inv(c[:, 0], c[:, 1]), 1)) for n, v in osm.items()}
    print("OSM の範囲", {n: [round(x, 2) for x in g.bounds] for n, g in list(osm.items())[:2]}, len(osm))
    assert set(land) == set(ad) == set(osm)
    names, pairs = list(land), {}
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if not shapely.box(*land[a].bounds).buffer(.01).intersects(shapely.box(*land[b].bounds)):
                continue
            g = shared(land[a], land[b], 30)
            k = shared(ad[a], ad[b], 30)
            ln, lk = length_km(g), length_km(k)
            if ln > 0 or lk > 0:
                pairs[a, b] = dict(line=g, km=ln, km_admin=lk)
                print(a, b, round(ln, 2), round(lk, 2), flush=True)
    pickle.dump(dict(land=land, osm=osm, pairs=pairs), open(OUT + "/borders.pkl", "wb"))
    with open(OUT + "/pairs.csv", "w") as f:
        w = csv.writer(f)
        w.writerow(["a", "b", "km_n03", "km_jpadmin"])
        for (a, b), v in sorted(pairs.items(), key=lambda x: -x[1]["km"]):
            w.writerow([a, b, round(v["km"], 2), round(v["km_admin"], 2)])
    print(len(pairs), "組")


main()
