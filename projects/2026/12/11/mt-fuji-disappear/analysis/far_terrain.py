"""Far terrain outside MapLibre: an exact skyline to compare renders against, and a terrain mesh in ECEF that the
PLATEAU++ layer draws like a building tile.

    python analysis/far_terrain.py truth   --shot=shots/X.json [--k=0.13] [--out=work/far/X-truth.npz]
    python analysis/far_terrain.py glb     --shot=shots/X.json [--k=0.13] [--out=work/far/mesh] [--from=200]
    python analysis/far_terrain.py measure --shot=shots/X.json --frame=out/X/frames/00000.jpg [--truth=...]

truth: per pixel column of the shot's frame, the row where the terrain meets the sky, by casting each pixel's ray
over the GSI DEM along great circles with the curvature drop d^2/2R(1-k). The camera is MapLibre's: pitch 90 is
level, `fov` is vertical, no roll. Nothing of MapLibre is involved, so this is the reference.

glb: the same DEM as a polar mesh around the eye (azimuths of the frame plus a margin, distances from --from to
110 km), placed in ECEF with ellipsoidal heights (geoid added) and lifted by k d^2/2R for refraction. ECEF already
carries the earth's curvature and great-circle geometry; the layer turns it into the eye's local frame.

measure: the first non-sky row per column of a rendered frame (the sky must be one flat colour), and the pixel
error against the truth.
"""
from __future__ import annotations

import json
import math
import struct
import sys
from pathlib import Path

import numpy as np
from pyproj import Geod

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
REPO = PROJECT.parents[4]
sys.path.insert(0, str(REPO / 'packages/pipeline'))
from plateau_pp.gsi_footprints import DEM_URL, _cached, _decode_dem_png, _dem_tiles, _fractional_tile, default_fetch  # noqa: E402
from shared_cache import cache_root  # noqa: E402

R = 6371000.0
GEOID = 35.44
A_WGS, F_WGS = 6378137.0, 1 / 298.257223563


def opts() -> dict[str, str]:
    return dict((a[2:].split('=', 1) + [''])[:2] for a in sys.argv[2:] if a.startswith('--'))


class Dem:
    """Vectorised bilinear sampler over a GSI DEM mosaic (the pipeline's dem_sampler, for arrays)."""

    def __init__(self, bbox, zoom):
        cache = cache_root() / 'gsi'
        tiles = _dem_tiles(bbox, zoom)
        self.z, self.x0, self.y0 = zoom, min(x for x, _ in tiles), min(y for _, y in tiles)
        w = (max(x for x, _ in tiles) - self.x0 + 1) * 256
        h = (max(y for _, y in tiles) - self.y0 + 1) * 256
        self.grid = np.zeros((h, w), dtype=np.float32)
        for x, y in tiles:
            data = _cached(cache, f'dem/{zoom}/{x}/{y}.png', DEM_URL.format(z=zoom, x=x, y=y), default_fetch)
            self.grid[(y - self.y0) * 256:(y - self.y0 + 1) * 256, (x - self.x0) * 256:(x - self.x0 + 1) * 256] = _decode_dem_png(data)

    def __call__(self, lon, lat):
        n = 2 ** self.z
        fx = (np.asarray(lon) + 180) / 360 * n
        phi = np.radians(lat)
        fy = (1 - np.log(np.tan(phi) + 1 / np.cos(phi)) / math.pi) / 2 * n
        px, py = (fx - self.x0) * 256 - 0.5, (fy - self.y0) * 256 - 0.5
        h, w = self.grid.shape
        ix = np.clip(np.floor(px).astype(int), 0, w - 2)
        iy = np.clip(np.floor(py).astype(int), 0, h - 2)
        tx, ty = np.clip(px - ix, 0, 1), np.clip(py - iy, 0, 1)
        g = self.grid
        top = g[iy, ix] * (1 - tx) + g[iy, ix + 1] * tx
        bot = g[iy + 1, ix] * (1 - tx) + g[iy + 1, ix + 1] * tx
        return top * (1 - ty) + bot * ty


GEOD = Geod(ellps='WGS84')


def destination(lon, lat, az, d):
    """The point at geodesic distance d along azimuth az on the WGS84 ellipsoid. A sphere with geodetic latitudes
    gets the azimuth wrong by up to about 0.1 deg here (0.095 deg toward Fuji), whatever the distance."""
    az, d = np.broadcast_arrays(np.asarray(az, float), np.asarray(d, float))
    lo, la, _ = GEOD.fwd(np.full(az.shape, lon), np.full(az.shape, lat), az, d)
    return np.asarray(lo), np.asarray(la)


def camera(shot_path: Path):
    spec = json.loads(shot_path.read_text())
    eye = spec['shots'][0]['eye']
    W, H, fov = spec.get('width', 1280), spec.get('height', 720), spec.get('fov', 36.87)
    b, e0 = math.radians(eye['bearing']), math.radians(eye['pitch'] - 90)
    F = np.array([math.sin(b) * math.cos(e0), math.cos(b) * math.cos(e0), math.sin(e0)])
    Rt = np.array([math.cos(b), -math.sin(b), 0.0])
    U = np.cross(Rt, F)
    f = (H / 2) / math.tan(math.radians(fov / 2))
    return spec, eye, W, H, f, F, Rt, U


def pixel_dirs(W, H, f, F, Rt, U, u):
    """Directions (az deg, el deg) of every row of column u (pixel centres)."""
    v = np.arange(H) + 0.5
    d = F[None, :] + ((u + 0.5 - W / 2) / f) * Rt[None, :] + ((H / 2 - v) / f)[:, None] * U[None, :]
    az = (np.degrees(np.arctan2(d[:, 0], d[:, 1])) + 360) % 360
    el = np.degrees(np.arctan2(d[:, 2], np.hypot(d[:, 0], d[:, 1])))
    return az, el


def distances(start=30.0, stop=110000.0, rel=0.002, least=5.0):
    ds = [start]
    while ds[-1] < stop:
        ds.append(ds[-1] + max(least, ds[-1] * rel))
    return np.array(ds)


def samplers(lon0, lat0):
    near = Dem([lon0 - 0.08, lat0 - 0.06, lon0 + 0.08, lat0 + 0.06], 14)
    far = Dem([138.4, 35.0, 140.0, 36.2], 11)
    return near, far


def terrain_heights(lon0, lat0, azs, ds, near, far):
    A, Dd = np.meshgrid(azs, ds, indexing='ij')
    lo, la = destination(lon0, lat0, A, Dd)
    return np.where(Dd < 7000, near(lo, la), far(lo, la))


def truth(o):
    shot = PROJECT / o['shot']
    spec, eye, W, H, f, F, Rt, U = camera(shot)
    lon0, lat0 = eye['at']
    k = float(o.get('k', '0.13'))
    az_all = np.concatenate([pixel_dirs(W, H, f, F, Rt, U, u)[0] for u in (0, W - 1)])
    lo_az, hi_az = az_all.min() - 0.05, az_all.max() + 0.05
    step = math.degrees(math.atan(1 / f)) / 4                 # a quarter pixel
    azs = np.arange(lo_az, hi_az, step)
    ds = distances()
    near, far = samplers(lon0, lat0)
    Ht = terrain_heights(lon0, lat0, azs, ds, near, far)
    drop = ds * ds / (2 * R) * (1 - k)
    E = np.degrees(np.arctan2(Ht - drop[None, :] - eye['altitude'], ds[None, :]))
    skyline = E.max(axis=1)                                    # per azimuth
    rows = np.empty(W)
    for u in range(W):
        az, el = pixel_dirs(W, H, f, F, Rt, U, u)
        s = np.interp(az, azs, skyline)
        below = el <= s
        if not below.any():
            rows[u] = H
            continue
        v = int(np.argmax(below))                              # first row (from the top) under the skyline
        # sub-pixel: where el - s crosses zero between rows v-1 and v
        if v > 0:
            a, b = el[v - 1] - s[v - 1], el[v] - s[v]
            rows[u] = (v - 0.5) + a / (a - b) if a != b else v
        else:
            rows[u] = 0
    out = PROJECT / o.get('out', f'work/far/{shot.stem}-truth.npz')
    out.parent.mkdir(parents=True, exist_ok=True)
    np.savez(out, rows=rows, azs=azs, skyline=skyline, px_deg=math.degrees(math.atan(1 / f)))
    print(f'truth: {out} rows {rows.min():.1f}..{rows.max():.1f}, {math.degrees(math.atan(1 / f)):.4f} deg/px')


def ecef(lon, lat, h):
    lam, phi = np.radians(lon), np.radians(lat)
    e2 = F_WGS * (2 - F_WGS)
    N = A_WGS / np.sqrt(1 - e2 * np.sin(phi) ** 2)
    return np.stack([(N + h) * np.cos(phi) * np.cos(lam), (N + h) * np.cos(phi) * np.sin(lam), (N * (1 - e2) + h) * np.sin(phi)], axis=-1)


def write_glb(path: Path, pos: np.ndarray, col: np.ndarray, idx: np.ndarray):
    pos = pos.astype(np.float32)
    col = col.astype(np.float32)
    idx = idx.astype(np.uint32).ravel()
    blobs = [pos.tobytes(), col.tobytes(), idx.tobytes()]
    offs, o = [], 0
    for b in blobs:
        offs.append(o)
        o += (len(b) + 3) // 4 * 4
    gltf = {
        'asset': {'version': '2.0', 'extras': {'plateau_pp_bake': 'far-terrain'}},
        'extensionsUsed': ['KHR_materials_unlit'],
        'scene': 0, 'scenes': [{'nodes': [0]}], 'nodes': [{'mesh': 0}],
        'meshes': [{'primitives': [{'attributes': {'POSITION': 0, 'COLOR_0': 1}, 'indices': 2, 'material': 0}]}],
        'materials': [{'pbrMetallicRoughness': {'baseColorFactor': [1, 1, 1, 1]}, 'doubleSided': True,
                       'extensions': {'KHR_materials_unlit': {}}}],
        'buffers': [{'byteLength': o}],
        'bufferViews': [{'buffer': 0, 'byteOffset': offs[i], 'byteLength': len(blobs[i])} for i in range(3)],
        'accessors': [
            {'bufferView': 0, 'componentType': 5126, 'count': len(pos), 'type': 'VEC3',
             'min': pos.min(axis=0).tolist(), 'max': pos.max(axis=0).tolist()},
            {'bufferView': 1, 'componentType': 5126, 'count': len(col), 'type': 'VEC3'},
            {'bufferView': 2, 'componentType': 5125, 'count': len(idx), 'type': 'SCALAR'},
        ],
    }
    js = json.dumps(gltf).encode()
    js += b' ' * ((4 - len(js) % 4) % 4)
    bin_ = b''.join(b + b'\0' * ((4 - len(b) % 4) % 4) for b in blobs)
    total = 12 + 8 + len(js) + 8 + len(bin_)
    path.write_bytes(struct.pack('<III', 0x46546C67, 2, total) + struct.pack('<II', len(js), 0x4E4F534A) + js
                     + struct.pack('<II', len(bin_), 0x004E4942) + bin_)


def glb(o):
    shot = PROJECT / o['shot']
    spec, eye, W, H, f, F, Rt, U = camera(shot)
    lon0, lat0 = eye['at']
    k = float(o.get('k', '0.13'))
    az_all = np.concatenate([pixel_dirs(W, H, f, F, Rt, U, u)[0] for u in (0, W - 1)])
    step = float(o.get('az-step', str(math.degrees(math.atan(1 / f)))))   # one pixel
    azs = np.arange(az_all.min() - 0.3, az_all.max() + 0.3, step)
    ds = distances(float(o.get('from', '200')), 110000.0, rel=float(o.get('rel', '0.004')), least=10.0)
    near, far = samplers(lon0, lat0)
    Ht = terrain_heights(lon0, lat0, azs, ds, near, far)
    A, Dd = np.meshgrid(azs, ds, indexing='ij')
    lo, la = destination(lon0, lat0, A, Dd)
    lift = k * Dd * Dd / (2 * R)                                # refraction: the ray bends, the ground looks higher
    P = ecef(lo, la, Ht + GEOID + lift)
    rtc = ecef(np.array(lon0), np.array(lat0), np.array(0.0))
    d = (P - rtc).reshape(-1, 3)
    pos = np.stack([d[:, 0], d[:, 2], -d[:, 1]], axis=1)        # glTF is y-up; the layer turns it back to z-up
    h = Ht.ravel()
    shade = np.clip(0.35 + 0.65 * (h / 3776.0), 0, 1)
    col = np.stack([0.25 + 0.6 * shade, 0.35 + 0.55 * shade, 0.25 + 0.7 * shade], axis=1)
    col[h > 2600] = [0.92, 0.93, 0.96]
    na, nd = Ht.shape
    i = np.arange(na - 1)[:, None] * nd + np.arange(nd - 1)[None, :]
    i = i.ravel()
    idx = np.stack([np.stack([i, i + nd, i + 1], 1), np.stack([i + 1, i + nd, i + nd + 1], 1)], 1).reshape(-1, 3)
    out = PROJECT / o.get('out', 'work/far/mesh')
    out.mkdir(parents=True, exist_ok=True)
    write_glb(out / 'far-terrain.glb', pos, col, idx)
    (out / 'manifest.json').write_text(json.dumps({
        'format': 'geo-video-factory.plateau-3d/1', 'center': [lon0, lat0],
        'tiles': [{'glb': 'far-terrain.glb', 'kind': 'plateau', 'rtc': rtc.tolist()}]}))
    print(f'glb: {out}, {len(pos)} vertices, {len(idx)} triangles, az {azs[0]:.2f}..{azs[-1]:.2f} step {step:.4f}')


def measure(o):
    shot = PROJECT / o['shot']
    spec = json.loads(shot.read_text())
    from PIL import Image
    a = np.asarray(Image.open(PROJECT / o['frame']).convert('RGB')).astype(int)
    H, W = a.shape[:2]
    skyc = spec['sky']['sky-color']
    sky = np.array([int(skyc[i:i + 2], 16) for i in (1, 3, 5)])
    ground = np.abs(a - sky).sum(axis=2) > 40
    ground[H - 110:] = True                                     # the credit lines
    rows = np.argmax(ground, axis=0).astype(float)
    t = np.load(PROJECT / o.get('truth', f'work/far/{shot.stem}-truth.npz'))
    err = rows - t['rows']                                      # + : drawn lower than the truth
    ok = t['rows'] < H - 120
    e = err[ok]
    px = float(t['px_deg'])
    print(f"{o['frame']}: columns {ok.sum()}, row error median {np.median(e):+.2f} px, mean {e.mean():+.2f}, "
          f"|err| p90 {np.percentile(np.abs(e), 90):.2f} px, max {np.abs(e).max():.1f} px ({px:.4f} deg/px)")
    # horizontal shift: the lag that best lines the two skylines up
    best = min(range(-60, 61), key=lambda s: np.nanmean(np.abs(np.roll(rows, s)[ok] - t['rows'][ok])))
    print(f'  best horizontal shift {best:+d} px ({best * px:+.3f} deg): residual mean |err| '
          f'{np.nanmean(np.abs(np.roll(rows, best)[ok] - t["rows"][ok])):.2f} px')
    np.save(PROJECT / (o['frame'] + '.rows.npy'), rows)


if __name__ == '__main__':
    {'truth': truth, 'glb': glb, 'measure': measure}[sys.argv[1]](opts())
