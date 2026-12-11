"""Background of the map-type thumbnail: a pale grey GSI map with the cells that see the summit painted magenta.

    python thumbnail/viewshed_hero.py [--center=lon,lat] [--zoom=14] [--scale=1.0] [--grow=1] [--src=work/viewshed] [--name=e]

Inputs: work/viewshed/viewshed.npz (analysis/viewshed_map.py). Base map: GSI 淡色地図 (pale) tiles, cached under
$GEO_VIDEO_CACHE/gsi/pale. Output: out/thumbnail/<name>-hero.png (1280x720) and out/thumbnail/<name>-hero.json (pixel
positions of Nippori Fujimizaka and the direction to Fuji, for the HTML).
"""
from __future__ import annotations

import json
import math
import sys
import urllib.request
from pathlib import Path

import numpy as np
from PIL import Image
from pyproj import Geod, Transformer

P = Path(__file__).resolve().parent.parent
REPO = P.parents[4]
sys.path.insert(0, str(REPO / 'packages' / 'pipeline'))
from shared_cache import cache_root  # noqa: E402

W, H = 1280, 720
NIPPORI = (139.767368, 35.729886)
FUJI = (138.727363, 35.360626)
PALE = 'https://cyberjapandata.gsi.go.jp/xyz/pale/{z}/{x}/{y}.png'


def opts() -> dict[str, str]:
    return dict((a[2:].split('=', 1) + [''])[:2] for a in sys.argv[1:] if a.startswith('--'))


def world_px(lon: float, lat: float, z: int) -> tuple[float, float]:
    n = 256 * 2 ** z
    x = (lon + 180) / 360 * n
    y = (1 - math.log(math.tan(math.radians(lat)) + 1 / math.cos(math.radians(lat))) / math.pi) / 2 * n
    return x, y


def tile(z: int, x: int, y: int) -> Image.Image:
    path = cache_root() / 'gsi' / 'pale' / str(z) / str(x) / f'{y}.png'
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(PALE.format(z=z, x=x, y=y), headers={'User-Agent': 'geo-video-factory'})
        path.write_bytes(urllib.request.urlopen(req, timeout=30).read())
    return Image.open(path).convert('RGB')


def main() -> None:
    o = opts()
    z = int(o.get('zoom', '14'))
    scale = float(o.get('scale', '1.0'))            # screen px per world px at z
    clon, clat = (float(v) for v in o.get('center', '139.785,35.735').split(','))
    grow = int(o.get('grow', '1'))
    cx, cy = world_px(clon, clat, z)
    left, top = cx - W / 2 / scale, cy - H / 2 / scale
    ww, hh = int(math.ceil(W / scale)), int(math.ceil(H / scale))

    base = Image.new('RGB', (ww, hh))
    for tx in range(int(left // 256), int((left + ww) // 256) + 1):
        for ty in range(int(top // 256), int((top + hh) // 256) + 1):
            base.paste(tile(z, tx, ty), (int(tx * 256 - left), int(ty * 256 - top)))
    g = np.asarray(base.convert('L'), dtype=np.float32)
    g = 200 + (g - 128) * 0.45                     # quiet grey
    rgb = np.repeat(np.clip(g, 0, 255)[..., None], 3, axis=2)

    vs = np.load(P / o.get('src', 'work/viewshed') / 'viewshed.npz')
    vis, unk, bld = vs['visible'], vs['unknown'], vs['building']
    x0, y1 = vs['origin']
    res = float(vs['res'])
    # sample the plane grid at each screen pixel's lon/lat (nearest)
    jj, ii = np.mgrid[0:hh, 0:ww].astype(np.float64)
    n = 256 * 2 ** z
    lon = (left + ii + 0.5) / n * 360 - 180
    lat = np.degrees(np.arctan(np.sinh(math.pi * (1 - 2 * (top + jj + 0.5) / n))))
    px, py = Transformer.from_crs('EPSG:4326', 'EPSG:6677', always_xy=True).transform(lon, lat)
    ci = ((px - x0) / res).astype(np.int64)
    cj = ((y1 - py) / res).astype(np.int64)
    ok = (ci >= 0) & (cj >= 0) & (ci < vis.shape[1]) & (cj < vis.shape[0])
    ci, cj = np.clip(ci, 0, vis.shape[1] - 1), np.clip(cj, 0, vis.shape[0] - 1)
    # each screen pixel covers about (40075 km cos(lat) / n) m; take the max over the cells under it
    m_per_px = 40075016.7 * math.cos(math.radians(clat)) / n
    k = max(1, int(round(m_per_px / res)))
    from scipy.ndimage import maximum_filter
    vmax = maximum_filter(vis.astype(np.uint8), size=k * (2 * grow + 1)) if (k > 1 or grow) else vis
    v = ok & vmax[cj, ci].astype(bool)
    u = ~ok | unk[cj, ci]
    rgb[u] = rgb[u] * 0.3 + np.array([252, 252, 252]) * 0.7    # not computed: washed out, so no pink there does not read as "not visible"
    rgb[v] = [235, 0, 120]
    img = Image.fromarray(rgb.astype(np.uint8)).resize((W, H), Image.LANCZOS)
    (P / 'out/thumbnail').mkdir(parents=True, exist_ok=True)
    name = o.get('name', 'e')
    img.save(P / f'out/thumbnail/{name}-hero.png')

    def screen(lo: float, la: float) -> list[float]:
        x, y = world_px(lo, la, z)
        return [(x - left) * scale, (y - top) * scale]
    az = Geod(ellps='WGS84').inv(clon, clat, *FUJI)[0]
    meta = {'nippori': screen(*NIPPORI), 'fuji_azimuth': az % 360, 'center': [clon, clat], 'zoom': z, 'scale': scale}
    (P / f'out/thumbnail/{name}-hero.json').write_text(json.dumps(meta))
    print(json.dumps(meta))


if __name__ == '__main__':
    main()
