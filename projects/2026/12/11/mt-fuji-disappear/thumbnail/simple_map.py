"""A plain map for the map-type thumbnails, with the viewshed drawn on it (style only, the result is not altered).

    python thumbnail/simple_map.py --name=a-left --bbox=w,s,e,n --size=630x560 --mode=without --alpha=0.5 [--edge]
        [--vs-with=work/viewshed] [--vs-without=work/viewshed-terrain]

Layers, bottom to top: land (computed area white, the rest light grey), water fill (from GSI 淡色地図 tiles: the
pixels of its water colour), the viewshed fill at --alpha and, with --edge, its outline in dark magenta, the water
outline, railways (OpenStreetMap, work/thumbmap/osm.json from thumbnail/osm_rail.ql, surface lines only). Labels are
not drawn here: their pixel positions go to out/thumbnail/map-<name>.json for the HTML.

--vs-with, --vs-without: the viewshed_map.py output dirs (path from the project dir) of the runs with buildings and
with the terrain alone (defaults work/viewshed and work/viewshed-terrain). 'Known' is taken from the run with buildings.

--mode: with (the run with buildings), without (terrain only), diff (two colours: visible now, and visible only
without buildings, building footprints included). Each output pixel takes the majority of the 4 m cells under it (3 x 3 samples), so the painted
area is the computed area, neither grown nor shrunk.
"""
from __future__ import annotations

import json
import math
import sys
import urllib.request
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from pyproj import Transformer

P = Path(__file__).resolve().parent.parent
REPO = P.parents[4]
sys.path.insert(0, str(REPO / 'packages' / 'pipeline'))
from shared_cache import cache_root  # noqa: E402

PALE = 'https://cyberjapandata.gsi.go.jp/xyz/pale/{z}/{x}/{y}.png'
MAGENTA = np.array([230, 0, 126], np.float32)
AMBER = np.array([255, 170, 0], np.float32)
WATER = np.array([126, 196, 240], np.float32)
LAND = np.array([252, 251, 248], np.float32)
OUTSIDE = np.array([226, 226, 224], np.float32)
PLACES = {
    'stations': {'日暮里': (139.7705, 35.7283), '上野': (139.7767, 35.7134), '北千住': (139.8048, 35.7492),
                 '浅草': (139.7980, 35.7110), '秋葉原': (139.7731, 35.6984), '池袋': (139.7111, 35.7302),
                 '東京': (139.7671, 35.6812), '新宿': (139.7007, 35.6891), '王子': (139.7383, 35.7523),
                 '赤羽': (139.7208, 35.7781), '錦糸町': (139.8140, 35.6967),
                 '渋谷': (139.7016, 35.6580)},
    'landmarks': {'スカイツリー': (139.8107, 35.7100)},
    'eye': {'日暮里富士見坂': (139.767368, 35.729886)},
}


def opts() -> dict[str, str]:
    return dict((a[2:].split('=', 1) + [''])[:2] for a in sys.argv[1:] if a.startswith('--'))


def wpx(lon, lat, z):
    n = 256 * 2 ** z
    lat = np.radians(lat)
    return (np.asarray(lon) + 180) / 360 * n, (1 - np.log(np.tan(lat) + 1 / np.cos(lat)) / math.pi) / 2 * n


def pale(z: int, x: int, y: int) -> np.ndarray:
    path = cache_root() / 'gsi' / 'pale' / str(z) / str(x) / f'{y}.png'
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(PALE.format(z=z, x=x, y=y), headers={'User-Agent': 'geo-video-factory'})
        path.write_bytes(urllib.request.urlopen(req, timeout=30).read())
    return np.asarray(Image.open(path).convert('RGB'))


def main() -> None:
    o = opts()
    name = o['name']
    w, s, e, n = (float(v) for v in o['bbox'].split(','))
    W, H = (int(v) for v in o.get('size', '1280x720').split('x'))
    mode = o.get('mode', 'with')
    alpha = float(o.get('alpha', '0.5'))
    # fractional zoom so that the bbox fits, centred
    x0, y0 = wpx(w, n, 0)
    x1, y1 = wpx(e, s, 0)
    z = math.log2(min(W / (x1 - x0), H / (y1 - y0)))
    cx, cy = (x0 + x1) / 2 * 2 ** z, (y0 + y1) / 2 * 2 ** z
    left, top = cx - W / 2, cy - H / 2

    def to_screen(lon, lat):
        x, y = wpx(lon, lat, z)
        return x - left, y - top

    # per output pixel, 3 x 3 sub-samples in lon/lat
    sub = (np.arange(3) + 0.5) / 3
    jj, ii = np.mgrid[0:H, 0:W].astype(np.float64)
    N = 256 * 2 ** z
    sx = (left + ii[..., None, None] + sub[None, None, None, :]) / N
    sy = (top + jj[..., None, None] + sub[None, None, :, None]) / N
    lon = sx * 360 - 180
    lat = np.degrees(np.arctan(np.sinh(math.pi * (1 - 2 * sy))))
    lon, lat = np.broadcast_arrays(lon, lat)

    # water from the pale tiles at z14
    tz = 14
    px, py = wpx(lon, lat, tz)
    tx0, ty0 = int(px.min() // 256), int(py.min() // 256)
    tx1, ty1 = int(px.max() // 256), int(py.max() // 256)
    mosaic = np.zeros(((ty1 - ty0 + 1) * 256, (tx1 - tx0 + 1) * 256, 3), np.uint8)
    for tx in range(tx0, tx1 + 1):
        for ty in range(ty0, ty1 + 1):
            mosaic[(ty - ty0) * 256:(ty - ty0 + 1) * 256, (tx - tx0) * 256:(tx - tx0 + 1) * 256] = pale(tz, tx, ty)
    mi = np.clip((px - tx0 * 256).astype(int), 0, mosaic.shape[1] - 1)
    mj = np.clip((py - ty0 * 256).astype(int), 0, mosaic.shape[0] - 1)
    c = mosaic[mj, mi].astype(int)
    water_s = (abs(c[..., 0] - 190) < 14) & (abs(c[..., 1] - 210) < 14) & (c[..., 2] > 240)
    from scipy.ndimage import binary_closing, binary_opening
    water = binary_opening(binary_closing(water_s.mean(axis=(2, 3)) >= 0.5, iterations=2), iterations=1)

    # viewshed grids
    tr = Transformer.from_crs('EPSG:4326', 'EPSG:6677', always_xy=True)
    gx, gy = tr.transform(lon, lat)
    runs = {}
    for key, src in (('with', o.get('vs-with', 'work/viewshed')), ('without', o.get('vs-without', 'work/viewshed-terrain'))):
        v = np.load(P / src / 'viewshed.npz')
        ox, oy = v['origin']
        res = float(v['res'])
        ci = ((gx - ox) / res).astype(np.int64)
        cj = ((oy - gy) / res).astype(np.int64)
        inside = (ci >= 0) & (cj >= 0) & (ci < v['visible'].shape[1]) & (cj < v['visible'].shape[0])
        ci = np.clip(ci, 0, v['visible'].shape[1] - 1)
        cj = np.clip(cj, 0, v['visible'].shape[0] - 1)
        runs[key] = {'vis': (inside & v['visible'][cj, ci]).mean(axis=(2, 3)) >= 0.5,
                     'unk': (~inside | v['unknown'][cj, ci]).mean(axis=(2, 3)) >= 0.5,
                     'bld': (inside & v['building'][cj, ci]).mean(axis=(2, 3)) >= 0.5}
    known = ~runs['with']['unk']

    img = np.where(known[..., None], LAND, OUTSIDE).astype(np.float32)
    img[water] = WATER
    if mode == 'diff':
        now = runs['with']['vis']
        # visible on bare terrain but not now: the ground the buildings now hide, and the buildings' own footprints
        lost = runs['without']['vis'] & ~now
        layers = [(lost, AMBER), (now, MAGENTA)]
    else:
        layers = [(runs[mode]['vis'], MAGENTA)]
    for mask, col in layers:
        img[mask] = img[mask] * (1 - alpha) + col * alpha
    out = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(out)
    from scipy.ndimage import binary_erosion
    if 'edge' in o:
        for mask, col in layers:
            edge = mask & ~binary_erosion(mask)
            ys, xs = np.nonzero(edge)
            dark = tuple(int(v * 0.62) for v in col)
            for x, y in zip(xs, ys):
                d.point((x, y), fill=dark)
    # water outline on top
    wedge = water & ~binary_erosion(water)
    arr = np.asarray(out).copy()
    arr[wedge] = (60, 140, 200)
    out = Image.fromarray(arr)
    d = ImageDraw.Draw(out)
    # railways (surface)
    osm = json.loads((P / 'work/thumbmap/osm.json').read_text())
    for el in osm['elements']:
        t = el.get('tags', {})
        if el['type'] != 'way' or t.get('railway') != 'rail' or t.get('tunnel') in ('yes', 'building_passage'):
            continue
        g = el.get('geometry') or []
        if len(g) < 2:
            continue
        xs, ys = to_screen(np.array([p['lon'] for p in g]), np.array([p['lat'] for p in g]))
        d.line(list(zip(xs.tolist(), ys.tolist())), fill=(120, 120, 128), width=2)
    out.save(P / f'out/thumbnail/map-{name}.png')
    labels = {}
    wards = json.loads((P / 'work/thumbmap/wards.json').read_text())
    for kind, items in (('wards', wards), *PLACES.items()):
        labels[kind] = {}
        for k, (lo, la) in items.items():
            x, y = to_screen(lo, la)
            if 0 <= x < W and 0 <= y < H:
                labels[kind][k] = [round(float(x), 1), round(float(y), 1)]
    labels['slopes'] = {}  # other 富士見坂 (thumbnail/slopes.json, approximate positions), not the eye point
    for sl in json.loads((P / 'thumbnail/slopes.json').read_text())['slopes']:
        if sl['name'] in PLACES['eye']:
            continue
        x, y = to_screen(*sl['at'])
        if 0 <= x < W and 0 <= y < H:
            labels['slopes'][sl['name']] = [round(float(x), 1), round(float(y), 1)]
    fx, fy = to_screen(138.727363, 35.360626)
    labels['fuji'] = [float(fx), float(fy)]
    (P / f'out/thumbnail/map-{name}.json').write_text(json.dumps(labels, ensure_ascii=False))
    print(name, f'z={z:.2f}', 'known', round(float(known.mean()), 3))


if __name__ == '__main__':
    main()
