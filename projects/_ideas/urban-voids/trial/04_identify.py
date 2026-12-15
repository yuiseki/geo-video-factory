"""Name each building-free hole with the OSM polygons that cover it.

Data: trial/out/voids_bld.geojson (03_buildings.py); OSM 日本の抽出 2026-08-31 planet_osm_polygon.
Method: one scan of planet_osm_polygon, keeping polygons (way_area > 5,000) whose bbox meets a
  hole's bbox and that carry a land-use-like tag. For each hole, the share of the hole area each
  polygon covers (in lon/lat with a cos(lat) scale), the top 8 printed with their tags and names.
Output: trial/out/voids_identity.json
Usage:
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    uv run --no-project --with 'duckdb>=1.5.5' --with shapely --with pyarrow python -I trial/04_identify.py
"""
import json
import math
from pathlib import Path

import duckdb
import numpy as np
import shapely

REPO = Path('/home/yuiseki/Workspaces/repos/__yuiseki/geo-video-factory')
HERE = REPO / 'projects/_ideas/urban-voids/trial'
OSM = '/sata_hdd_24tb/hf_data/__published/osm-japan-src-2026-08/data/parquet/planet_osm_polygon.parquet'
R = 6378137.0
KEYS = ['landuse', 'leisure', 'military', 'aeroway', 'amenity', 'historic', 'natural', 'railway',
        'tourism', 'power', 'man_made', 'boundary', 'religion', 'water', 'wetland', 'place']


def merc(lon, lat):
    return lon * R * math.pi / 180, R * math.log(math.tan(math.pi / 4 + math.radians(lat) / 2))


def inv(xy):
    lon = xy[:, 0] / R * 180 / math.pi
    lat = (2 * np.arctan(np.exp(xy[:, 1] / R)) - math.pi / 2) * 180 / math.pi
    return np.column_stack([lon, lat])


def main():
    fc = json.load(open(HERE / 'out/voids_bld.geojson'))
    holes = [(f['properties'], shapely.geometry.shape(f['geometry'])) for f in fc['features']]
    con = duckdb.connect()
    con.execute('INSTALL spatial; LOAD spatial;')
    con.execute('create table hb(i int, x0 double, y0 double, x1 double, y1 double)')
    for i, (_, g) in enumerate(holes):
        a, b, c, d = g.bounds
        x0, y0 = merc(a, b)
        x1, y1 = merc(c, d)
        con.execute('insert into hb values (?,?,?,?,?)', [i, x0, y0, x1, y1])
    cols = ', '.join(f'"{k}"' for k in KEYS)
    cond = ' or '.join(f'"{k}" is not null' for k in KEYS)
    rows = con.execute(f"""
      select hb.i, p.osm_id, p.name, {cols}, p.way_area, ST_AsWKB(p.way)
      from '{OSM}' p join hb on p.bbox.xmax > hb.x0 and p.bbox.xmin < hb.x1
                             and p.bbox.ymax > hb.y0 and p.bbox.ymin < hb.y1
      where p.way_area > 5000 and ({cond}) and p.way is not null""").fetchall()
    print('rows', len(rows))
    by = {}
    for r in rows:
        by.setdefault(r[0], []).append(r)
    out = []
    for i, (props, g) in enumerate(holes):
        k = math.cos(math.radians(g.centroid.y))
        scale = (111320 * k) * 110950
        ha = g.area * scale
        items = []
        for r in by.get(i, []):
            geom = shapely.make_valid(shapely.transform(shapely.from_wkb(bytes(r[-1])), inv))
            inter = geom.intersection(g).area * scale
            if inter / ha < 0.03:
                continue
            tags = {KEYS[j]: r[3 + j] for j in range(len(KEYS)) if r[3 + j]}
            if set(tags) <= {'boundary', 'place'} and tags.get('boundary') not in ('protected_area', 'national_park'):
                continue  # administrative, historic and region polygons say nothing about the hole
            items.append(dict(osm_id=r[1], name=r[2], tags=tags, share=round(inter / ha, 3),
                              osm_area_ha=round(geom.area * scale / 1e4, 1)))
        items.sort(key=lambda x: -x['share'])
        out.append(dict(props=props, hole_ha=round(ha / 1e4, 1), osm=items[:12]))
        print(props['hole_km2'], props['circle_lat'], props['circle_lon'],
              [(x['name'], x['tags'], x['share']) for x in items[:4]])
    json.dump(out, open(HERE / 'out/voids_identity.json', 'w'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
