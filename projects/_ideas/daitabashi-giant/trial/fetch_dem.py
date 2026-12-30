"""代田橋のまわりの地理院タイル (標高 5m、陰影起伏図、淡色地図) を取り、標高の配列を npz に置く。

出典: 国土地理院 (地理院タイル)。置き場: tmp/.cache/legend-terrain/daitabashi-giant/gsi/
"""
import io, math, time, urllib.error, urllib.request
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[4]
BASE = ROOT/'tmp/.cache/legend-terrain/daitabashi-giant'
BBOX = (139.648, 35.650, 139.676, 35.675)  # 西 南 東 北
LAYERS = {'dem5a_png': (15, 'png'), 'pale': (16, 'png'), 'hillshademap': (16, 'png')}


def px(lon, lat, z):
    n = 256*2**z
    return (lon+180)/360*n, (1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n


def tile(layer, ext, z, x, y):
    p = BASE/'gsi'/layer/str(z)/str(x)/f'{y}.{ext}'
    if not p.exists():
        rq = urllib.request.Request(f'https://cyberjapandata.gsi.go.jp/xyz/{layer}/{z}/{x}/{y}.{ext}',
                                    headers={'User-Agent': 'geo-video-factory/1.0'})
        data = urllib.request.urlopen(rq, timeout=60).read()
        p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(data); time.sleep(.25)
    return np.asarray(Image.open(io.BytesIO(p.read_bytes())).convert('RGB'))


def mosaic(layer):
    z, ext = LAYERS[layer]
    x0, y0 = px(BBOX[0], BBOX[3], z); x1, y1 = px(BBOX[2], BBOX[1], z)
    tx0, ty0 = int(x0//256), int(y0//256)
    rows = [np.hstack([tile(layer, ext, z, x, y) for x in range(tx0, int(x1//256)+1)])
            for y in range(ty0, int(y1//256)+1)]
    a = np.vstack(rows); ox, oy = int(x0)-tx0*256, int(y0)-ty0*256
    return a[oy:oy+int(y1)-int(y0), ox:ox+int(x1)-int(x0)], int(x0), int(y0)


def dem():
    a, ox, oy = mosaic('dem5a_png'); a = a.astype(np.int64)
    v = a[..., 0]*65536+a[..., 1]*256+a[..., 2]
    h = np.where(v < 2**23, v*.01, (v-2**24)*.01); h[v == 2**23] = np.nan
    return h, ox, oy


if __name__ == '__main__':
    h, ox, oy = dem()
    for l in ('pale', 'hillshademap'): mosaic(l)
    print(h.shape, np.nanmin(h), np.nanmax(h), 'nan', np.isnan(h).sum())
