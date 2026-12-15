"""Measure each census void with the GSI building footprints.

Data:
  - trial/out/voids_mesh.csv (02_voids.py): census voids, inland ones (shore < 0.3, >= 0.5 km2)
  - 地理院 最適化ベクトルタイル optimal_bvmap-v1 z16 BldA, through
    packages/pipeline/plateau_pp/gsi_footprints.fetch_gsi_buildings, cached in REPO/tmp/.cache/gsi
  - land = 市区町村界 (jp-admin-2026-09), water = OSM lakes and ponds (natural=water without
    water=river|canal, landuse=reservoir|basin). Rivers are not masked: their banks are land.
Method (per candidate, window = void bbox + 600 m):
  rasterize footprints at 5 m, distance d to the nearest footprint (Euclidean, metres).
  core  = land, not water, d >= 50 m (gaps at least 100 m wide)
  hole  = the core component that overlaps the census void most, grown back by 50 m
          (minus footprints): the building-free area as one sees it from the air.
  r_max = largest empty circle inside the hole (max d over the hole, land only), metres.
  coverage_band = building coverage (建ぺい率) of the land in a 500 m band around the hole.
  edge = the hole touches the window border (the hole may continue outside).
Output: trial/out/voids_bld.csv, trial/out/voids_bld.geojson (hole polygons, lon/lat)
Usage:
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    uv run --no-project --with 'duckdb>=1.5.5' --with rasterio --with shapely --with scipy \
    --with pyarrow python -I trial/03_buildings.py [N]
"""
import csv
import json
import math
import sys
from pathlib import Path

import duckdb
import numpy as np
import rasterio.features
import shapely
from rasterio.transform import Affine
from scipy import ndimage
from shapely.strtree import STRtree

REPO = Path('/home/yuiseki/Workspaces/repos/__yuiseki/geo-video-factory')
sys.path.insert(0, str(REPO / 'packages/pipeline'))
from plateau_pp.gsi_footprints import fetch_gsi_buildings  # noqa: E402

HERE = REPO / 'projects/_ideas/urban-voids/trial'
GSI = REPO / 'tmp/.cache/gsi'
MUNI = '/sata_hdd_24tb/hf_data/__published/jp-admin-2026-09/data/municipalities.parquet'
OSM = '/sata_hdd_24tb/hf_data/__published/osm-japan-src-2026-08/data/parquet/planet_osm_polygon.parquet'
RES = 5.0
MARGIN = 600.0
GAP = 50.0
R = 6378137.0


def inv(xy):
    lon = xy[:, 0] / R * 180 / math.pi
    lat = (2 * np.arctan(np.exp(xy[:, 1] / R)) - math.pi / 2) * 180 / math.pi
    return np.column_stack([lon, lat])


def load_masks(con, lon0, lat0, lon1, lat1):
    muni = [shapely.from_wkb(bytes(g[0])) for g in con.execute(
        f"select ST_AsWKB(geometry) from '{MUNI}' where geometry is not null").fetchall()]
    x0, x1 = lon0 * R * math.pi / 180, lon1 * R * math.pi / 180
    y0 = R * math.log(math.tan(math.pi / 4 + math.radians(lat0) / 2))
    y1 = R * math.log(math.tan(math.pi / 4 + math.radians(lat1) / 2))
    water = [shapely.transform(shapely.from_wkb(bytes(g[0])), inv) for g in con.execute(f"""
      select ST_AsWKB(way) from '{OSM}'
      where bbox.xmax > {x0} and bbox.xmin < {x1} and bbox.ymax > {y0} and bbox.ymin < {y1}
        and (("natural" = 'water' and coalesce(water,'') not in ('river','canal','stream','ditch','drain'))
             or landuse in ('reservoir','basin'))
        and way_area > 2000 and way is not null""").fetchall()]
    return muni, STRtree(muni), water, STRtree(water)


def main():
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else 10 ** 9
    cands = [r for r in csv.DictReader(open(HERE / 'out/voids_mesh.csv'))
             if float(r['shore']) < 0.3 and float(r['area_km2']) >= 0.5][:limit]
    con = duckdb.connect()
    con.execute('INSTALL spatial; LOAD spatial;')
    bbs = [list(map(float, r['bbox'].split(','))) for r in cands]
    muni, mtree, water, wtree = load_masks(con, min(b[0] for b in bbs) - .1, min(b[1] for b in bbs) - .1,
                                           max(b[2] for b in bbs) + .1, max(b[3] for b in bbs) + .1)
    print('masks', len(muni), len(water), flush=True)
    out, feats = [], []
    for r, bb in zip(cands, bbs):
        latc = (bb[1] + bb[3]) / 2
        mx = 1 / (111320 * math.cos(math.radians(latc)))
        my = 1 / 110950
        w = [bb[0] - MARGIN * mx, bb[1] - MARGIN * my, bb[2] + MARGIN * mx, bb[3] + MARGIN * my]
        nx = int((w[2] - w[0]) / (RES * mx)) + 1
        ny = int((w[3] - w[1]) / (RES * my)) + 1
        tr = Affine(RES * mx, 0, w[0], 0, -RES * my, w[3])
        blds = fetch_gsi_buildings(w, GSI)
        bgeo = [shapely.geometry.shape(f['geometry']) for f in blds]
        bmask = rasterio.features.rasterize([(g, 1) for g in bgeo], out_shape=(ny, nx), transform=tr,
                                            dtype='uint8', all_touched=True).astype(bool) if bgeo else np.zeros((ny, nx), bool)
        box = shapely.box(*w)
        lm = [muni[i] for i in mtree.query(box)]
        land = rasterio.features.rasterize([(g, 1) for g in lm], out_shape=(ny, nx), transform=tr, dtype='uint8').astype(bool)
        wm = [water[i] for i in wtree.query(box)]
        wet = rasterio.features.rasterize([(g, 1) for g in wm], out_shape=(ny, nx), transform=tr, dtype='uint8').astype(bool) if wm else np.zeros((ny, nx), bool)
        d = ndimage.distance_transform_edt(~bmask) * RES
        core = (d >= GAP) & land & ~wet
        lab, n = ndimage.label(core)
        # census void cells -> pixel mask (bbox of void only, approximation): use the void centre box
        vb = rasterio.features.rasterize([(shapely.box(*bb), 1)], out_shape=(ny, nx), transform=tr, dtype='uint8').astype(bool)
        if n == 0:
            continue
        counts = np.bincount(lab[vb & core], minlength=n + 1)
        counts[0] = 0
        k = int(counts.argmax())
        if counts[k] == 0:
            continue
        comp = lab == k
        grown = ndimage.binary_dilation(comp, iterations=int(GAP / RES)) & ~bmask & land
        hole_wet = grown & wet
        area = grown.sum() * RES * RES / 1e6
        r_max = float(d[comp].max())
        iy, ix = np.unravel_index(np.argmax(np.where(comp, d, 0)), d.shape)
        clon, clat = w[0] + (ix + .5) * RES * mx, w[3] - (iy + .5) * RES * my
        band = ndimage.binary_dilation(grown, iterations=int(500 / RES)) & ~grown & land & ~wet
        cov = float(bmask[band].mean()) if band.any() else float('nan')
        edge = bool(grown[0].any() or grown[-1].any() or grown[:, 0].any() or grown[:, -1].any())
        rec = dict(id=r['id'], mesh_area=r['area_km2'], enclosure=r['enclosure'], hole_km2=round(area, 3),
                   water_km2=round(hole_wet.sum() * RES * RES / 1e6, 3), r_max_m=round(r_max),
                   circle_lon=round(clon, 5), circle_lat=round(clat, 5), coverage_band=round(cov, 3),
                   edge=edge, buildings=len(bgeo), lat=r['lat'], lon=r['lon'])
        print(rec, flush=True)
        out.append(rec)
        polys = [shapely.geometry.shape(s) for s, v in rasterio.features.shapes(grown.astype('uint8'), mask=grown, transform=tr)]
        geom = shapely.union_all(polys).simplify(RES * mx)
        feats.append({'type': 'Feature', 'properties': rec, 'geometry': shapely.geometry.mapping(geom)})
    out.sort(key=lambda x: -x['hole_km2'])
    with open(HERE / 'out/voids_bld.csv', 'w', newline='') as f:
        wr = csv.DictWriter(f, fieldnames=list(out[0].keys()))
        wr.writeheader()
        wr.writerows(out)
    json.dump({'type': 'FeatureCollection', 'features': feats}, open(HERE / 'out/voids_bld.geojson', 'w'))


if __name__ == '__main__':
    main()
