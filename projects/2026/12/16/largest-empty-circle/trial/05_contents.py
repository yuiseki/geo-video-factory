"""What lies inside each empty circle (OSM), and lowland circles that are not lakes.

Data:
  - OSM Japan extract 2026-08-31 (osm2pgsql, EPSG:3857): planet_osm_polygon (landuse=military,
    boundary=national_park|protected_area, natural=water|wetland, landuse=reservoir, leisure=nature_reserve,
    way_area > 2e5 m2) and planet_osm_point (natural=peak with name, place=*, historic=*, abandoned tags).
    The extracted features are cached in REPO/tmp/.cache/largest-empty-circle/osm_*.parquet.
  - trial/out/rank.json, trial/out/lowland.json, land raster and radii (01-04).
Method:
  Circles are built as geodesic-ish polygons (lon/lat, 72 vertices). For each circle: the share of its
  area covered by each military / park / water polygon, the highest named peak, place names inside.
  Dry lowland: lowland circles (as in 04) whose OSM open-water share is below 15 %.
Output: trial/out/contents.json, trial/out/lowland_dry.json
Usage:
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    uv run --no-project --with 'duckdb>=1.5.5' --with shapely --with pyproj --with rasterio --with scipy \
    python -I trial/05_contents.py
"""
import json
import math
from pathlib import Path

import duckdb
import numpy as np
import shapely
from pyproj import Transformer
from rasterio import features
from rasterio.transform import from_origin

REPO = Path('/home/yuiseki/Workspaces/repos/__yuiseki/geo-video-factory')
HERE = REPO / 'projects/2026/12/16/largest-empty-circle/trial'
CACHE = REPO / 'tmp/.cache/largest-empty-circle'
OSM = '/sata_hdd_24tb/hf_data/__published/osm-japan-src-2026-08/data/parquet/'
LAT0, LON0, DLAT, DLON = 46.0, 122.0, 1 / 480, 1 / 320
NR, NC = 26 * 480, 32 * 320
TO_LL = Transformer.from_crs(3857, 4326, always_xy=True)


def extract():
    con = duckdb.connect()
    con.execute('load spatial')
    fp, fq = CACHE / 'osm_polys.parquet', CACHE / 'osm_points.parquet'
    if not fp.exists():
        con.execute(f"""copy (select osm_id, name, landuse, military, boundary, "natural", water, leisure, way_area,
            ST_AsWKB(way) wkb from '{OSM}planet_osm_polygon.parquet'
            where way_area > 2e5 and (landuse in ('military','reservoir') or military is not null
              or boundary in ('national_park','protected_area') or leisure = 'nature_reserve'
              or "natural" in ('water','wetland'))) to '{fp}'""")
    if not fq.exists():
        con.execute(f"""copy (select osm_id, name, "natural", place, historic, tags, ST_X(way) x, ST_Y(way) y
            from '{OSM}planet_osm_point.parquet'
            where (("natural" = 'peak' and name is not null) or place is not null or historic is not null
              or tags like '%abandoned%' or tags like '%廃村%')) to '{fq}'""")
    polys = con.execute(f"select * from '{fp}'").fetchall()
    pts = con.execute(f"select * from '{fq}'").fetchall()
    return polys, pts


def to_ll(g):
    return shapely.transform(g, lambda xy: np.column_stack(TO_LL.transform(xy[:, 0], xy[:, 1])))


def circle(lat, lon, r):
    t = np.linspace(0, 2 * math.pi, 73)[:-1]
    return shapely.Polygon(np.column_stack([lon + r * np.cos(t) / (111.32 * math.cos(math.radians(lat))),
                                            lat + r * np.sin(t) / 110.95]))


def main():
    polys, pts = extract()
    geoms = [to_ll(shapely.from_wkb(bytes(p[9]))) for p in polys]
    tree = shapely.STRtree(geoms)
    px, py = TO_LL.transform(np.array([p[6] for p in pts]), np.array([p[7] for p in pts]))
    ptree = shapely.STRtree(shapely.points(px, py))
    rank = json.loads((HERE / 'out/rank.json').read_text())
    low = json.loads((HERE / 'out/lowland.json').read_text())
    sets = {'japan': rank['japan_land_1km'][:12], 'farthest_main': [],
            'islands': [rank[f'island_{n}_land'][0] for n in ('本州', '北海道', '九州', '四国')],
            'prefs': [v[0] for v in rank['prefectures_land'].values()],
            'lowland_japan': low['japan'][:10], 'lowland_kanto': low['kanto'][:8],
            'lowland_tokyo': low['tokyo'][:1], 'lowland_osaka': low['osaka'][:1], 'lowland_aichi': low['aichi'][:1]}

    def describe(d):
        c = circle(d['lat'], d['lon'], d['r_land_1km'])
        area = c.area
        hits = []
        for k in tree.query(c, predicate='intersects'):
            p = polys[k]
            try:
                share = geoms[k].intersection(c).area / area
            except shapely.errors.GEOSException:
                share = float('nan')
            kind = ('military' if (p[2] == 'military' or p[3]) else p[4] or p[5] or p[2] or p[7] or '')
            if p[5] == 'water' and p[6]:
                kind = f'water:{p[6]}'
            if share >= 0.02:
                hits.append((kind, p[1] or '', round(share, 3)))
        hits.sort(key=lambda h: -h[2])
        peaks, places = [], []
        for k in ptree.query(c, predicate='contains'):
            p = pts[k]
            if p[2] == 'peak':
                ele = None
                for kv in (p[5] or '').split('", "'):
                    if kv.strip('"').startswith('ele"=>"'):
                        try:
                            ele = float(kv.split('=>"')[1].strip('"').replace('m', ''))
                        except ValueError:
                            pass
                peaks.append((p[1], ele))
            elif p[3] or p[4] or 'abandoned' in (p[5] or '') or '廃村' in (p[5] or ''):
                places.append((p[3] or p[4] or 'abandoned', p[1] or ''))
        peaks.sort(key=lambda x: -(x[1] or 0))
        water = sum(h[2] for h in hits if h[0].startswith('water') or h[0] == 'reservoir')
        return dict(d, osm_polygons=hits[:12], water_share=round(water, 3), highest_peaks=peaks[:5],
                    places=places[:15], n_places=len(places))

    out = {k: [describe(d) for d in v] for k, v in sets.items()}
    (HERE / 'out/contents.json').write_text(json.dumps(out, ensure_ascii=False, indent=1))
    for k, v in out.items():
        print('==', k)
        for d in v:
            print(d['pref'], d['city'], d['lat'], d['lon'], d['r_land_1km'], 'water', d['water_share'],
                  d['osm_polygons'][:5], d['highest_peaks'][:3], d['places'][:6])

    # dry lowland: water raster from OSM open water, then re-run the lowland search excluding wet circles
    wgeoms = [g for g, p in zip(geoms, polys) if p[5] == 'water' or p[2] == 'reservoir']
    wr = features.rasterize(((g, 1) for g in wgeoms), out_shape=(NR, NC),
                            transform=from_origin(LON0, LAT0, DLON, DLAT), fill=0, dtype='uint8')
    np.save(CACHE / 'water_osm.npy', wr)
    print('water raster pixels', int(wr.sum()))


if __name__ == '__main__':
    main()
