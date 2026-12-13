"""Check the 'too few stores' places one by one: aerial photo with the reach and every store, and the large sites that
bring the daytime crowd.

    python walk5_check.py <results dir> <OSM parquet dir> <tile cache dir> <out dir> [N]
    # in the directory holding chocho.duckdb, after walk5_expected.py

Candidates: the buildable shortfall list of walk5_expected.md (gap <= -4, centre not in a low-rise residential zone or
outside zoning, one cell per 町丁, ordered by p_fewer), the first N (default 15).
For each: <out dir>/<rank>-<町丁>.jpg, 1.2 km square around the cell centre on GSI seamless aerial photos (z17), with
  the 1 km daytime mesh (white dashes), the walking reach (yellow), AllThePlaces stores (chain colours),
  other OSM convenience stores (magenta ring), supermarkets and drugstores (cyan square), stations (white ring).
And <results dir>/walk5_check.md: per candidate, the largest named OSM sites inside the 1 km mesh (campus, hospital, park,
office, ...) with the share of the mesh they cover, and the stores of each kind inside the reach.
Aerial photos: 地理院タイル (シームレス空中写真), 国土地理院. Tiles are cached; one request at a time.
"""
import io
import math
import os
import sys
import time
import urllib.request

import duckdb
from PIL import Image, ImageDraw

RES, OSM, CACHE, OUT = sys.argv[1:5]
N = int(sys.argv[5]) if len(sys.argv) > 5 else 15
Z = 17
HALF = 600  # metres
os.makedirs(CACHE, exist_ok=True)
os.makedirs(OUT, exist_ok=True)
c = duckdb.connect('chocho.duckdb', read_only=True)
c.sql("load spatial; set geometry_always_xy=true")

cand = c.sql(f"""select * from '{RES}/walk5_expected.csv'
  where not artefact and gap <= -4 and zone not like '%低層%' and zone not like '(%'
  qualify row_number() over (partition by cho order by p_fewer) = 1 order by p_fewer limit {N}""").df()
CHAIN = {'seven_eleven_jp': (240, 102, 42), 'familymart_jp': (19, 154, 72), 'lawson_jp': (42, 111, 214),
         'ministop_jp': (230, 200, 0), 'daily_yamazaki_jp': (200, 40, 40)}


def px(lon, lat, ox, oy):
    n = 2 ** Z * 256
    x = (lon + 180) / 360 * n
    y = (1 - math.log(math.tan(math.radians(lat)) + 1 / math.cos(math.radians(lat))) / math.pi) / 2 * n
    return x - ox, y - oy


def tile(x, y):
    p = f'{CACHE}/{Z}_{x}_{y}.jpg'
    if not os.path.exists(p):
        req = urllib.request.Request(f'https://cyberjapandata.gsi.go.jp/xyz/seamlessphoto/{Z}/{x}/{y}.jpg',
                                     headers={'User-Agent': 'geo-video-factory konbini check'})
        try:
            data = urllib.request.urlopen(req, timeout=30).read()
        except Exception:
            data = b''
        open(p, 'wb').write(data)
        time.sleep(0.2)
    data = open(p, 'rb').read()
    return Image.open(io.BytesIO(data)).convert('RGB') if data else Image.new('RGB', (256, 256), (40, 40, 40))


def mesh_of(lon, lat):
    p, u = int(lat * 1.5), int(lon - 100)
    q, v = int((lat * 1.5 - p) * 8), int((lon - 100 - u) * 8)
    r, w = int(((lat * 1.5 - p) * 8 - q) * 10), int(((lon - 100 - u) * 8 - v) * 10)
    s, e = p / 1.5 + q / 12 + r / 120, 100 + u + v / 8 + w / 80
    return f'{p}{u}{q}{v}{r}{w}', (e, s, e + 1 / 80, s + 1 / 120)


md = ['# 予想より店が少ない町の確かめ (walk5_check.py の出力)', '',
      '空中写真は地理院タイル (シームレス空中写真、国土地理院)。施設は OSM (2026-08) の名前つきの面で、1 km メッシュに占める割合の大きい順。', '']
for rank, x in enumerate(cand.itertuples(), 1):
    lon, lat = x.lon, x.lat
    dlat, dlon = HALF / 111320, HALF / (111320 * math.cos(math.radians(lat)))
    w, s, e, nn = lon - dlon, lat - dlat, lon + dlon, lat + dlat
    n = 2 ** Z * 256
    x0, y1 = px(w, s, 0, 0)
    x1, y0 = px(e, nn, 0, 0)
    tx0, ty0, tx1, ty1 = int(x0 // 256), int(y0 // 256), int(x1 // 256), int(y1 // 256)
    img = Image.new('RGB', ((tx1 - tx0 + 1) * 256, (ty1 - ty0 + 1) * 256))
    for tx in range(tx0, tx1 + 1):
        for ty in range(ty0, ty1 + 1):
            img.paste(tile(tx, ty), ((tx - tx0) * 256, (ty - ty0) * 256))
    ox, oy = tx0 * 256, ty0 * 256
    d = ImageDraw.Draw(img)
    mid, (me, ms, mE, mN) = mesh_of(lon, lat)
    pts = [px(a, b, ox, oy) for a, b in [(me, ms), (mE, ms), (mE, mN), (me, mN), (me, ms)]]
    for i in range(4):  # dashed mesh outline
        (ax, ay), (bx, by) = pts[i], pts[i + 1]
        for k in range(0, 40, 2):
            d.line([(ax + (bx - ax) * k / 40, ay + (by - ay) * k / 40), (ax + (bx - ax) * (k + 1) / 40, ay + (by - ay) * (k + 1) / 40)], fill='white', width=3)
    gj = c.sql(f"select ST_AsGeoJSON(ST_Transform(g,'EPSG:6677','EPSG:4326')) from iso where key='{x.key}'").fetchall()[0][0]
    import json
    geom = json.loads(gj)
    polys = geom['coordinates'] if geom['type'] == 'MultiPolygon' else [geom['coordinates']]
    for poly in polys:
        d.line([px(a, b, ox, oy) for a, b in poly[0]], fill=(255, 220, 0), width=5)
    env = f"ST_MakeEnvelope({w},{s},{e},{nn})"
    for a, b in c.sql(f"select ST_X(g), ST_Y(g) from stations where ST_Intersects(g, {env})").fetchall():
        X, Y = px(a, b, ox, oy); d.ellipse([X - 14, Y - 14, X + 14, Y + 14], outline='white', width=4)
    sup = c.sql(f"""select ST_X(g), ST_Y(g), shop, name from (
        select ST_Transform(ST_Centroid(way),'EPSG:3857','EPSG:4326') g, shop, name from '{OSM}/planet_osm_polygon.parquet' where shop in ('supermarket','chemist')
        union all select ST_Transform(way,'EPSG:3857','EPSG:4326'), shop, name from '{OSM}/planet_osm_point.parquet' where shop in ('supermarket','chemist'))
        where ST_Intersects(g, {env})""").fetchall()
    for a, b, *_ in sup:
        X, Y = px(a, b, ox, oy); d.rectangle([X - 9, Y - 9, X + 9, Y + 9], outline=(0, 230, 255), width=4)
    for a, b in c.sql(f"select ST_X(g), ST_Y(g) from kflag where not in_station and not defunct and coalesce(qid,'') not in ('Q259340','Q11247682','Q1191685','Q1557223','Q11323850') and ST_Intersects(g, {env})").fetchall():
        X, Y = px(a, b, ox, oy); d.ellipse([X - 11, Y - 11, X + 11, Y + 11], outline=(255, 0, 255), width=4)
    for sp, a, b in c.sql(f"select sp, ST_X(g), ST_Y(g) from atp where ST_Intersects(g, {env})").fetchall():
        X, Y = px(a, b, ox, oy); d.ellipse([X - 10, Y - 10, X + 10, Y + 10], fill=CHAIN[sp], outline='white', width=2)
    X, Y = px(lon, lat, ox, oy); d.line([X - 12, Y, X + 12, Y], fill='red', width=4); d.line([X, Y - 12, X, Y + 12], fill='red', width=4)
    cx0, cy0 = px(w, nn, ox, oy); cx1, cy1 = px(e, s, ox, oy)
    img = img.crop((int(cx0), int(cy0), int(cx1), int(cy1))).resize((1000, 1000))
    ImageDraw.Draw(img).text((12, 10), f'{rank}. {x.ward}{x.cho}  stores {x.n} / expected {x.mu:.1f}', fill='white')
    img.save(f'{OUT}/{rank:02d}-{x.cho}.jpg', quality=88)
    # large named sites inside the 1 km mesh
    sites = c.sql(f"""with m as (select ST_Transform(ST_MakeEnvelope({me},{ms},{mE},{mN}),'EPSG:4326','EPSG:6677') g)
      select name, coalesce(amenity, leisure, landuse, office, tourism, building) kind,
             round(100*ST_Area(ST_Intersection(ST_Transform(ST_MakeValid(way),'EPSG:3857','EPSG:6677'), m.g))/ST_Area(m.g),1) pct
      from '{OSM}/planet_osm_polygon.parquet', m
      where name is not null and (amenity in ('university','college','school','hospital') or leisure in ('park','garden')
             or landuse in ('cemetery','commercial','industrial','military','religious') or office is not null or building is not null)
        and ST_Intersects(ST_Transform(ST_MakeValid(way),'EPSG:3857','EPSG:6677'), m.g)
      order by pct desc limit 6""").fetchall()
    inreach = c.sql(f"""with r as (select ST_Transform(g,'EPSG:6677','EPSG:4326') g from iso where key='{x.key}')
      select (select count(*) from kflag k, r where not in_station and not defunct and ST_Contains(r.g,k.g)),
             (select count(*) from stations s, r where ST_Contains(r.g, s.g))""").fetchall()[0]
    nsup = sum(1 for a, b, *_ in sup)
    md += [f'## {rank}. {x.ward}{x.cho}', '',
           f'- 店 {x.n} (予想 {x.mu:.1f})、OSM のコンビニ (全ブランド) {inreach[0]}、平日の昼 {x.day:,.0f} 人、住む人 {x.res:,.0f} 人、{x.zone}、到達圏 {x.area} km²、1 km メッシュ {mid}。',
           f'- 写真の範囲のスーパーとドラッグストア (OSM): {nsup} 件 ({", ".join(sorted({str(t[3]) for t in sup if t[3]})[:6])})',
           '- 1 km メッシュに占める名前つきの施設: ' + ('、'.join(f'{nm} ({k}, {p}%)' for nm, k, p in sites) or 'なし'),
           f'- 写真: work/check/{rank:02d}-{x.cho}.jpg (gitignore、地理院タイルなので出典を書けば動画に使える)', '']
    print(rank, x.cho, sites[:3])
open(f'{RES}/walk5_check.md', 'w', encoding='utf-8').write('\n'.join(md) + '\n')
