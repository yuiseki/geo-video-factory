"""Trial: the places with the most open sky within five minutes on foot of each gate of a station.

    OVERPASS_URL=<own Overpass interpreter> uv run --no-project --with laspy --with numpy --with scipy \
        --with pyproj --with shapely --with matplotlib --with pillow --with DracoPy python \
        projects/_ideas/tokyo-sky-view-factor/trial/open_sky.py <point cloud dir> <sheet index tsv> [<station> ...]

For every station in stations.json:

1. Eyes: every STEP_M metres along the ground-level OSM ways (svf_trial.eyes_along) and on a STEP_M grid inside
   squares, pedestrian areas and parks, not in water, within WALK_M of some gate on foot.
2. Walking: metres along the OSM ways from each gate (walk.Network). Which side of the tracks a gate opens on
   follows from the ways: the other side is only as near as the nearest crossing.
3. SVF from the point cloud (the lower bound: it sees from above only, so trees and whatever is under a viaduct or
   an eave are solid). A first pass on a COARSE_M grid for every eye, a second on a FINE_M grid for the best
   REFINE per gate. Eyes with something over them in the point cloud (higher than HEADROOM_M) are left out, and eyes
   less than RADIUS_M from the edge of the sheets read are refused: past it the grid holds no measurement.
4. Picks: per gate (stations.json; the station itself where it lists none), the PICKS eyes within WALK_M of the gate
   on foot with the longest sun on the winter solstice (WINTER_DAY, SUN_HOURS, from the same skylines; the sun is
   seen where it stands above the skyline), the most sky breaking ties, at least APART_M from each other. For them the PLATEAU++ SVF (the upper
   bound: buildings, bridges and LOD3 roads only) is computed too.

Writes out/open_sky/<station>/: eyes.csv, picks.json, map.png, picks.png.
"""
from __future__ import annotations

import csv
import json
import os
import sys
import urllib.parse
import urllib.request
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[3] / "packages" / "pipeline"))

import pc_svf  # noqa: E402
import svf_trial as tr  # noqa: E402
from walk import Network  # noqa: E402
from geo import sky_view as sv  # noqa: E402

WALK_M = 400.0           # five minutes on foot (80 m a minute), along the ways
STEP_M = 5.0
RADIUS_M = 300.0
COARSE_M, FINE_M = 1.0, 0.5
REFINE = 150
PICKS, APART_M = 2, 150.0
HEADROOM_M = 2.5
EYE_M = 1.5
WINTER_DAY = "2026-12-22"   # the winter solstice
SUN_HOURS = (8, 16)         # the hours the Building Standards Act counts for shade, as tokyo-worst-sunshine does
SUN_STEP_MIN = 10
LAYERS = ["13-brid-lod2-2025", "13-tran-lod3-2025"]


def overpass(q: str, cache: Path):
    if cache.exists():
        return json.loads(cache.read_text())
    req = urllib.request.Request(os.environ["OVERPASS_URL"], data=urllib.parse.urlencode({"data": q}).encode(),
                                 headers={"User-Agent": "geo-video-factory"})
    with urllib.request.urlopen(req, timeout=180) as r:
        data = json.loads(r.read())
    cache.write_text(json.dumps(data))
    return data


def polygons(data, origin, keep):
    """shapely polygons (in the ENU frame at origin) of the closed ways and multipolygon outers that keep(tags)."""
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    out = []
    for el in data["elements"]:
        if not keep(el.get("tags", {})):
            continue
        rings = [el.get("geometry")] if el["type"] == "way" else \
            [m.get("geometry") for m in el.get("members", []) if m.get("role") == "outer"]
        for g in rings:
            if not g or len(g) < 4:
                continue
            p = tr.to_enu([q["lon"] for q in g], [q["lat"] for q in g], origin)[:, :2]
            poly = Polygon(p).buffer(0)
            if poly.area > 0:
                out.append(poly)
    return unary_union(out) if out else None


def lines(data, origin, keep):
    from shapely.geometry import LineString
    out = []
    for el in data["elements"]:
        g = el.get("geometry") or []
        if el["type"] == "way" and len(g) > 1 and keep(el.get("tags", {})):
            out.append(LineString(tr.to_enu([q["lon"] for q in g], [q["lat"] for q in g], origin)[:, :2]))
    return out


def area_eyes(open_areas, disc):
    from shapely import contains_xy
    a = open_areas.intersection(disc)
    if a.is_empty:
        return np.zeros((0, 2))
    x0, y0, x1, y1 = a.bounds
    gx, gy = np.meshgrid(np.arange(x0, x1, STEP_M), np.arange(y0, y1, STEP_M))
    p = np.c_[gx.ravel(), gy.ravel()]
    return p[contains_xy(a, p[:, 0], p[:, 1])]


def lonlat(xy, origin):
    return np.c_[origin[0] + xy[:, 0] / tr.KX(origin[1]), origin[1] + xy[:, 1] / tr.KY]


def run(name, st, pc_dir: Path, index: Path, out: Path):
    from pyproj import Transformer
    from shapely import contains_xy
    from shapely.geometry import Point
    from shapely.ops import unary_union
    out.mkdir(parents=True, exist_ok=True)
    origin = (st["lon"], st["lat"])
    gates = st.get("gates") or [{"name": st["label"] + "駅", "lon": st["lon"], "lat": st["lat"]}]
    gxy = tr.to_enu([g["lon"] for g in gates], [g["lat"] for g in gates], origin)[:, :2]
    reach = WALK_M + float(np.max(np.hypot(*gxy.T)))          # the farthest eye from the station
    bbox = tr.bbox_around(*origin, reach + 20)
    w, s, e, n = bbox
    ways = overpass(f'[out:json][timeout:120];(way["highway"]({s},{w},{n},{e});'
                    f'way["railway"]({s},{w},{n},{e});'
                    f'nwr["place"="square"]({s},{w},{n},{e});nwr["leisure"~"park|garden|plaza"]({s},{w},{n},{e});'
                    f'nwr["natural"="water"]({s},{w},{n},{e});nwr["water"]({s},{w},{n},{e}););out tags geom;',
                    out / f"osm_{round(reach)}.json")
    walk = unary_union([Point(*g).buffer(WALK_M, 128) for g in gxy])   # within WALK_M of some gate
    # 1. eyes
    streets = {"elements": [el for el in ways["elements"] if el["type"] == "way" and "highway" in el.get("tags", {})]}
    xy_w, _, _, _ = tr.eyes_along(streets, bbox, origin)
    xy_w = xy_w[contains_xy(walk, xy_w[:, 0], xy_w[:, 1])] if len(xy_w) else np.zeros((0, 2))
    open_areas = polygons(ways, origin, lambda t: t.get("place") == "square" or t.get("highway") == "pedestrian"
                          or t.get("leisure") in ("park", "garden", "plaza"))
    xy_a = area_eyes(open_areas, walk) if open_areas is not None else np.zeros((0, 2))
    xy = np.r_[xy_w, xy_a]
    kind = np.r_[np.full(len(xy_w), "way"), np.full(len(xy_a), "area")]
    water = polygons(ways, origin, lambda t: t.get("natural") == "water" or "water" in t)
    if water is not None:
        dry = ~contains_xy(water, xy[:, 0], xy[:, 1])
        xy, kind = xy[dry], kind[dry]
    # 2. walking from every gate
    net = Network([dict(tags=el.get("tags", {}), xy=tr.to_enu([q["lon"] for q in el["geometry"]],
                                                              [q["lat"] for q in el["geometry"]], origin)[:, :2])
                   for el in ways["elements"] if el["type"] == "way" and len(el.get("geometry") or []) > 1],
                  step=STEP_M)
    on_foot = np.array([net.from_point(g, xy, limit=WALK_M) for g in gxy])      # (gates, eyes)
    keep = np.isfinite(on_foot).any(0)
    xy, kind, on_foot = xy[keep], kind[keep], on_foot[:, keep]
    print(f"{name}: {len(xy)} eyes within {WALK_M:.0f} m on foot of a gate "
          f"({(kind == 'way').sum()} on ways, {(kind == 'area').sum()} in areas); "
          + ", ".join(f"{g['name']} {int(np.isfinite(d).sum())}" for g, d in zip(gates, on_foot)), flush=True)
    # 3. point cloud
    tf = Transformer.from_crs(4326, 6677, always_xy=True)
    ll = lonlat(xy, origin)
    px, py = (np.asarray(v) for v in tf.transform(ll[:, 0], ll[:, 1]))
    x0, y0 = tf.transform(*origin)
    half = reach + RADIUS_M + 20
    rows = list(csv.DictReader(open(index), delimiter="\t"))
    kx, ky = tr.KX(origin[1]), tr.KY
    near = [r for r in rows if abs(float(r["lon"]) - origin[0]) * kx < half + 250
            and abs(float(r["lat"]) - origin[1]) * ky < half + 200]
    names = [r["mesh"] for r in near if (pc_dir / f"{r['mesh']}.zip").exists()]
    lacking = [r["url"] for r in near if not (pc_dir / f"{r['mesh']}.zip").exists()]
    if lacking:
        (out / "lacking_sheets.txt").write_text("\n".join(lacking) + "\n")
        print(f"{name}: {len(lacking)} sheets not on disk, listed in lacking_sheets.txt", flush=True)
    res = {}
    for g in (COARSE_M, FINE_M):
        dsm, dtm, used, loaded = pc_svf.grids(pc_dir, names, x0, y0, half, res=g)
        res[g] = (dsm, dtm, loaded, (x0 - half, y0 + half))
    from scipy import ndimage
    dsm, dtm, loaded, corner = res[COARSE_M]
    edge = ndimage.distance_transform_edt(loaded) * COARSE_M      # metres to the nearest cell not read
    col = np.floor((px - corner[0]) / COARSE_M).astype(int)
    row = np.floor((corner[1] - py) / COARSE_M).astype(int)
    measured = edge[row, col] >= RADIUS_M
    ground = dtm[row, col]
    under = dsm[row, col] - ground > HEADROOM_M        # a deck, a canopy or an eave over the eye's cell
    # The point cloud calls a pedestrian deck or a station roof deck "ground" too. Where its ground stands more than
    # HEADROOM_M off the GSI DEM, the eye is not where the OSM way is (at street level), so it is left out.
    from buildings.gsi_footprints import dem_grid_sampler
    from shared_cache import gsi_dir
    dem = dem_grid_sampler(tr.bbox_around(*origin, reach + 20), gsi_dir())(ll[:, 0], ll[:, 1])
    off_ground = np.abs(ground - dem) > HEADROOM_M
    eyes = np.c_[px, py, ground + EYE_M]
    ok = measured & ~under & ~off_ground
    from geo.sun_hours import day_positions
    _, sun_az, sun_el = day_positions(*origin, WINTER_DAY, *SUN_HOURS, SUN_STEP_MIN)
    svf = np.full(len(xy), np.nan)
    sun = np.full(len(xy), np.nan)                     # hours of sun on the winter solstice, 8 to 16
    sky = sv.raster_skyline(dsm, corner, COARSE_M, eyes[ok], bins=180, radius=RADIUS_M, start=1.0)
    svf[ok] = [sv.svf_from_skyline(k) for k in sky]
    sun[ok] = sv.sunlit(sky, sun_az, sun_el).sum(1) * SUN_STEP_MIN / 60
    print(f"{name}: {int(ok.sum())} eyes read ({int((~measured).sum())} too near the edge of the sheets, "
          f"{int(under.sum())} under something, {int((off_ground & ~under).sum())} on a deck or off the DEM by more "
          f"than {HEADROOM_M} m)", flush=True)
    fdsm, _, _, fcorner = res[FINE_M]
    fine = np.full(len(xy), np.nan)
    fsun = np.full(len(xy), np.nan)
    # 4. picks per gate, within WALK_M of it on foot: the longest winter sun, then the most sky
    picks = []
    for g, gp, dist in zip(gates, gxy, on_foot):
        cand = np.nonzero(ok & np.isfinite(dist))[0]
        top = cand[np.lexsort((-svf[cand], -sun[cand]))][:REFINE]
        todo = top[np.isnan(fine[top])]
        if len(todo):
            fsky = sv.raster_skyline(fdsm, fcorner, FINE_M, eyes[todo], bins=360, radius=RADIUS_M)
            fine[todo] = [sv.svf_from_skyline(q) for q in fsky]
            fsun[todo] = sv.sunlit(fsky, sun_az, sun_el).sum(1) * SUN_STEP_MIN / 60
        chosen = []
        for i in top[np.lexsort((-fine[top], -fsun[top]))]:
            if all(np.hypot(*(xy[i] - xy[j])) >= APART_M for j in chosen):
                chosen.append(int(i))
            if len(chosen) == PICKS:
                break
        for r, i in enumerate(chosen, 1):
            picks.append(dict(gate=g["name"], gate_certain=g.get("certain", True), rank=r,
                              lon=round(float(ll[i, 0]), 7), lat=round(float(ll[i, 1]), 7),
                              east=round(float(xy[i, 0]), 1), north=round(float(xy[i, 1]), 1),
                              on_foot_m=round(float(dist[i])), straight_m=round(float(np.hypot(*(xy[i] - gp)))),
                              kind=str(kind[i]), winter_sun_h_pointcloud=round(float(fsun[i]), 2),
                              svf_pointcloud=round(float(fine[i]), 3)))
    plateau_upper(origin, picks, out, reach)
    (out / "picks.json").write_text(json.dumps(picks, ensure_ascii=False, indent=1) + "\n")
    with open(out / "eyes.csv", "w", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(["lon", "lat", "east", "north", "kind", "measured", "under", "off_ground", "svf_coarse", "svf_fine",
                     "winter_sun_h_coarse", "winter_sun_h_fine"]
                    + [f"on_foot_{g['name']}" for g in gates])
        for i in range(len(xy)):
            wr.writerow([round(ll[i, 0], 7), round(ll[i, 1], 7), round(xy[i, 0], 1), round(xy[i, 1], 1), kind[i],
                         int(measured[i]), int(under[i]), int(off_ground[i]), None if np.isnan(svf[i]) else round(svf[i], 4),
                         None if np.isnan(fine[i]) else round(fine[i], 4),
                         None if np.isnan(sun[i]) else round(sun[i], 2), None if np.isnan(fsun[i]) else round(fsun[i], 2)]
                        + [None if np.isinf(d[i]) else round(float(d[i])) for d in on_foot])
    from plot_open_sky import draw
    draw(out, st["label"], xy, sun, [], picks, res[COARSE_M], (x0, y0), reach,
         [(g["name"], gp, 0) for g, gp in zip(gates, gxy)])
    for p in picks:
        print(f"  {p['gate']} #{p['rank']}: winter sun {p['winter_sun_h_pointcloud']} h, SVF point cloud {p['svf_pointcloud']}, PLATEAU {p.get('svf_plateau')}, "
              f"{p['on_foot_m']} m on foot ({p['straight_m']} m straight), {p['kind']}, {p['lat']}, {p['lon']}", flush=True)


def plateau_upper(origin, picks, out: Path, reach=WALK_M):
    """The PLATEAU++ SVF (buildings, bridges, LOD3 roads) of each pick, in place: the upper bound."""
    if not picks:
        return
    from buildings import plateau_pp
    from buildings.gsi_footprints import dem_grid_sampler
    from buildings.plateau_mesh import GEOID_M, manifest_triangles
    from shared_cache import gsi_dir
    box = plateau_pp.cached(tr.bbox_around(*origin, reach + RADIUS_M))
    tris = manifest_triangles(box, *origin).astype(float)
    half = round(reach + RADIUS_M)
    extra = tr.layer_triangles({"layers": LAYERS}, tr.bbox_around(*origin, half), origin, out / f"box_{half}")
    every = np.concatenate([tris, extra]) if len(extra) else tris
    xy = np.array([[p["east"], p["north"]] for p in picks])
    ll = np.array([[p["lon"], p["lat"]] for p in picks])
    ground = dem_grid_sampler(tr.bbox_around(*origin, reach + 50), gsi_dir())(ll[:, 0], ll[:, 1]) + GEOID_M
    eyes = np.c_[xy, ground + EYE_M]
    svf, _ = sv.sky_view_factors(every, eyes, bins=360, radius=RADIUS_M)
    for p, v in zip(picks, svf):
        p["svf_plateau"] = round(float(v), 3)


def main(argv):
    pc_dir, index = Path(argv[0]), Path(argv[1])
    stations = {k: v for k, v in json.loads((HERE / "stations.json").read_text()).items() if not k.startswith("_")}
    for name in argv[2:] or list(stations):
        run(name, stations[name], pc_dir, index, HERE / "out" / "open_sky" / name)
    print("== done ==", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
