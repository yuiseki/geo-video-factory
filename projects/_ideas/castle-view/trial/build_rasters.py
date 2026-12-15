"""Building-height and ground rasters around each tenshu, for the viewshed in viewshed.py.

Data
- Building outlines: GSI optimal vector tiles (optimal_bvmap-v1, BldA, z16) via plateau_pp.gsi_footprints, the same
  footprints PLATEAU++ fills in with. Every building in the box is a GSI outline.
- Heights, first source used first:
  1. PLATEAU (LOD1 3D Tiles of the city, datacatalog 2026-12-15): vertical extent of the PLATEAU building whose centre
     falls in the outline (plateau_pp.cell_heights.feature_heights). Heights over 250 m are dropped as broken.
  2. OSM building:levels x 3 m, or height (osm-japan-src-2026-08, local parquet), matched by the OSM centroid.
  3. plateau_pp.building_heights model: median PLATEAU height by GSI structure class and footprint size, calibrated on
     the PLATEAU buildings of this box when the city has PLATEAU, else the prior table (an estimate, not a survey).
- Ground: GSI DEM (DEM5A where it exists, else DEM10B) via plateau_pp.gsi_dem_grid.dem_grid_sampler; the far ring
  (out to FAR_M) from GSI dem_png z12 (about 30 m).

Method: a local east/north grid of RES m cells centred on the tenshu, radius NEAR_M. Outlines are burnt lowest first
so a taller building wins a shared cell. Buildings within EXCLUDE_M of the tenshu (the tenshu and its own turrets)
are left out: the viewer stands in them.

Output: REPO/tmp/.cache/castle-view/rasters/<key>.npz (dem, bh, source codes) and <key>.json (counts by source).

Usage (from REPO):
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    python3 projects/_ideas/castle-view/trial/build_rasters.py [key ...]
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.insert(0, str(REPO / "packages" / "pipeline"))
sys.path.insert(0, str(HERE))

import numpy as np  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

from castles import CASTLES  # noqa: E402

RES = 5.0
NEAR_M = 4000.0
FAR_M = 40000.0
EXCLUDE_M = 60.0
CACHE = REPO / "tmp" / ".cache" / "castle-view"
GSI = REPO / "tmp" / ".cache" / "gsi"
OSM = "/sata_hdd_24tb/hf_data/__published/osm-japan-src-2026-08/data/parquet/planet_osm_polygon.parquet"
SRC = {"none": 0, "plateau": 1, "osm:levels": 2, "osm:height": 3, "model": 4}


def frame(lon0, lat0):
    kx = 111_320.0 * math.cos(math.radians(lat0))
    ky = 110_950.0
    return kx, ky


def bbox_of(lon0, lat0, r):
    kx, ky = frame(lon0, lat0)
    return [lon0 - r / kx, lat0 - r / ky, lon0 + r / kx, lat0 + r / ky]


def plateau_tilesets(cities):
    data = json.loads((CACHE / "catalog" / "datasets.json").read_text())["datasets"]
    return sorted({d["url"] for d in data if d["city"] in cities and d["type_en"] == "bldg" and d["lod"] == "1"})


def osm_buildings(bbox):
    import duckdb
    con = duckdb.connect()
    con.execute("INSTALL spatial; LOAD spatial")
    con.execute("SET memory_limit='2GB'")
    w, s, e, n = bbox
    q = f"""with b as (select ST_Transform(ST_MakeEnvelope({w},{s},{e},{n}),'EPSG:4326','EPSG:3857',always_xy:=true) g)
    select ST_X(c), ST_Y(c), json_extract_string(tags,'$."building:levels"'), json_extract_string(tags,'$.height')
    from (select ST_Transform(ST_Centroid(way::GEOMETRY),'EPSG:3857','EPSG:4326',always_xy:=true) c, tags
          from '{OSM}', b where building is not null and ST_Intersects(way::GEOMETRY, b.g))
    where json_extract_string(tags,'$."building:levels"') is not null or json_extract_string(tags,'$.height') is not null"""
    return con.execute(q).fetchall()


def build(key):
    from shapely.geometry import Point, shape
    from shapely.strtree import STRtree
    from plateau_pp.gsi_footprints import fetch_gsi_buildings
    from plateau_pp.gsi_dem_grid import dem_grid_sampler
    from plateau_pp.building_heights import calibrate_height_model, estimate_height, footprint_area_m2
    from plateau_pp.cell_heights import feature_heights

    c = CASTLES[key]
    lon0, lat0 = c["lon"], c["lat"]
    kx, ky = frame(lon0, lat0)
    bbox = bbox_of(lon0, lat0, NEAR_M + 50)
    feats = fetch_gsi_buildings(bbox, GSI)
    polys = [shape(f["geometry"]) for f in feats]
    tree = STRtree(polys)
    print(key, "gsi outlines", len(feats), flush=True)

    plateau_h = [None] * len(feats)
    plateau_tenshu = None
    if c["plateau_city"]:
        heights = {}
        for url in plateau_tilesets(c["plateau_city"]):
            heights.update(feature_heights(url, bbox))
        print(key, "plateau buildings", len(heights), flush=True)
        best = None
        for gid, item in heights.items():
            lon, lat = item["lonlat"]
            h = item["height"]
            d = math.hypot((lon - lon0) * kx, (lat - lat0) * ky)
            if d < 40 and (best is None or h > best[1]):
                best = (gid, h, d)
            if not (0 < h < 250):
                continue
            for i in tree.query(Point(lon, lat), predicate="within"):
                i = int(i)
                plateau_h[i] = max(plateau_h[i] or 0.0, h)
        plateau_tenshu = best

    osm_props = [dict() for _ in feats]
    for lon, lat, lv, ht in osm_buildings(bbox):
        for i in tree.query(Point(lon, lat), predicate="within"):
            osm_props[int(i)] = {"building:levels": lv, "height": ht}

    samples = []
    for i, f in enumerate(feats):
        if plateau_h[i]:
            samples.append((f["properties"]["vt_code"], footprint_area_m2(f["geometry"]["coordinates"][0]), plateau_h[i]))
    model = calibrate_height_model(samples)

    n = int(round(2 * NEAR_M / RES))
    order = []
    counts = {k: 0 for k in SRC}
    for i, f in enumerate(feats):
        ring = f["geometry"]["coordinates"][0]
        cx = sum(p[0] for p in ring) / len(ring)
        cy = sum(p[1] for p in ring) / len(ring)
        if math.hypot((cx - lon0) * kx, (cy - lat0) * ky) < EXCLUDE_M:
            continue
        if plateau_h[i]:
            h, src = plateau_h[i], "plateau"
        else:
            props = {**osm_props[i], "vt_code": f["properties"]["vt_code"]}
            h, src = estimate_height(props, footprint_area_m2(ring), model, f["id"])
            src = src if src.startswith("osm") else "model"
        counts[src] += 1
        order.append((h, SRC[src], f["geometry"]["coordinates"]))
    order.sort(key=lambda t: t[0])
    himg = Image.new("F", (n, n), 0.0)
    simg = Image.new("L", (n, n), 0)
    dh, ds = ImageDraw.Draw(himg), ImageDraw.Draw(simg)

    def px(p):
        return ((p[0] - lon0) * kx / RES + n / 2, n / 2 - (p[1] - lat0) * ky / RES)

    for h, s, rings in order:
        outer = [px(p) for p in rings[0]]
        if len(outer) < 3:
            continue
        dh.polygon(outer, fill=float(h))
        ds.polygon(outer, fill=s)
        for hole in rings[1:]:
            if len(hole) >= 3:
                dh.polygon([px(p) for p in hole], fill=0.0)
                ds.polygon([px(p) for p in hole], fill=0)
    bh = np.asarray(himg, dtype=np.float32)
    src = np.asarray(simg, dtype=np.uint8)

    xs = (np.arange(n) - n / 2 + 0.5) * RES
    ys = (n / 2 - np.arange(n) - 0.5) * RES
    X, Y = np.meshgrid(xs, ys)
    dem_f = dem_grid_sampler(bbox, GSI)
    dem = dem_f(lon0 + X / kx, lat0 + Y / ky).astype(np.float32)

    fb = bbox_of(lon0, lat0, FAR_M + 500)
    far_f = dem_grid_sampler(fb, GSI, layers=(("dem_png", 12),))
    fn = int(2 * FAR_M / 50)
    fxs = (np.arange(fn) - fn / 2 + 0.5) * 50
    FX, FY = np.meshgrid(fxs, fxs[::-1])
    far = far_f(lon0 + FX / kx, lat0 + FY / ky).astype(np.float32)

    # ground of the honmaru: median DEM in a ring 30-80 m around the tenshu
    r = np.hypot(X, Y)
    ring = (r > 30) & (r < 80)
    honmaru = float(np.nanmedian(dem[ring]))
    centre = float(np.nanmean(dem[r < 10]))

    out = CACHE / "rasters"
    out.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(out / f"{key}.npz", dem=dem, bh=bh, src=src, far=far)
    meta = dict(key=key, name=c["name"], res=RES, near_m=NEAR_M, far_res=50.0, far_m=FAR_M, outlines=len(feats),
                counts=counts, honmaru_ground=honmaru, dem_at_centre=centre,
                plateau_tenshu=(None if plateau_tenshu is None else
                                dict(gml_id=plateau_tenshu[0], height=plateau_tenshu[1], dist_m=plateau_tenshu[2])),
                model_calibration_samples=len(samples))
    (out / f"{key}.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1))
    print(json.dumps(meta, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    for k in sys.argv[1:] or list(CASTLES):
        build(k)
