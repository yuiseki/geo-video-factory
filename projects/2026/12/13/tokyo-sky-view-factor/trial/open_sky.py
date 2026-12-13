"""Trial: the sunniest, most open places just outside a station: within NEAR_M of its polygon.

    OVERPASS_URL=<own Overpass interpreter> uv run --no-project --with laspy --with numpy --with scipy \
        --with pyproj --with shapely --with matplotlib --with pillow --with DracoPy python \
        projects/2026/12/13/tokyo-sky-view-factor/trial/open_sky.py <point cloud dir> <sheet index tsv> [<station> ...]

For every station in stations.json:

1. Eyes: every STEP_M metres along the ground-level OSM ways one can stand on (STAND_HIGHWAYS: not carriageways) and on a STEP_M grid inside
   squares, pedestrian areas and parks, not in water nor within RAIL_CLEAR_M of a track, within NEAR_M of the station polygon (stations_n02.geojson,
   built by station_polygons.py from 国土数値情報 N02 as tokyo-dominated-by-konbini does): the same yardstick for
   every station, whatever OSM holds of its gates.
2. SVF and sun from the point cloud (the lower bound: it sees from above only, so trees and whatever is under a
   viaduct or an eave are solid). A first pass on a COARSE_M grid for every eye, a second on a FINE_M grid for the
   best REFINE. Eyes with something over them in the point cloud (higher than HEADROOM_M), eyes whose point cloud
   ground is off the GSI DEM by more than HEADROOM_M (a pedestrian deck) and eyes less than RADIUS_M from the edge
   of the sheets read are left out. The sun is seen where it stands above the skyline; its hours are counted on
   WINTER_DAY between SUN_HOURS.
3. Picks: the PICKS eyes with the longest winter sun, the most sky breaking ties, at least APART_M apart. Each is
   named by its side of the station (8 points of the compass from the polygon's centre) and by the gate in
   stations.json nearest on foot (walk.Network), where the station lists gates. For them the PLATEAU++ SVF (the
   upper bound: buildings, bridges and LOD3 roads only) is computed too.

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
sys.path.insert(0, str(HERE.parents[5] / "packages" / "pipeline"))

import pc_svf  # noqa: E402
import svf_trial as tr  # noqa: E402
from walk import Network  # noqa: E402
from geo import sky_view as sv  # noqa: E402

NEAR_M = 200.0           # the station polygon (stations_n02.geojson) buffered by this much: "just outside the station"
STEP_M = 5.0
GATE_NEAR_M = 60.0       # a named JR entrance in OSM this close to the station polygon is one of its gates
GATE_LIMIT_M = 300.0     # a gate farther than this on foot is not named for a pick: at 新宿 the 西口 gates are not in OSM, and the nearest named one, 557 m away, would mislead
STAND_HIGHWAYS = {"footway", "path", "pedestrian", "living_street"}
RAIL_CLEAR_M = 4.0       # eyes this close to a track (not in a tunnel) are left out
JOIN_M = 5.0             # ways whose vertices come this close are joined (sidewalks drawn beside the road)
RADIUS_M = 300.0
COARSE_M, FINE_M = 1.0, 0.5
REFINE = 150
PICKS, APART_M = 3, 150.0
HEADROOM_M = 2.5
EYE_M = 1.5
DECK_FLAT_M = 0.5        # a deck's surface rises and falls less than this over 3 m: tree crowns and roof edges more (上野
                         # 2026-12-13: パンダ橋 0.02 m, a footbridge under trees 2.9 m, a building beside 両大師橋 8.3 m)
WINTER_DAY = "2026-12-22"   # the winter solstice
SUN_HOURS = (8, 16)         # true solar time (真太陽時): the hours the Building Standards Act counts for shade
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


def outdoors(tags):
    """At street level and open: not underground, on a deck, indoors or roofed (新宿's 西口地下広場 and the deck
    新宿西口 are pedestrian areas too; an eye there would be put on the ground below or above)."""
    return (tags.get("layer", "0").strip() == "0" and tags.get("tunnel", "no") == "no" and tags.get("bridge", "no") == "no"
            and tags.get("indoor", "no") == "no" and tags.get("covered", "no") == "no"
            and not tags.get("level", "0").lstrip().startswith("-") and tags.get("location") != "underground")


DECKS = os.environ.get("OPEN_SKY_DECKS") == "1"   # trial: also eyes on pedestrian decks (上野駅's ペデストリアンデッキ)


def on_deck(tags):
    """A way or area one can stand on above the street, open to the sky: a footway bridge, a deck on layer 1 or up."""
    if tags.get("highway") not in STAND_HIGHWAYS or tags.get("footway") == "crossing" or "crossing" in tags:
        return False
    if any(tags.get(k, "no") not in ("no", "") for k in ("tunnel", "covered", "indoor")):
        return False
    if tags.get("access") in ("customers", "private", "no"):       # inside the gates, or closed to the public
        return False
    up = tags.get("bridge", "no") not in ("no", "")
    try:
        up = up or float(tags.get("layer", "0").split(";")[0]) > 0
    except ValueError:
        pass
    return up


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


def solar_noon_clock(lon, lat, day=WINTER_DAY):
    """The clock time (JST, hours) at which the sun crosses the meridian at lon, lat on `day`: the highest of its
    elevations a second apart between 11:00 and 12:30."""
    from datetime import datetime, timedelta, timezone
    from geo.sun_hours import sun_position
    start = datetime.fromisoformat(day).replace(tzinfo=timezone(timedelta(hours=9))) + timedelta(hours=11)
    times = [start + timedelta(seconds=s) for s in range(0, 5400)]
    _, el = sun_position(lon, lat, times)
    return 11 + int(np.argmax(el)) / 3600


def solar_window(lon, lat, day=WINTER_DAY):
    """SUN_HOURS in true solar time, as clock hours (JST): in Tokyo about 21 minutes earlier than 8:00 to 16:00."""
    off = solar_noon_clock(lon, lat, day) - 12
    return SUN_HOURS[0] + off, SUN_HOURS[1] + off


def station_polygon(label, origin):
    """The station's polygon from stations_n02.geojson (station_polygons.py), in the ENU frame at origin."""
    from shapely.geometry import shape
    from shapely.ops import transform
    for f in json.loads((HERE / "stations_n02.geojson").read_text())["features"]:
        if f["properties"]["name"] == label:
            return transform(lambda x, y, z=None: tuple(tr.to_enu(np.atleast_1d(x), np.atleast_1d(y), origin)[:, :2].T),
                             shape(f["geometry"]))
    raise KeyError(f"{label} is not in stations_n02.geojson")


def near_dist(st, origin, p):
    from shapely.geometry import Point
    return station_polygon(st["label"], origin).distance(Point(*p))


def compass(v):
    """The 8-point direction of v (east, north) in Japanese, as the station's side: 東, 北東, ..."""
    names = ["北", "北東", "東", "南東", "南", "南西", "西", "北西"]
    return names[int(((np.degrees(np.arctan2(v[0], v[1])) % 360) + 22.5) // 45) % 8] + "側"


def nearest_gate_fields(gname, metres):
    return dict(gate=gname, gate_on_foot_m=None if metres is None else round(float(metres)))


def nearest_gates(ways, origin, gates, gxy, points):
    """For each point, the gate (stations.json) nearest on foot, and how far: {gate, gate_on_foot_m}. None when the
    station lists no gates or none is within GATE_LIMIT_M on foot."""
    if not gates:
        return [nearest_gate_fields(None, None) for _ in points]
    net = Network([dict(tags=el.get("tags", {}), xy=tr.to_enu([q["lon"] for q in el["geometry"]],
                                                              [q["lat"] for q in el["geometry"]], origin)[:, :2])
                   for el in ways["elements"] if el["type"] == "way" and len(el.get("geometry") or []) > 1],
                  step=STEP_M, join=JOIN_M)
    d = np.array([net.from_point(g, points, limit=GATE_LIMIT_M) for g in gxy])      # (gates, points)
    out = []
    for k in range(len(points)):
        j = int(np.argmin(d[:, k]))
        out.append(nearest_gate_fields(gates[j]["name"], d[j, k]) if np.isfinite(d[j, k])
                   else nearest_gate_fields(None, None))
    return out


def run(name, st, pc_dir: Path, index: Path, out: Path):
    from pyproj import Transformer
    from shapely import contains_xy
    from shapely.geometry import Point
    from shapely.ops import unary_union
    out.mkdir(parents=True, exist_ok=True)
    origin = (st["lon"], st["lat"])
    gates = st.get("gates") or []
    gxy = tr.to_enu([g["lon"] for g in gates], [g["lat"] for g in gates], origin)[:, :2] if gates else np.zeros((0, 2))
    around = station_polygon(st["label"], origin).buffer(NEAR_M, 64)
    reach = float(np.max(np.hypot(*np.asarray(around.exterior.coords).T)))    # the farthest eye from the station node
    bbox = tr.bbox_around(*origin, reach + 20)
    w, s, e, n = bbox
    ways = overpass(f'[out:json][timeout:120];(way["highway"]({s},{w},{n},{e});'
                    f'way["railway"]({s},{w},{n},{e});'
                    f'nwr["place"="square"]({s},{w},{n},{e});nwr["leisure"~"park|garden|plaza"]({s},{w},{n},{e});'
                    f'nwr["natural"="water"]({s},{w},{n},{e});nwr["water"]({s},{w},{n},{e}););out tags geom;',
                    out / f"osm_{round(reach)}.json")
    walk = around
    # 1. eyes
    # Only where one can stop and stand: footways, paths, pedestrian streets and squares, living streets. The middle
    # of a carriageway, a crosswalk included, is not a place to go and look at the sky, however open it is.
    streets = {"elements": [el for el in ways["elements"] if el["type"] == "way"
                            and el.get("tags", {}).get("highway") in STAND_HIGHWAYS
                            and el["tags"].get("footway") != "crossing" and "crossing" not in el["tags"]]}
    xy_w, _, _, _ = tr.eyes_along(streets, bbox, origin)
    xy_w = xy_w[contains_xy(walk, xy_w[:, 0], xy_w[:, 1])] if len(xy_w) else np.zeros((0, 2))
    open_areas = polygons(ways, origin, lambda t: (t.get("place") == "square" or t.get("highway") == "pedestrian"
                                                   or t.get("leisure") in ("park", "garden", "plaza")) and outdoors(t))
    xy_a = area_eyes(open_areas, walk) if open_areas is not None else np.zeros((0, 2))
    xy = np.r_[xy_w, xy_a]
    kind = np.r_[np.full(len(xy_w), "way"), np.full(len(xy_a), "area")]
    if DECKS:
        # eyes_along keeps street-level ways only: hand it the decks with their layer and bridge tags taken off
        decks = {"elements": [dict(el, tags={k: v for k, v in el["tags"].items() if k not in ("layer", "bridge")})
                              for el in ways["elements"] if el["type"] == "way" and on_deck(el.get("tags", {}))
                              and el["tags"].get("area") != "yes"]}
        xy_d = tr.eyes_along(decks, bbox, origin)[0] if decks["elements"] else np.zeros((0, 2))
        xy_d = xy_d[contains_xy(walk, xy_d[:, 0], xy_d[:, 1])] if len(xy_d) else np.zeros((0, 2))
        deck_areas = polygons(ways, origin, lambda t: (t.get("highway") == "pedestrian" or t.get("place") == "square")
                              and on_deck(dict(t, highway="pedestrian")))
        xy_da = area_eyes(deck_areas, walk) if deck_areas is not None else np.zeros((0, 2))
        # a rooftop car park's aisles are drawn as footways too (上野駅's Times on the station roof): not a deck to stand on
        parking = overpass(f'[out:json][timeout:120];nwr["amenity"="parking"]({s},{w},{n},{e});out tags geom;',
                           out / f"osm_parking_{round(reach)}.json")
        lots = polygons(parking, origin, lambda t: True)
        xy_dk = np.r_[xy_d, xy_da]
        if lots is not None and len(xy_dk):
            xy_dk = xy_dk[~contains_xy(lots, xy_dk[:, 0], xy_dk[:, 1])]
        xy = np.r_[xy, xy_dk]
        kind = np.r_[kind, np.full(len(xy_dk), "deck")]
    # An eye over the tracks stands on a bridge that OSM does not always mark: it would be put on the rail bed below.
    rails = lines(ways, origin, lambda t: t.get("railway") in ("rail", "light_rail", "subway", "monorail")
                  and t.get("tunnel", "no") == "no" and not t.get("layer", "0").startswith("-"))
    if rails:
        from shapely.ops import unary_union
        bed = unary_union(rails).buffer(RAIL_CLEAR_M)
        off = ~contains_xy(bed, xy[:, 0], xy[:, 1])
        print(f"{name}: {int((~off).sum())} eyes over the tracks left out", flush=True)
        xy, kind = xy[off], kind[off]
    water = polygons(ways, origin, lambda t: t.get("natural") == "water" or "water" in t)
    if water is not None:
        dry = ~contains_xy(water, xy[:, 0], xy[:, 1])
        xy, kind = xy[dry], kind[dry]
    print(f"{name}: {len(xy)} eyes within {NEAR_M:.0f} m of the station polygon "
          f"({(kind == 'way').sum()} on ways, {(kind == 'area').sum()} in areas)", flush=True)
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
    from plateau_pp.gsi_dem_grid import dem_grid_sampler
    from shared_cache import gsi_dir
    dem = dem_grid_sampler(tr.bbox_around(*origin, reach + 20), gsi_dir())(ll[:, 0], ll[:, 1])
    off_ground = np.abs(ground - dem) > HEADROOM_M
    # On a deck the point cloud shows the deck as its top surface (dsm) over the street (dtm), or, at a few places, as
    # ground off the DEM. The eye stands on it; a deck eye with neither (dsm and dtm both at the street) is left out.
    deck = kind == "deck"
    surf = dsm[row, col]
    stand = np.where(deck & under, surf, ground)
    eyes = np.c_[px, py, stand + EYE_M]
    from scipy import ndimage as ndi
    rise_fall = (ndi.maximum_filter(dsm, 3) - ndi.minimum_filter(dsm, 3))[row, col]
    ok = measured & np.where(deck, (under | off_ground) & (rise_fall <= DECK_FLAT_M), ~under & ~off_ground)
    from geo.sun_hours import day_positions
    _, sun_az, sun_el = day_positions(*origin, WINTER_DAY, *solar_window(*origin), SUN_STEP_MIN)
    svf = np.full(len(xy), np.nan)
    sun = np.full(len(xy), np.nan)                     # hours of sun on the winter solstice, 8 to 16
    sky = sv.raster_skyline(dsm, corner, COARSE_M, eyes[ok], bins=180, radius=RADIUS_M, start=1.0)
    svf[ok] = [sv.svf_from_skyline(k) for k in sky]
    lit_now = sv.sunlit(sky, sun_az, sun_el)          # (eyes read, sun positions): sunlit at each SUN_STEP_MIN
    sun[ok] = lit_now.sum(1) * SUN_STEP_MIN / 60
    out.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(out / "sunlit.npz", rows=np.nonzero(ok)[0], lit=lit_now)   # rows: eyes.csv rows (0-based)
    print(f"{name}: {int(ok.sum())} eyes read ({int((~measured).sum())} too near the edge of the sheets, "
          f"{int(under.sum())} under something, {int((off_ground & ~under).sum())} on a deck or off the DEM by more "
          f"than {HEADROOM_M} m)", flush=True)
    fdsm, _, _, fcorner = res[FINE_M]
    fine = np.full(len(xy), np.nan)
    fsun = np.full(len(xy), np.nan)
    # 4. picks: the longest winter sun, then the most sky, at least APART_M apart
    cand = np.nonzero(ok)[0]
    top = cand[np.lexsort((-svf[cand], -sun[cand]))][:REFINE]
    fsky = sv.raster_skyline(fdsm, fcorner, FINE_M, eyes[top], bins=360, radius=RADIUS_M)
    fine[top] = [sv.svf_from_skyline(q) for q in fsky]
    fsun[top] = sv.sunlit(fsky, sun_az, sun_el).sum(1) * SUN_STEP_MIN / 60
    chosen = []
    for i in top[np.lexsort((-fine[top], -fsun[top]))]:
        if all(np.hypot(*(xy[i] - xy[j])) >= APART_M for j in chosen):
            chosen.append(int(i))
        if len(chosen) == PICKS:
            break
    exits = nearest_gates(ways, origin, gates, gxy, xy[chosen])
    centre = np.asarray(station_polygon(st["label"], origin).centroid.coords[0])
    picks = []
    for r, i in enumerate(chosen, 1):
        picks.append(dict(rank=r, lon=round(float(ll[i, 0]), 7), lat=round(float(ll[i, 1]), 7),
                          east=round(float(xy[i, 0]), 1), north=round(float(xy[i, 1]), 1),
                          side=compass(xy[i] - centre), from_station_m=round(float(near_dist(st, origin, xy[i]))),
                          **exits[r - 1], kind=str(kind[i]),
                          winter_sun_h_pointcloud=round(float(fsun[i]), 2), svf_pointcloud=round(float(fine[i]), 3)))
    plateau_upper(origin, picks, out, reach)
    # the picks' skylines (FINE_M, 360 bins, degrees; bin k centred at k + 0.5 degrees clockwise from north) and
    # the winter sun's path, for fisheyes and panoramas drawn from what was computed
    at = {int(i): k for k, i in enumerate(top)}
    np.savez_compressed(out / "skylines.npz", skyline=np.stack([fsky[at[i]] for i in chosen]),
                        sun_az=np.asarray(sun_az, float), sun_el=np.asarray(sun_el, float))
    (out / "picks.json").write_text(json.dumps(picks, ensure_ascii=False, indent=1) + "\n")
    with open(out / "eyes.csv", "w", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(["lon", "lat", "east", "north", "kind", "measured", "under", "off_ground", "svf_coarse", "svf_fine",
                     "winter_sun_h_coarse", "winter_sun_h_fine"])
        for i in range(len(xy)):
            wr.writerow([round(ll[i, 0], 7), round(ll[i, 1], 7), round(xy[i, 0], 1), round(xy[i, 1], 1), kind[i],
                         int(measured[i]), int(under[i]), int(off_ground[i]), None if np.isnan(svf[i]) else round(svf[i], 4),
                         None if np.isnan(fine[i]) else round(fine[i], 4),
                         None if np.isnan(sun[i]) else round(sun[i], 2), None if np.isnan(fsun[i]) else round(fsun[i], 2)])
    from plot_open_sky import draw
    draw(out, st["label"], xy, sun, [station_polygon(st["label"], origin), around], picks, res[COARSE_M], (x0, y0),
         reach, [(g["name"], gp, 0) for g, gp in zip(gates, gxy)], walk_m=NEAR_M)
    for p in picks:
        print(f"  #{p['rank']} ({p['side']}, {p['from_station_m']} m from the station polygon): winter sun "
              f"{p['winter_sun_h_pointcloud']} h, SVF point cloud {p['svf_pointcloud']}, PLATEAU {p.get('svf_plateau')}; "
              f"gate {p.get('gate')} {p.get('gate_on_foot_m')} m on foot; {p['kind']}, {p['lat']}, {p['lon']}", flush=True)


def plateau_upper(origin, picks, out: Path, reach=NEAR_M):
    """The PLATEAU++ SVF (buildings, bridges, LOD3 roads) of each pick, in place: the upper bound."""
    if not picks:
        return
    from plateau_pp import plateau_pp
    from plateau_pp.gsi_dem_grid import dem_grid_sampler
    from plateau_pp.plateau_mesh import GEOID_M, manifest_triangles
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


def station_from_polygon(label, out: Path):
    """A station not in stations.json: centred on its N02 polygon, its gates the named JR entrances in OSM
    (railway=train_station_entrance with a name) within GATE_NEAR_M of the polygon."""
    from shapely.geometry import Point, shape
    f = next(f for f in json.loads((HERE / "stations_n02.geojson").read_text())["features"]
             if f["properties"]["name"] == label)
    poly = shape(f["geometry"])
    c = poly.centroid
    st = {"label": label, "lon": round(c.x, 7), "lat": round(c.y, 7)}
    w, s, e, n = poly.buffer(0.002).bounds
    out.mkdir(parents=True, exist_ok=True)
    data = overpass(f'[out:json][timeout:60];node["railway"="train_station_entrance"]["name"]({s},{w},{n},{e});out;',
                    out / "gates_osm.json")
    origin = (st["lon"], st["lat"])
    shape_m = station_polygon(label, origin)
    gates = []
    for el in data["elements"]:
        p = tr.to_enu([el["lon"]], [el["lat"]], origin)[0, :2]
        if shape_m.distance(Point(*p)) <= GATE_NEAR_M:
            gates.append({"name": el["tags"]["name"], "osm_node": el["id"], "lon": el["lon"], "lat": el["lat"],
                          "name_from": "OSM"})
    st["gates"] = gates
    return st


def main(argv):
    pc_dir, index = Path(argv[0]), Path(argv[1])
    stations = {k: v for k, v in json.loads((HERE / "stations.json").read_text()).items() if not k.startswith("_")}
    by_label = {v["label"]: k for k, v in stations.items()}
    for name in argv[2:] or list(stations):
        name = by_label.get(name, name)                  # 上野 is the same as ueno
        out = HERE / "out" / os.environ.get("OPEN_SKY_OUT", "open_sky") / name
        st = stations[name] if name in stations else station_from_polygon(name, out)
        run(name, st, pc_dir, index, out)
    print("== done ==", flush=True)

if __name__ == "__main__":
    main(sys.argv[1:])
