"""Trial: sky view factor along the streets of two places, from PLATEAU++.

    OVERPASS_URL=<own Overpass interpreter> packages/pipeline/.venv/bin/python \
        projects/2026/12/13/tokyo-sky-view-factor/trial/svf_trial.py [<site> ...]

For every site in sites.json: build (or reuse) the PLATEAU++ box of the inner square plus MARGIN_M on every side,
take the OSM streets of the inner square at ground level, put an eye every STEP_M metres along them at EYE_M above
the ground, and compute the SVF of every eye (geo.sky_view). Eyes under a roof (an arcade, a deck, a building over
the street) are flagged and kept out of the ranking. Writes out/<site>/: eyes.csv, summary.json, map.png and
lowest.png (the skylines of the lowest-SVF eyes, as a fisheye seen looking straight up).
"""
from __future__ import annotations

import csv
import json
import os
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[5]
sys.path.insert(0, str(REPO / "packages" / "pipeline"))

from plateau_pp import plateau_pp  # noqa: E402
from plateau_pp.plateau_3d import prepare_tiles  # noqa: E402
from plateau_pp.gsi_dem_grid import dem_grid_sampler  # noqa: E402
from plateau_pp.plateau_mesh import GEOID_M, enu_frame, manifest_triangles  # noqa: E402
from shared_cache import gsi_dir  # noqa: E402
from plateau_pp import glb_spatial as gs  # noqa: E402
from geo import sky_view as sv  # noqa: E402

MARGIN_M = 300.0        # buildings read around the inner square: the SVF radius
STEP_M = 5.0            # eye spacing along a street
EYE_M = 1.5             # eye above the ground
BINS = 360
# Narrower than this from wall to wall, the model has no room for the street OSM draws there: footprints that touch
# across a real alley (Kyojima, 0.28 m). Such eyes are kept in eyes.csv and left out of the ranking.
MIN_WIDTH_M = 0.8
HEADROOM_M = 2.5        # the lowest underside a person walks beneath
# Streets at ground level only: tunnels, bridges, covered and indoor ways, and ways off layer 0 have no ground
# height from the model, or a roof that is not in it.
SKIP = {"tunnel", "bridge", "covered", "indoor"}
KX = lambda lat: 111320 * np.cos(np.radians(lat))  # noqa: E731
KY = 110950


LAYER_URL = "https://api.plateauview.mlit.go.jp/datacatalog/3dtiles/{}/tileset.json"


def layer_triangles(site, bbox, origin, out: Path):
    """Triangles of the other PLATEAU layers the site names (bridges, roads in LOD3), in the frame at origin.
    They hide sky like buildings do, but are kept out of recentre: a viaduct's side is not a street's wall."""
    parts = []
    for layer in site.get("layers", []):
        d = out / "layers" / layer
        if not (d / "manifest.json").exists():
            try:
                prepare_tiles(LAYER_URL.format(layer), bbox, d)
            except ValueError as e:              # no tile of the layer in the box
                print(f"{layer}: {e}", flush=True)
                continue
        parts.append(manifest_triangles(d, *origin).astype(float))
    return np.concatenate(parts) if parts else np.zeros((0, 3, 3))


def bbox_around(lon, lat, half):
    return [lon - half / KX(lat), lat - half / KY, lon + half / KX(lat), lat + half / KY]


def streets(bbox, cache: Path):
    """OSM highway ways in the box (w, s, e, n), from the own Overpass, cached."""
    if cache.exists():
        return json.loads(cache.read_text())
    w, s, e, n = bbox
    q = f'[out:json][timeout:60];way["highway"]({s},{w},{n},{e});out tags geom;'
    url = os.environ["OVERPASS_URL"]
    req = urllib.request.Request(url, data=urllib.parse.urlencode({"data": q}).encode(),
                                 headers={"User-Agent": "geo-video-factory"})
    with urllib.request.urlopen(req, timeout=120) as r:
        data = json.loads(r.read())
    cache.write_text(json.dumps(data))
    return data


def at_ground(tags):
    if any(tags.get(k, "no") not in ("no", "") for k in SKIP):
        return False
    if tags.get("area") == "yes" or tags.get("highway") in ("proposed", "construction", "elevator"):
        return False
    return tags.get("layer", "0") == "0"


def to_enu(lon, lat, origin):
    o, frame = enu_frame(*origin)
    p = np.array([gs._ecef(x, y, 0.0) for x, y in zip(lon, lat)])
    return (p - o) @ frame.T


def eyes_along(data, bbox, origin):
    """(xy (n, 2), lonlat (n, 2), way index (n,), direction (n, 2)) every STEP_M metres along the ground-level streets, inside bbox."""
    w, s, e, n = bbox
    xy, ll, way, run = [], [], [], []
    for i, el in enumerate(data["elements"]):
        if el.get("type") != "way" or not at_ground(el.get("tags", {})):
            continue
        g = el.get("geometry") or []
        lon = np.array([p["lon"] for p in g])
        lat = np.array([p["lat"] for p in g])
        if len(lon) < 2:
            continue
        p = to_enu(lon, lat, origin)[:, :2]
        seg = np.hypot(*np.diff(p, axis=0).T)
        cum = np.r_[0, np.cumsum(seg)]
        for d in np.arange(STEP_M / 2, cum[-1], STEP_M):
            j = min(np.searchsorted(cum, d, side="right") - 1, len(seg) - 1)
            t = (d - cum[j]) / seg[j] if seg[j] > 0 else 0.0
            q = p[j] + t * (p[j + 1] - p[j])
            lo, la = lon[j] + t * (lon[j + 1] - lon[j]), lat[j] + t * (lat[j + 1] - lat[j])
            if w <= lo <= e and s <= la <= n:
                xy.append(q)
                ll.append((lo, la))
                way.append(i)
                run.append(p[j + 1] - p[j])
    return np.array(xy), np.array(ll), np.array(way), np.array(run)


def run(name, site, out: Path):
    out.mkdir(parents=True, exist_ok=True)
    origin = (site["lon"], site["lat"])
    inner = bbox_around(*origin, site["half_m"])
    t0 = time.time()
    margin = site.get("margin_m", MARGIN_M)
    box = plateau_pp.cached(bbox_around(*origin, site["half_m"] + margin))
    tris = manifest_triangles(box, *origin).astype(float)
    extra = layer_triangles(site, bbox_around(*origin, site["half_m"] + margin), origin, out)
    print(f"{name}: box {box}, {len(tris)} triangles, {time.time() - t0:.0f} s", flush=True)
    data = streets(inner, out / "streets.json")
    xy, ll, way, run = eyes_along(data, inner, origin)
    # The ground is GSI's DEM (DEM5A, else DEM10B), orthometric, put on PLATEAU's ellipsoidal heights with GEOID_M.
    # The low end of the buildings around (sky_view.ground_heights) is taken only where the DEM has nothing: in
    # Nishi-Shinjuku, whose streets lie on several levels, it was 7 m below to 3 m above the DEM, off by more than
    # the eye height at 1050 of 1897 eyes, and every road deck above such an eye read as a roof.
    dem = dem_grid_sampler(bbox_around(*origin, site["half_m"] + 50), gsi_dir())(ll[:, 0], ll[:, 1]) + GEOID_M
    ground = np.where(np.isfinite(dem), dem, sv.ground_heights(tris, xy))
    ok = np.isfinite(ground)
    xy, ll, way, run, ground = xy[ok], ll[ok], way[ok], run[ok], ground[ok]
    edges = sv.model_edges(tris)
    # The OSM line is moved to halfway between the walls on its two sides: an eye against a wall reads the wall.
    moved, width = sv.recentre(edges, xy, run, ground)
    shift = np.hypot(*(moved - xy).T)
    ll = ll + np.c_[(moved - xy)[:, 0] / KX(origin[1]), (moved - xy)[:, 1] / KY]
    xy = moved
    ground0 = ground.copy()
    eyes = np.c_[xy, ground + EYE_M]
    cover_b, cover_l = sv.cover_heights(tris, eyes), sv.cover_heights(extra, eyes)
    # Nobody walks under a face lower than HEADROOM_M: such a face is the surface the street lies on, above the DEM
    # (a road on an embankment or a ramp, Akihabara, 2-3 m). The eye is put on it and its cover read again.
    low = np.fmin(cover_l, cover_b) - ground < HEADROOM_M
    for _ in range(3):
        if not low.any():
            break
        ground[low] = np.fmin(cover_l, cover_b)[low]
        eyes[low, 2] = ground[low] + EYE_M
        cover_b[low], cover_l[low] = sv.cover_heights(tris, eyes[low]), sv.cover_heights(extra, eyes[low])
        raised = low.copy()
        low = (np.fmin(cover_l, cover_b) - ground < HEADROOM_M) & raised
    lifted = int((ground - ground0 > 0.01).sum())
    roof_b, roof_l = np.isfinite(cover_b), np.isfinite(cover_l)
    clear = np.fmin(cover_b, cover_l) - ground          # from the ground up to the underside of the cover
    roof = roof_b | roof_l
    every = np.concatenate([tris, extra]) if len(extra) else tris
    print(f"{name}: {len(eyes)} eyes, {int(roof.sum())} covered", flush=True)
    t1 = time.time()
    all_edges = sv.model_edges(every) if len(extra) else edges
    svf, sky = sv.sky_view_factors(every, eyes, bins=BINS, radius=margin, edges=all_edges)
    print(f"{name}: SVF of {len(eyes)} eyes in {time.time() - t1:.0f} s", flush=True)
    rows = []
    for k in range(len(eyes)):
        tags = data["elements"][way[k]].get("tags", {})
        rows.append(dict(lon=round(ll[k, 0], 7), lat=round(ll[k, 1], 7), east=round(xy[k, 0], 2),
                         north=round(xy[k, 1], 2), ground=round(ground[k], 2), svf=round(svf[k], 4),
                         width=None if np.isnan(width[k]) else round(width[k], 2), shift=round(shift[k], 2),
                         covered=int(roof[k]), under=("building" if roof_b[k] else "layer" if roof_l[k] else ""),
                         clearance=None if np.isnan(clear[k]) else round(clear[k], 2), highway=tags.get("highway", ""), name=tags.get("name", ""),
                         way=data["elements"][way[k]]["id"]))
    with open(out / "eyes.csv", "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0]))
        wr.writeheader()
        wr.writerows(rows)
    narrow = np.nan_to_num(width, nan=np.inf) < MIN_WIDTH_M
    open_ = ~roof & ~narrow
    # Sensitivity to the radius: what the buildings between 150 m and 300 m take, on a sample of the uncovered eyes.
    # The box holds nothing past 300 m from the inner square, so this bounds what a wider radius would change only if
    # the share keeps shrinking with distance.
    rng = np.random.default_rng(0)
    pick = rng.choice(np.nonzero(open_)[0], size=min(60, int(open_.sum())), replace=False)
    half = sv.sky_view_factors(every, eyes[pick], bins=BINS, radius=margin / 2, edges=all_edges)[0]
    order = np.argsort(np.where(open_, svf, np.inf))
    summary = dict(site=name, label=site["label"], box=str(box), eyes=int(len(eyes)), covered=int(roof.sum()),
                   under_building=int(roof_b.sum()), under_layer=int((roof_l & ~roof_b).sum()),
                   layers=site.get("layers", []), layer_triangles=int(len(extra)),
                   clearance_under_layer=None if not (roof_l & ~roof_b).any() else dict(zip(
                       ["p5", "median", "p95"], [round(float(v), 1) for v in
                                                np.percentile(clear[roof_l & ~roof_b], [5, 50, 95])])),
                   lifted_onto_surface=lifted,
                   under_layer_below_3m=int(((clear < 3) & roof_l & ~roof_b).sum()),
                   recentred=int(np.isfinite(width).sum()), too_narrow=int(narrow.sum()),
                   width=dict(zip(["p5", "median", "p95"], [round(float(v), 1) for v in
                                                           np.nanpercentile(width, [5, 50, 95])])),
                   svf_open=dict(zip(["p5", "p25", "median", "p75", "p95"],
                                     [round(float(v), 3) for v in np.percentile(svf[open_], [5, 25, 50, 75, 95])])),
                   lowest=[rows[i] for i in order[:10]],
                   radius_check=dict(eyes=int(len(pick)), radii=[margin / 2, margin],
                                     max_drop=round(float(np.max(half - svf[pick])), 4),
                                     mean_drop=round(float(np.mean(half - svf[pick])), 4)))
    (out / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1) + "\n")
    from plot_svf import fisheyes, svf_map
    svf_map(out / "map.png", every, eyes, svf, roof | narrow, site["label"], site["half_m"])
    fisheyes(out / "lowest.png", sky[order[:6]], svf[order[:6]], [rows[i] for i in order[:6]], site["label"])
    print(json.dumps({k: summary[k] for k in ("eyes", "covered", "svf_open", "radius_check")}), flush=True)


def main(argv):
    sites = json.loads((HERE / "sites.json").read_text())
    for name in argv or list(sites):
        run(name, sites[name], HERE / "out" / name)
    print("== done ==", flush=True)


if __name__ == "__main__":
    sys.path.insert(0, str(HERE))
    main(sys.argv[1:])
