"""Trial: the places with the most open sky within a walk of a station, a few on each side of its tracks.

    OVERPASS_URL=<own Overpass interpreter> uv run --no-project --with laspy --with numpy --with scipy \
        --with pyproj --with shapely --with matplotlib --with pillow --with DracoPy python \
        projects/_ideas/tokyo-sky-view-factor/trial/open_sky.py <point cloud dir> <sheet index tsv> [<station> ...]

For every station in stations.json:

1. Eyes: every STEP_M metres along the ground-level OSM ways (svf_trial.eyes_along) and on a STEP_M grid inside
   squares, pedestrian areas and parks, within WALK_M of the station in a straight line, not in water.
2. Sides: the disc of WALK_M cut by a straight line along each main direction of the railways (not in tunnels)
   within CORRIDOR_NEAR_M of the station: two halves for one corridor, four quarters where two lines cross.
3. SVF from the point cloud (the lower bound: it sees from above only, so trees and whatever is under a viaduct or
   an eave are solid). A first pass on a COARSE_M grid for every eye, a second on a FINE_M grid for the best
   REFINE per side. Eyes with something over them in the point cloud (higher than HEADROOM_M) are left out, and eyes
   less than RADIUS_M from the edge of the sheets read are refused: past it the grid holds no measurement.
4. Picks: per side, the best PICKS eyes at least APART_M from each other. For them the PLATEAU++ SVF (the upper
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
from geo import sky_view as sv  # noqa: E402

WALK_M = 400.0           # five minutes on foot, in a straight line for now
STEP_M = 5.0
MIN_SIDE_M2 = 10000.0    # a piece of the disc smaller than a hectare is not a side
CORRIDOR_NEAR_M = 200.0
CORRIDOR_SPLIT_DEG = 40.0
RADIUS_M = 300.0
COARSE_M, FINE_M = 1.0, 0.5
REFINE = 150
PICKS, APART_M = 2, 150.0
HEADROOM_M = 2.5
EYE_M = 1.5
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


def corridors(rails, near=CORRIDOR_NEAR_M):
    """The railway corridors through the station: [(point, unit direction)], one per main direction of the tracks
    within `near` metres (directions apart by more than CORRIDOR_SPLIT_DEG make another corridor, so a crossing of
    two lines, as at Akihabara, gives two). Each passes through the length-weighted middle of its tracks."""
    from shapely.geometry import Point
    zone = Point(0, 0).buffer(near)
    segs = []
    for r in rails:
        c = r.intersection(zone)
        for g in getattr(c, "geoms", [c]):
            q = np.asarray(g.coords) if not g.is_empty and g.geom_type == "LineString" else np.zeros((0, 2))
            for a, b in zip(q[:-1], q[1:]):
                d = b - a
                if np.hypot(*d) > 0:
                    segs.append((a, b, np.hypot(*d), np.degrees(np.arctan2(d[0], d[1])) % 180))
    if not segs:
        return []
    ang = np.array([x[3] for x in segs])
    wt = np.array([x[2] for x in segs])
    hist = np.array([wt[np.minimum(np.abs(ang - a), 180 - np.abs(ang - a)) < 10].sum() for a in range(180)])
    found = []
    for a in np.argsort(-hist):
        if hist[a] < 0.2 * hist.max():
            break
        if all(min(abs(a - b), 180 - abs(a - b)) > CORRIDOR_SPLIT_DEG for b in found):
            found.append(int(a))
    out = []
    for a in found:
        m = np.minimum(np.abs(ang - a), 180 - np.abs(ang - a)) < CORRIDOR_SPLIT_DEG / 2
        mid = np.array([(x[0] + x[1]) / 2 for x in segs])[m]
        centre = (mid * wt[m, None]).sum(0) / wt[m].sum()
        out.append((centre, np.array([np.sin(np.radians(a)), np.cos(np.radians(a))])))
    return out


def sides(rails, disc):
    """The disc cut by the corridor lines: two halves for one corridor, four quarters for two."""
    from shapely.geometry import LineString
    from shapely.ops import split
    pieces = [disc]
    for c, d in corridors(rails):
        cut = LineString([c - 2 * WALK_M * d, c + 2 * WALK_M * d])
        pieces = [g for p in pieces for g in split(p, cut).geoms]
    return [p for p in pieces if p.area >= MIN_SIDE_M2]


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
    out.mkdir(parents=True, exist_ok=True)
    origin = (st["lon"], st["lat"])
    bbox = tr.bbox_around(*origin, WALK_M + 20)
    w, s, e, n = bbox
    ways = overpass(f'[out:json][timeout:120];(way["highway"]({s},{w},{n},{e});'
                    f'way["railway"]({s},{w},{n},{e});'
                    f'nwr["place"="square"]({s},{w},{n},{e});nwr["leisure"~"park|garden|plaza"]({s},{w},{n},{e});'
                    f'nwr["natural"="water"]({s},{w},{n},{e});nwr["water"]({s},{w},{n},{e}););out tags geom;',
                    out / "osm.json")
    disc = Point(0, 0).buffer(WALK_M, 128)
    # 1. eyes
    streets = {"elements": [el for el in ways["elements"] if el["type"] == "way" and "highway" in el.get("tags", {})]}
    xy_w, _, _, _ = tr.eyes_along(streets, bbox, origin)
    xy_w = xy_w[np.hypot(*xy_w.T) <= WALK_M] if len(xy_w) else np.zeros((0, 2))
    open_areas = polygons(ways, origin, lambda t: t.get("place") == "square" or t.get("highway") == "pedestrian"
                          or t.get("leisure") in ("park", "garden", "plaza"))
    xy_a = area_eyes(open_areas, disc) if open_areas is not None else np.zeros((0, 2))
    xy = np.r_[xy_w, xy_a]
    kind = np.r_[np.full(len(xy_w), "way"), np.full(len(xy_a), "area")]
    water = polygons(ways, origin, lambda t: t.get("natural") == "water" or "water" in t)
    if water is not None:
        dry = ~contains_xy(water, xy[:, 0], xy[:, 1])
        xy, kind = xy[dry], kind[dry]
    # 2. sides
    rails = lines(ways, origin, lambda t: t.get("railway") in ("rail", "light_rail", "monorail")
                  and t.get("tunnel", "no") == "no" and not t.get("layer", "0").startswith("-"))
    pieces = sides(rails, disc)
    side = np.full(len(xy), -1)
    for k, p in enumerate(pieces):
        side[contains_xy(p, xy[:, 0], xy[:, 1])] = k
    xy, kind, side = xy[side >= 0], kind[side >= 0], side[side >= 0]
    print(f"{name}: {len(xy)} eyes ({(kind == 'way').sum()} on ways, {(kind == 'area').sum()} in areas), "
          f"{len(pieces)} sides", flush=True)
    # 3. point cloud
    tf = Transformer.from_crs(4326, 6677, always_xy=True)
    ll = lonlat(xy, origin)
    px, py = (np.asarray(v) for v in tf.transform(ll[:, 0], ll[:, 1]))
    x0, y0 = tf.transform(*origin)
    half = WALK_M + RADIUS_M + 20
    rows = list(csv.DictReader(open(index), delimiter="\t"))
    kx, ky = tr.KX(origin[1]), tr.KY
    names = [r["mesh"] for r in rows if abs(float(r["lon"]) - origin[0]) * kx < half + 250
             and abs(float(r["lat"]) - origin[1]) * ky < half + 200 and (pc_dir / f"{r['mesh']}.zip").exists()]
    res = {}
    for g in (COARSE_M, FINE_M):
        dsm, dtm, used, loaded = pc_svf.grids(pc_dir, names, x0, y0, half, res=g)
        res[g] = (dsm, dtm, loaded, (x0 - half, y0 + half))
    from scipy import ndimage
    dsm, dtm, loaded, corner = res[COARSE_M]
    reach = ndimage.distance_transform_edt(loaded) * COARSE_M      # metres to the nearest cell not read
    col = np.floor((px - corner[0]) / COARSE_M).astype(int)
    row = np.floor((corner[1] - py) / COARSE_M).astype(int)
    measured = reach[row, col] >= RADIUS_M
    ground = dtm[row, col]
    over = dsm[row, col] - ground
    under = over > HEADROOM_M                         # a deck, a canopy or an eave over the eye's cell
    eyes = np.c_[px, py, ground + EYE_M]
    ok = measured & ~under
    svf = np.full(len(xy), np.nan)
    svf[ok] = [sv.svf_from_skyline(k) for k in sv.raster_skyline(dsm, corner, COARSE_M, eyes[ok], bins=180,
                                                                  radius=RADIUS_M, start=1.0)]
    print(f"{name}: {int(ok.sum())} eyes read ({int((~measured).sum())} too near the edge of the sheets, "
          f"{int(under.sum())} under something)", flush=True)
    fdsm, fdtm, _, fcorner = res[FINE_M]
    fine = np.full(len(xy), np.nan)
    for k in range(len(pieces)):
        cand = np.nonzero(ok & (side == k))[0]
        cand = cand[np.argsort(-svf[cand])][:REFINE]
        if len(cand):
            fine[cand] = [sv.svf_from_skyline(q) for q in
                          sv.raster_skyline(fdsm, fcorner, FINE_M, eyes[cand], bins=360, radius=RADIUS_M)]
    # 4. picks per side
    picks = []
    for k, p in enumerate(pieces):
        cand = np.nonzero(np.isfinite(fine) & (side == k))[0]
        chosen = []
        for i in cand[np.argsort(-fine[cand])]:
            if all(np.hypot(*(xy[i] - xy[j])) >= APART_M for j in chosen):
                chosen.append(int(i))
            if len(chosen) == PICKS:
                break
        c = p.centroid
        for r, i in enumerate(chosen, 1):
            picks.append(dict(side=k, side_centre_bearing=round(float(np.degrees(np.arctan2(c.x, c.y)) % 360)),
                              rank_in_side=r, lon=round(float(ll[i, 0]), 7), lat=round(float(ll[i, 1]), 7),
                              east=round(float(xy[i, 0]), 1), north=round(float(xy[i, 1]), 1),
                              walk_m=round(float(np.hypot(*xy[i]))), kind=str(kind[i]),
                              svf_pointcloud=round(float(fine[i]), 3)))
    plateau_upper(origin, picks, out)
    (out / "picks.json").write_text(json.dumps(picks, ensure_ascii=False, indent=1) + "\n")
    with open(out / "eyes.csv", "w", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(["lon", "lat", "east", "north", "kind", "side", "measured", "under", "svf_coarse", "svf_fine"])
        for i in range(len(xy)):
            wr.writerow([round(ll[i, 0], 7), round(ll[i, 1], 7), round(xy[i, 0], 1), round(xy[i, 1], 1), kind[i],
                         side[i], int(measured[i]), int(under[i]), None if np.isnan(svf[i]) else round(svf[i], 4),
                         None if np.isnan(fine[i]) else round(fine[i], 4)])
    from plot_open_sky import draw
    draw(out, st["label"], xy, svf, pieces, picks, res[COARSE_M], (x0, y0), WALK_M)
    for p in picks:
        print(f"  side {p['side']} ({p['side_centre_bearing']} deg) #{p['rank_in_side']}: SVF point cloud "
                  f"{p['svf_pointcloud']}, PLATEAU {p.get('svf_plateau')}, {p['walk_m']} m, {p['kind']}, "
                  f"{p['lat']}, {p['lon']}", flush=True)


def plateau_upper(origin, picks, out: Path):
    """The PLATEAU++ SVF (buildings, bridges, LOD3 roads) of each pick, in place: the upper bound."""
    if not picks:
        return
    from buildings import plateau_pp
    from buildings.gsi_footprints import dem_grid_sampler
    from buildings.plateau_mesh import GEOID_M, manifest_triangles
    from shared_cache import gsi_dir
    box = plateau_pp.cached(tr.bbox_around(*origin, WALK_M + RADIUS_M))
    tris = manifest_triangles(box, *origin).astype(float)
    extra = tr.layer_triangles({"layers": LAYERS}, tr.bbox_around(*origin, WALK_M + RADIUS_M), origin, out)
    every = np.concatenate([tris, extra]) if len(extra) else tris
    xy = np.array([[p["east"], p["north"]] for p in picks])
    ll = np.array([[p["lon"], p["lat"]] for p in picks])
    ground = dem_grid_sampler(tr.bbox_around(*origin, WALK_M + 50), gsi_dir())(ll[:, 0], ll[:, 1]) + GEOID_M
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
