"""見つけた場所の中身を、OSM (ODbL) の名前と、国勢調査の小地域 (人口) で確かめる。01 のあとに流す。HF_PUBLISHED が要る。
出力: trial/out/contents.json と標準出力
"""
import json
import math
import os
from pathlib import Path

import duckdb
import numpy as np
import shapely

HERE, CACHE = Path(__file__).parent, Path('tmp/.cache/nearest-empty-land-tokyo')
PUB = os.environ['HF_PUBLISHED']
SITES = {  # 名前: 緯度、経度、半径 km
    '東京駅の前の塊': (35.6816, 139.7553, 1.2), '有明とお台場': (35.6314, 139.7932, .9), '若洲と新木場': (35.626, 139.8328, .8),
    '中央防波堤': (35.5995, 139.8083, 1.2), '大井ふ頭': (35.5906, 139.7641, .8), '羽田 10': (35.5552, 139.7734, 1.6),
    '荒川と彩湖': (35.9032, 139.5638, 1.5), '渡良瀬の手前 3 km2 菅生沼': (35.9635, 139.9359, .98), '横田 3 km2': (35.776, 139.3828, .98),
    '富津の沖合 3 km2': (35.3573, 139.8641, .98), '10 km2': (35.701, 139.2047, 1.78), '20 km2': (35.4615, 139.2484, 2.52),
    '山手線 62.5 km2': (35.5052, 139.1703, 4.46), '100 km2': (35.4885, 139.1547, 5.64), '120 km2': (35.4802, 139.1453, 6.18),
    '房総 10 km2': (35.2052, 139.9922, 1.78), '房総 20 km2': (35.199, 140.1047, 2.52), '150 km2': (35.9156, 138.7547, 6.91), '200 km2': (36.6698, 139.3172, 7.98)}
R0 = 6378137.0
con = duckdb.connect()
con.execute("load spatial; set threads=2; set memory_limit='3GB'")
O = f'{PUB}/osm-japan-src-2026-08/data/parquet/'
mx = lambda lo: R0 * math.radians(lo)
my = lambda la: R0 * math.log(math.tan(math.pi / 4 + math.radians(la) / 2))
res = {}
for n, (la, lo, r) in SITES.items():
    s = 1 / math.cos(math.radians(la))
    c = shapely.Point(mx(lo), my(la)).buffer(r * 1000 * s)
    b = c.bounds
    w = f"bbox.xmin < {b[2]} and bbox.xmax > {b[0]} and bbox.ymin < {b[3]} and bbox.ymax > {b[1]}"
    poly = []
    for wkb, nm, *tags in con.execute(f"""select ST_AsWKB(way), name, landuse, leisure, "natural", boundary, aeroway, military, building from '{O}planet_osm_polygon.parquet'
            where {w} and way_area > 20000 and (boundary is null or boundary <> 'administrative')""").fetchall():
        g = shapely.make_valid(shapely.from_wkb(bytes(wkb)))
        f = g.intersection(c).area / c.area
        if f > .01:
            poly.append((round(f, 3), nm, [t for t in tags if t], round(g.area / s / s / 1e6, 2)))
    poly.sort(key=lambda x: -x[0])
    pts = con.execute(f"""select ST_AsWKB(way), name, "natural", place, tourism, historic, amenity from '{O}planet_osm_point.parquet' where {w.replace('bbox.xmin','ST_X(way)').replace('bbox.xmax','ST_X(way)').replace('bbox.ymin','ST_Y(way)').replace('bbox.ymax','ST_Y(way)')}
            and name is not null and ("natural"='peak' or place is not null or tourism is not null or historic is not null)""").fetchall()
    pts = [(p[1], [t for t in p[2:] if t]) for p in pts if shapely.from_wkb(bytes(p[0])).within(c)]
    ll = shapely.transform(c, lambda xy: np.column_stack([np.degrees(xy[:, 0] / R0), np.degrees(2 * np.arctan(np.exp(xy[:, 1] / R0)) - math.pi / 2)]))
    lb = ll.bounds
    small = []
    for pf in ('10', '11', '12', '13', '14', '19', '09', '08'):
        for wkb, *a in con.execute(f"""select ST_AsWKB(ST_GeomFromWKB(geometry)), CITY_NAME, S_NAME, JINKO, HCODE from '{PUB}/estat-boundary-2020/data/parquet/r2ka{pf}.parquet'
                where ST_Intersects(ST_GeomFromWKB(geometry), ST_MakeEnvelope({lb[0]},{lb[1]},{lb[2]},{lb[3]}))""").fetchall():
            f = shapely.make_valid(shapely.from_wkb(bytes(wkb))).intersection(ll).area / ll.area
            if f > .01:
                small.append((round(f, 3), a[0], a[1], a[2], a[3]))
    small.sort(key=lambda x: -x[0])
    res[n] = dict(polygons=poly[:12], points=pts[:60], small_areas=small[:12])
    print('==', n)
    for k, v in res[n].items():
        print('  ', k, v)
(HERE / 'out/contents.json').write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str))
