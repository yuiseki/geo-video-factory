"""Where on the ground in north-east Tokyo the summit of Mt Fuji is in sight, for the map-type thumbnail (a trial).

    python analysis/viewshed_map.py [--res=4] [--out=work/viewshed] [--no-buildings] [--manifests=<list>] [--dsm=w,s,e,n]
        [--map=w,s,e,n] [--extra=<geojson>]

--extra: a GeoJSON (lon/lat, path from the project dir) of extra obstacles, each polygon a prism with the property
'height' (metres above the highest ground under it), e.g. a building that is in no data set (work/kunitachi-condo-31.geojson from analysis/kunitachi-box.py).

--map: the area whose centre sets the one direction toward Fuji (default MAP below). Give the slope's own area when
the grid is far from north-east Tokyo, or the direction is off by up to about 10 deg.

--manifests: a file listing PLATEAU++ box directories (work/thumbmap-manifests.txt, from work/build_thumbmap.sh):
read every building of those boxes, PLATEAU and filled-in, and take the boxes' union as the covered area. Without
it, only the PLATEAU tiles that happen to be in the shared cache are read (the first trial).

--no-buildings: the same with the terrain alone (every cell an observer, no building an obstacle), for the
comparison with a city without buildings. The 'unknown' mask stays the one of the run with buildings.

A quick picture, not the tested tool. What it assumes:
- Observers stand on the ground (GSI DEM z14) with their eyes 1.5 m up, on a grid of --res metres. Cells inside a
  building footprint are not observers.
- Obstacles: the terrain, and the PLATEAU buildings already in the shared PLATEAU++ cache (tmp/.cache/plateau-pp,
  whatever earlier projects fetched). Each building is the convex hull of its vertices at its top height (this
  over-states L-shaped and stepped buildings). Filled-in (non-PLATEAU) buildings, trees, poles and walls are absent.
- The target is the summit point. The far terrain (Tanzawa) is taken not to hide it: checked only from Nippori,
  where the summit clears the Tanzawa ridge by about 0.65 deg.
- One direction for the whole map (the geodesic azimuth from the map centre to the summit); across the map the
  true azimuth differs by up to about 3 deg. The summit's elevation angle is taken per cell (distance, curvature
  and refraction k=0.13).
- A cell whose line toward Fuji leaves the cached buildings within --upstream metres (default 3000) is 'unknown'.
  'Cached' is the union of the cached tiles' regions, with gaps up to about 2 x --close metres (default 300) closed:
  tiles exist only where there are buildings, so streets, parks and rivers would otherwise count as not covered.
  Tall buildings farther than that can still hide the summit (Nippori's occluders were all within 2.6 km).
Outputs: <out>/viewshed.npz (visible, unknown, building, grid geometry) and <out>/viewshed.png (a quick look).
"""
from __future__ import annotations

import glob
import json
import math
import sys
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
REPO = PROJECT.parents[4]
sys.path.insert(0, str(REPO / 'packages' / 'pipeline'))

import numpy as np  # noqa: E402
from pyproj import Geod, Transformer  # noqa: E402

from plateau_pp.glb_spatial import _feature_ecef_points  # noqa: E402
from plateau_pp.gsi_footprints import dem_sampler  # noqa: E402
from shared_cache import cache_root  # noqa: E402

G = Geod(ellps='WGS84')
R = 6371000.0
K = 0.13
FUJI = (138.727363, 35.360626, 3776.0)
GEOID = 36.7            # m, ellipsoid minus orthometric near Nippori (sightline.py, from PLATEAU building feet)
EYE = 1.5
MAP = (139.70, 35.685, 139.85, 35.78)          # the map shown
DSM = (139.66, 35.66, 139.86, 35.79)           # obstacles read (wider toward Fuji, south-west)
TO_PLANE = Transformer.from_crs('EPSG:4326', 'EPSG:6677', always_xy=True)   # JGD2011 plane IX (metres)
TO_LL = Transformer.from_crs('EPSG:6677', 'EPSG:4326', always_xy=True)


def opts() -> dict[str, str]:
    return dict((a[2:].split('=', 1) + [''])[:2] for a in sys.argv[1:] if a.startswith('--'))


def tiles_in(bbox: tuple[float, float, float, float]) -> list[str]:
    root = cache_root() / 'plateau-pp' / 'v0.3.0' / 'plateau'
    w, s, e, n = bbox
    out = []
    for f in glob.glob(str(root / '*' / '*.json')):
        meta = json.loads(Path(f).read_text())
        r = [math.degrees(v) for v in meta['region'][:4]]
        if r[2] >= w and r[0] <= e and r[3] >= s and r[1] <= n and meta.get('ids'):
            out.append(f)
    return out


def manifest_tiles(listing: Path) -> tuple[list[tuple[str, list, list]], list[list[float]]]:
    """(glb path, rtc, ids) of every tile, PLATEAU and filled-in, of the boxes listed (one box directory per line),
    each tile once; and the boxes' bboxes."""
    seen, tiles, boxes = set(), [], []
    for line in listing.read_text().split():
        box = Path(line)
        m = json.loads((box / 'manifest.json').read_text())
        boxes.append(m['bbox_degrees'])
        for t in m['tiles']:
            glb = str((box / t['glb']).resolve())
            if glb in seen or not t.get('ids'):
                continue
            seen.add(glb)
            tiles.append((glb, t['rtc'], t['ids']))
    return tiles, boxes


def hulls(item) -> list[tuple[np.ndarray, float]]:
    """(hull in plane metres, top orthometric height) per building of one tile: a cached tile's meta path, or a
    (glb path, rtc, ids) tuple from manifest_tiles."""
    from shapely.geometry import MultiPoint
    if isinstance(item, str):
        meta = json.loads(Path(item).read_text())
        glb, rtc, ids = Path(item).parent.parent.parent / meta['glb'], meta['rtc'], meta['ids']
    else:
        glb, rtc, ids = item
    pts = _feature_ecef_points(Path(glb).read_bytes(), rtc, ids)
    ecef2ll = Transformer.from_crs('EPSG:4978', 'EPSG:4979', always_xy=True)
    out = []
    for verts in pts.values():
        v = np.asarray(verts, dtype=np.float64)
        if len(v) < 3:
            continue
        lon, lat, h = ecef2ll.transform(v[:, 0], v[:, 1], v[:, 2])
        x, y = TO_PLANE.transform(lon, lat)
        hull = MultiPoint(np.column_stack([x, y])).convex_hull
        if hull.geom_type != 'Polygon' or hull.area < 4:
            continue
        out.append((np.asarray(hull.exterior.coords), float(h.max()) - GEOID))
    return out


def add_extra(path: Path, dsm: np.ndarray, building: np.ndarray, ground: np.ndarray, to_px) -> tuple:
    """Burn the polygons of a GeoJSON (lon/lat) into the DSM as extra obstacles: each one a flat-topped prism
    'height' metres (feature property) above the highest ground under it. Its cells become building cells (not
    observers). Kept with --no-buildings too, for terrain plus these obstacles alone."""
    from PIL import Image, ImageDraw
    feats = json.loads(path.read_text())['features']
    dsm, building = dsm.copy(), building.copy()
    for f in feats:
        g = f['geometry']
        rings = [g['coordinates'][0]] if g['type'] == 'Polygon' else [p[0] for p in g['coordinates']]
        for ring in rings:
            xs, ys = TO_PLANE.transform([c[0] for c in ring], [c[1] for c in ring])
            m = Image.new('L', (dsm.shape[1], dsm.shape[0]), 0)
            ImageDraw.Draw(m).polygon(to_px(list(zip(xs, ys))), fill=1)
            mask = np.asarray(m).astype(bool)
            if not mask.any():
                continue
            top = float(ground[mask].max()) + float(f['properties']['height'])
            dsm[mask] = np.maximum(dsm[mask], top)
            building |= mask
            print(f"extra obstacle {f['properties'].get('name', '')}: {mask.sum()} cells, top {top:.1f} m")
    return dsm, building


def main() -> None:
    o = opts()
    res = float(o.get('res', '4'))
    upstream = float(o.get('upstream', '3000'))
    out = (PROJECT / o.get('out', 'work/viewshed')).resolve()
    out.mkdir(parents=True, exist_ok=True)

    # grid on the plane, covering DSM
    global DSM
    if o.get('dsm'):
        DSM = tuple(float(v) for v in o['dsm'].split(','))
    global MAP
    if o.get('map'):
        MAP = tuple(float(v) for v in o['map'].split(','))
    x0, y0 = TO_PLANE.transform(DSM[0], DSM[1])
    x1, y1 = TO_PLANE.transform(DSM[2], DSM[3])
    nx, ny = int((x1 - x0) / res), int((y1 - y0) / res)
    print(f'grid {nx} x {ny} at {res} m')

    # ground: DEM sampled every 5 res, then bilinear
    dem = dem_sampler(list(DSM), cache_root() / 'gsi', zoom=14)
    step = 5
    gx = np.arange(0, nx + step, step)
    gy = np.arange(0, ny + step, step)
    coarse = np.empty((len(gy), len(gx)), dtype=np.float32)
    for j, py in enumerate(gy):
        lons, lats = TO_LL.transform(x0 + (gx + 0.5) * res, np.full(len(gx), y1 - (py + 0.5) * res))
        coarse[j] = [dem(lo, la) for lo, la in zip(lons, lats)]
    from scipy.ndimage import map_coordinates, rotate
    yy, xx = np.mgrid[0:ny, 0:nx].astype(np.float32)
    ground = map_coordinates(coarse, [yy / step, xx / step], order=1).astype(np.float32)
    ground[ground < -50] = 0.0                      # DEM no-data (sea) as sea level
    del yy, xx

    # buildings
    from PIL import Image, ImageDraw

    def to_px(c):
        return [((x - x0) / res, (y1 - y) / res) for x, y in c]
    if o.get('manifests'):
        files, boxes = manifest_tiles(PROJECT / o['manifests'])
        # only the tiles whose centre is near the grid (tiles are a few hundred metres across)
        to_ll = Transformer.from_crs('EPSG:4978', 'EPSG:4979', always_xy=True)
        pad = 0.01
        near = []
        for f in files:
            lo, la, _ = to_ll.transform(*f[1])
            if DSM[0] - pad <= lo <= DSM[2] + pad and DSM[1] - pad <= la <= DSM[3] + pad:
                near.append(f)
        files = near
        boxes = [b for b in boxes if b[2] >= DSM[0] and b[0] <= DSM[2] and b[3] >= DSM[1] and b[1] <= DSM[3]]
        print(f'{len(files)} PLATEAU++ tiles (PLATEAU and filled-in) from {len(boxes)} boxes')
    else:
        files, boxes = tiles_in(DSM), None
        print(f'{len(files)} cached PLATEAU tiles')
    with Pool(4) as pool:
        parts = pool.map(hulls, files, chunksize=4)
    blds = [b for p in parts for b in p]
    blds.sort(key=lambda b: b[1])                   # later shapes overwrite: the tallest wins
    print(f'{len(blds)} buildings')
    canvas = Image.new('F', (nx, ny), -9999.0)
    draw = ImageDraw.Draw(canvas)
    for c, h in blds:
        draw.polygon(to_px(c), fill=float(h))
    top = np.asarray(canvas, dtype=np.float32)
    building = top > -9999
    # covered = inside the footprint of some cached tile (its region)
    cov = Image.new('L', (nx, ny), 0)
    cdraw = ImageDraw.Draw(cov)
    for f in (boxes if boxes else files):
        r = f if boxes else [math.degrees(v) for v in json.loads(Path(f).read_text())['region'][:4]]
        xa, ya = TO_PLANE.transform(r[0], r[1])
        xb, yb = TO_PLANE.transform(r[2], r[3])
        cdraw.polygon(to_px([(xa, ya), (xb, ya), (xb, yb), (xa, yb)]), fill=1)
    covered = np.asarray(cov).astype(bool)
    # tiles exist only where there are buildings: close the gaps of streets, parks and rivers (up to about
    # 2 x --close metres across) on a 10-cell grid, so that only large empty areas count as not covered
    from scipy.ndimage import binary_closing, binary_fill_holes, zoom
    close_m = float(o.get('close', '300'))
    small = covered[::10, ::10]
    r = max(1, int(close_m / (res * 10)))
    yy_, xx_ = np.mgrid[-r:r + 1, -r:r + 1]
    small = binary_fill_holes(binary_closing(small, structure=(xx_ ** 2 + yy_ ** 2) <= r * r, border_value=0))
    covered = np.repeat(np.repeat(small, 10, axis=0), 10, axis=1)[:ny, :nx] | covered
    if covered.shape != (ny, nx):
        covered = np.pad(covered, ((0, ny - covered.shape[0]), (0, nx - covered.shape[1])))
    if 'no-buildings' in o:
        building = np.zeros_like(building)
    dsm = np.where(building, np.maximum(top, ground), ground).astype(np.float32)
    if o.get('extra'):
        dsm, building = add_extra(PROJECT / o['extra'], dsm, building, ground, to_px)

    # direction and summit angle
    cx, cy = (MAP[0] + MAP[2]) / 2, (MAP[1] + MAP[3]) / 2
    az, _, _ = G.inv(cx, cy, FUJI[0], FUJI[1])
    # rotate so that the direction toward Fuji points along +column
    # plane azimuth: grid north differs from true north by the meridian convergence (small near the origin of IX)
    xa, ya = TO_PLANE.transform(cx, cy)
    xb, yb = TO_PLANE.transform(*G.fwd(cx, cy, az, 1000)[:2])
    plane_az = math.degrees(math.atan2(xb - xa, yb - ya))
    angle = plane_az - 90.0                          # degrees to rotate the image counter-clockwise
    print(f'azimuth to Fuji {az % 360:.3f} deg (plane {plane_az % 360:.3f})')

    def rot(a, order=0, cval=0.0):
        return rotate(a, angle, reshape=True, order=order, mode='constant', cval=cval)

    def unrot(a, shape):
        b = rotate(a, -angle, reshape=True, order=0, mode='constant', cval=0)
        oy, ox = (b.shape[0] - shape[0]) // 2, (b.shape[1] - shape[1]) // 2
        return b[oy:oy + shape[0], ox:ox + shape[1]]

    # distance to the summit per cell (approximated from the map centre along the direction)
    D0 = G.inv(cx, cy, FUJI[0], FUJI[1])[2]
    yy, xx = np.mgrid[0:ny, 0:nx].astype(np.float32)
    px, py = x0 + (xx + 0.5) * res, y1 - (yy + 0.5) * res
    ux, uy = math.sin(math.radians(plane_az)), math.cos(math.radians(plane_az))
    along = (px - xa) * ux + (py - ya) * uy          # metres toward Fuji from the centre
    dist = (D0 - along).astype(np.float32)
    del yy, xx, px, py, along
    eye = ground + EYE
    drop_f = dist * dist / (2 * R) * (1 - K)
    tan_s = (FUJI[2] - drop_f - eye) / dist          # tan of the summit's elevation angle

    rd, re, rt, rc = rot(dsm, cval=-9999), rot(eye, cval=0), rot(tan_s, order=1, cval=0), rot(covered.astype(np.uint8))
    H, W = rd.shape
    col = np.arange(W, dtype=np.float32) * res      # along-row distance; toward Fuji = increasing column
    visible = np.zeros((H, W), dtype=bool)
    levels = np.quantile(rt[rt > 0], np.linspace(0, 1, 9))
    for lo, hi in zip(levels[:-1], levels[1:]):
        t = float((lo + hi) / 2)
        # obstacle j hides cell i (j beyond i toward Fuji) if dsm_j - x_j t - curvature > eye_i - x_i t
        g = rd - col[None, :] * t
        # curvature within a few km is under 1 m; ignored here
        m = np.maximum.accumulate(g[:, ::-1], axis=1)[:, ::-1]
        nxt = np.full_like(m, -np.inf)
        nxt[:, :-1] = m[:, 1:]                        # max over strictly farther cells
        vis = (re - col[None, :] * t) > nxt
        sel = (rt >= lo) & (rt <= hi)
        visible |= vis & sel
    # unknown: an uncovered cell within `upstream` metres toward Fuji
    n_up = int(upstream / res)
    idx = np.where(rc == 0, np.arange(W)[None, :], W * 10)
    first = np.minimum.accumulate(idx[:, ::-1], axis=1)[:, ::-1]
    unknown = (first - np.arange(W)[None, :]) < n_up
    visible = unrot(visible.astype(np.uint8), (ny, nx)).astype(bool)
    unknown = unrot(unknown.astype(np.uint8), (ny, nx)).astype(bool)
    visible &= ~building & ~unknown & covered

    np.savez_compressed(out / 'viewshed.npz', visible=visible, unknown=unknown | ~covered, building=building,
                        origin=np.array([x0, y1]), res=res, crs='EPSG:6677', bbox=np.array(DSM), map=np.array(MAP))
    ground_cells = (~building & ~unknown & covered).sum()
    print(f'visible {visible.sum() / max(ground_cells, 1) * 100:.2f} % of known ground cells')
    img = np.full((ny, nx, 3), 245, np.uint8)
    img[building] = (170, 170, 170)
    img[unknown | ~covered] = (215, 225, 235)
    img[visible] = (255, 0, 140)
    Image.fromarray(img).resize((nx // 4, ny // 4), Image.NEAREST).save(out / 'viewshed.png')
    print('== done ==')


if __name__ == '__main__':
    main()
