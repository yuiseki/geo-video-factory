"""What an eye at the top of Fujimizaka sees toward Mt Fuji: terrain and buildings on one grid of azimuth and elevation.

    python analysis/sightline.py --eye=139.767368,35.729886 [--eye-height=1.5] [--k=0.13] [--out=work/sightline] [--manifests=work/all-manifests.txt]

Terrain: GSI dem_png along each azimuth out to 110 km, lowered by the earth's curvature d^2/2R and raised by
refraction k d^2/2R. Buildings: every PLATEAU++ building (PLATEAU and filled-in) from the project's
assets/plateau-pp manifest, vertex by vertex in the eye's local east-north-up frame (ECEF, so the curvature is in
the geometry), its outline on the grid as the convex hull of its vertices. Each cell keeps the nearest building.

A first pass to find the answer's shape, not the tested tool the brief asks for in GeoAI-master-skills.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
REPO = PROJECT.parents[4]
sys.path.insert(0, str(REPO / 'packages' / 'pipeline'))

import numpy as np  # noqa: E402
from pyproj import Geod  # noqa: E402
from shapely import contains_xy  # noqa: E402
from shapely.geometry import MultiPoint  # noqa: E402

from plateau_pp.glb_spatial import _ecef, _feature_ecef_points  # noqa: E402
from plateau_pp.gsi_footprints import dem_sampler  # noqa: E402
from shared_cache import cache_root  # noqa: E402

R = 6371000.0
FUJI = (138.7274, 35.3606)


def opts() -> dict[str, str]:
    return dict((a[2:].split('=', 1) + [''])[:2] for a in sys.argv[1:] if a.startswith('--'))


def bearing_distance(lon1: float, lat1: float, lon2: float, lat2: float) -> tuple[float, float]:
    az, _, d = GEOD.inv(lon1, lat1, lon2, lat2)
    return az % 360, d


GEOD = Geod(ellps='WGS84')


def destination(lon: float, lat: float, az: float, d: float) -> tuple[float, float]:
    """Geodesic on WGS84: buildings come in ECEF, so the terrain must use the same ellipsoid (a sphere with
    geodetic latitudes turns the azimuth by 0.095 deg toward Fuji)."""
    lo, la, _ = GEOD.fwd(lon, lat, az, d)
    return float(lo), float(la)


def enu_matrix(lon: float, lat: float) -> np.ndarray:
    lam, phi = math.radians(lon), math.radians(lat)
    return np.array([
        [-math.sin(lam), math.cos(lam), 0],
        [-math.sin(phi) * math.cos(lam), -math.sin(phi) * math.sin(lam), math.cos(phi)],
        [math.cos(phi) * math.cos(lam), math.cos(phi) * math.sin(lam), math.sin(phi)],
    ])


def main() -> None:
    o = opts()
    lon0, lat0 = (float(v) for v in o.get('eye', '139.767368,35.729886').split(','))
    eye_h = float(o.get('eye-height', '1.5'))   # a person about 160 cm tall
    k = float(o.get('k', '0.13'))
    out = (PROJECT / o.get('out', 'work/sightline')).resolve()
    out.mkdir(parents=True, exist_ok=True)
    gsi = cache_root() / 'gsi'

    fuji_az, fuji_d = bearing_distance(lon0, lat0, *FUJI)
    az0, az1, el0, el1, step = fuji_az - 6, fuji_az + 6, -2.0, 4.0, float(o.get('step', '0.01'))
    azs = np.arange(az0, az1, step) + step / 2
    els = np.arange(el0, el1, step) + step / 2

    near = dem_sampler([lon0 - 0.08, lat0 - 0.05, lon0 + 0.02, lat0 + 0.03], gsi, zoom=14)
    far = dem_sampler([138.55, 35.2, 139.8, 35.8], gsi, zoom=11)
    ground = near(lon0, lat0)
    eye = ground + eye_h

    # --- terrain: running maximum of the apparent elevation angle along each azimuth -------------------------
    ds = [30.0]
    while ds[-1] < 110000:
        ds.append(ds[-1] + max(5.0, ds[-1] * 0.002))
    ds = np.array(ds)
    H = np.empty((len(azs), len(ds)))              # terrain height along each azimuth, read once
    for i, az in enumerate(azs):
        for j, d in enumerate(ds):
            lo, la = destination(lon0, lat0, az, d)
            H[i, j] = (near if d < 7000 else far)(lo, la)
    sky = {}                                       # per model: terrain skyline per azimuth, and the Fuji part
    for name, kk, curved in (('flat', 0.0, False), ('k0', 0.0, True), (f'k{k:g}', k, True)):
        drop = ds * ds / (2 * R) * (1 - kk) if curved else 0.0 * ds
        E = np.degrees(np.arctan2(H - drop[None, :] - eye, ds[None, :]))
        fuji_top = E[:, ds > 80000].max(axis=1)
        near_max = E[:, ds <= 80000].max(axis=1)
        sky[name] = {'skyline': E.max(axis=1), 'near': near_max, 'fuji': fuji_top}
        c = int(np.argmax(fuji_top))
        print(f'{name}: Fuji top {fuji_top[c]:.3f} deg at az {azs[c]:.2f}; terrain before 80 km there {near_max[c]:.3f} deg')

    # --- buildings -------------------------------------------------------------------------------------------
    # --manifests=<file listing PLATEAU++ box directories> (work/all-manifests.txt) reads every box, each tile once;
    # without it, the project's assets/plateau-pp box (the Nippori corridor).
    if o.get('manifests'):
        box_dirs = [Path(line) for line in (PROJECT / o['manifests']).read_text().split()]
    else:
        box_dirs = [PROJECT / 'assets/plateau-pp']
    tiles, seen = [], set()
    for box in box_dirs:
        for tile in json.loads((box / 'manifest.json').read_text())['tiles']:
            glb = (box / tile['glb']).resolve()
            if glb not in seen and tile.get('ids'):
                seen.add(glb)
                tiles.append((glb, tile))
    # geoid: PLATEAU is in ellipsoidal heights, the DEM orthometric. Read it off building bases near the eye.
    rot = enu_matrix(lon0, lat0)
    buildings = []                                  # (id, kind, distance, az array, el array)
    bases = []
    for glb, tile in tiles:
        ids = tile['ids']
        r = tile.get('region')                      # radians w, s, e, n: skip tiles far off the Fuji bearing
        if r and o.get('manifests'):
            clon, clat = math.degrees((r[0] + r[2]) / 2), math.degrees((r[1] + r[3]) / 2)
            taz, td = bearing_distance(lon0, lat0, clon, clat)
            if td > 1500 and abs((taz - fuji_az + 180) % 360 - 180) > 20:
                continue
        payload = glb.read_bytes()
        pts = _feature_ecef_points(payload, tile['rtc'], ids)
        for index, verts in pts.items():
            v = np.asarray(verts[:: max(1, len(verts) // 400)], dtype=np.float64)
            buildings.append((ids[index], tile.get('kind', 'plateau'), v))
    print(f'{len(buildings)} buildings read')
    origin0 = np.asarray(_ecef(lon0, lat0, 0.0))
    for bid, kind, v in buildings:
        if kind != 'plateau':
            continue
        enu = (v - origin0) @ rot.T
        if np.hypot(enu[:, 0], enu[:, 1]).min() < 300:
            foot = enu[np.argmin(enu[:, 2])]
            lo, la = destination(lon0, lat0, math.degrees(math.atan2(foot[0], foot[1])), float(np.hypot(foot[0], foot[1])))
            # the foot's ellipsoidal height (the tangent plane is within 1 cm of the ellipsoid inside 300 m) minus
            # the DEM there
            bases.append(float(foot[2]) - near(lo, la))
    geoid = float(np.median(bases)) if bases else 36.7
    print(f'ground {ground:.2f} m (DEM), geoid estimate {geoid:.2f} m (median of {len(bases)} PLATEAU building feet '
          f'within 300 m, IQR {np.percentile(bases, 25):.2f}..{np.percentile(bases, 75):.2f})')
    origin = np.asarray(_ecef(lon0, lat0, ground + geoid + eye_h))

    sk = sky[f'k{k:g}']
    fuji_mask = (np.meshgrid(azs, els)[1] <= sk['fuji'][None, :]) & (np.meshgrid(azs, els)[1] > sk['near'][None, :])
    cover: dict[int, np.ndarray] = {}               # building -> flat indices of the Fuji cells it covers
    ids = np.full((len(els), len(azs)), -1, dtype=np.int32)
    depth = np.full((len(els), len(azs)), np.inf)
    AZ, EL = np.meshgrid(azs, els)
    stats = []
    removed = set(filter(None, o.get('remove', '').split(',')))
    for n, (bid, kind, v) in enumerate(buildings):
        if bid in removed:
            continue
        enu = (v - origin) @ rot.T
        hd = np.hypot(enu[:, 0], enu[:, 1])
        az = (np.degrees(np.arctan2(enu[:, 0], enu[:, 1])) + 360) % 360
        if az.max() < az0 or az.min() > az1 or (az.max() - az.min()) > 180:
            continue
        el = np.degrees(np.arctan2(enu[:, 2] + k * hd * hd / (2 * R), hd))
        hull = MultiPoint(np.column_stack([az, el])).convex_hull
        if hull.is_empty or hull.area == 0:
            continue
        x0, y0, x1, y1 = hull.bounds
        cols = np.where((azs >= x0) & (azs <= x1))[0]
        rows = np.where((els >= y0) & (els <= y1))[0]
        if not len(cols) or not len(rows):
            continue
        sub = (slice(rows[0], rows[-1] + 1), slice(cols[0], cols[-1] + 1))
        inside = contains_xy(hull, AZ[sub], EL[sub])
        d = float(hd.min())
        rr, cc = np.nonzero(inside & fuji_mask[sub])
        if len(rr):
            cover[n] = (rr + rows[0]) * len(azs) + (cc + cols[0])
        closer = inside & (d < depth[sub])
        depth[sub][closer] = d
        ids[sub][closer] = n
        c = enu.mean(axis=0)
        clon, clat = destination(lon0, lat0, math.degrees(math.atan2(c[0], c[1])), float(math.hypot(c[0], c[1])))
        stats.append({'n': n, 'id': bid, 'kind': kind, 'distance_m': round(d, 1), 'lonlat': [round(clon, 6), round(clat, 6)],
                      'az_deg': [round(float(az.min()), 3), round(float(az.max()), 3)],
                      'top_el_deg': round(float(el.max()), 3), 'height_m': round(float(enu[:, 2].max() - enu[:, 2].min()), 1)})
    np.save(out / 'ids.npy', ids)
    np.save(out / 'depth.npy', depth)

    # --- which buildings cover the part of Fuji that terrain alone leaves visible ------------------------------
    covered = fuji_mask & (ids >= 0)
    by = {}
    for n in ids[covered]:
        by[int(n)] = by.get(int(n), 0) + 1
    stat_of = {st['n']: st for st in stats}
    occluders = sorted(({**stat_of[n], 'fuji_cells': c} for n, c in by.items()), key=lambda r: r['distance_m'])
    # --- greedy: remove the building that frees the most Fuji, counting a cell as freed in shares of its covers --
    count = np.zeros(len(els) * len(azs), dtype=np.int32)
    for cells in cover.values():
        count[cells] += 1
    fuji_flat = fuji_mask.ravel()
    order = []
    alive = dict(cover)
    total = int(fuji_flat.sum())
    while alive and len(order) < int(o.get('greedy', '30')):
        def gain(cells: np.ndarray) -> float:
            c = count[cells]
            return float((1.0 / c[c > 0]).sum() + 10 * (c == 1).sum())
        best = max(alive, key=lambda m: gain(alive[m]))
        count[alive.pop(best)] -= 1
        visible = int((fuji_flat & (count == 0)).sum())
        order.append({**stat_of[best], 'fuji_visible_after': visible, 'fuji_visible_share': round(visible / total, 4)})
        if visible == total:
            break
    summary = {
        'removed': sorted(removed), 'eye': [lon0, lat0], 'eye_height_m': eye_h, 'ground_m': round(ground, 2), 'geoid_m': round(geoid, 2), 'k': k,
        'fuji_azimuth_deg': round(fuji_az, 3), 'fuji_distance_km': round(fuji_d / 1000, 2),
        'grid': {'az': [az0, az1], 'el': [el0, el1], 'step_deg': step},
        'fuji_top_deg': {m: round(float(v['fuji'].max()), 3) for m, v in sky.items()},
        'fuji_cells_terrain_only': int(fuji_mask.sum()), 'fuji_cells_left_with_buildings': int((fuji_mask & (ids < 0)).sum()),
        'occluders_nearest_first': occluders,
        # the buildings that rise highest within 1 deg of the summit's bearing, to read the margin when none covers Fuji
        'highest_near_fuji_bearing': sorted((st for st in stats if st['az_deg'][0] <= fuji_az + 1 and st['az_deg'][1] >= fuji_az - 1),
                                            key=lambda r: -r['top_el_deg'])[:10],
        'all_buildings_covering_fuji': len(cover),
        'greedy_removal': order,
    }
    # every building's Fuji cells, for an exact minimum (analysis/min_cover.py)
    keys = sorted(cover)
    np.savez(out / 'cover.npz', fuji=np.flatnonzero(fuji_flat), ids=np.array([stat_of[n]['id'] for n in keys]),
             dist=np.array([stat_of[n]['distance_m'] for n in keys]),
             cells=np.concatenate([cover[n] for n in keys]) if keys else np.zeros(0, int),
             starts=np.cumsum([0] + [len(cover[n]) for n in keys]))
    (out / 'summary.json').write_text(json.dumps(summary, ensure_ascii=False, indent=1))
    np.savez(out / 'terrain.npz', azs=azs, els=els, **{f'{m}_{key}': arr for m, v in sky.items() for key, arr in v.items()})
    print(json.dumps({k2: v for k2, v in summary.items() if k2 not in ('occluders_nearest_first', 'greedy_removal')}, ensure_ascii=False))
    for i, r in enumerate(order, 1):
        print(i, r['id'][:13], r['kind'], f"{r['distance_m']:.0f} m", f"h {r['height_m']} m", '->', r['fuji_visible_share'])


if __name__ == '__main__':
    main()
