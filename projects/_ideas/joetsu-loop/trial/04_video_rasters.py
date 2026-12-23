"""長編の映像が読む下絵を作る: 標高と空中写真を同じ画素の格子で切り出し、tmp/.cache/joetsu-loop/ に置く。

データ: 国土地理院 標高タイル (dem_png、DEM10B)、国土地理院 シームレス空中写真 (seamlessphoto)。出典の明記が要る。
      上越新幹線の線は shinkansen-detours の shinkansen_tracks.json (OpenStreetMap)。
      海岸線は first-sunrise の coast.npz (国土数値情報を加工) を、本州の中ほどだけ切り出す。
方法: タイルは共有のキャッシュ (tmp/.cache/gsi) にあれば読むだけ。無いタイルは tmp/.cache/joetsu-loop/gsi/ に取る。
出力: tmp/.cache/joetsu-loop/{wide,yubiso,matsukawa,yuzawa}.npz (dem: m、rgb、west、north、z、up)、lines.json、coast.npz
使い方: (ホストの資源制限の規則で囲んで) python3 trial/04_video_rasters.py
"""
import io
import json
import math
import pathlib
import time
import urllib.request

import numpy as np
from PIL import Image

REPO = next(p for p in pathlib.Path(__file__).resolve().parents if (p / 'AGENTS.md').exists())
SHARED = REPO / 'tmp/.cache/gsi'
OUT = REPO / 'tmp/.cache/joetsu-loop'
URL = 'https://cyberjapandata.gsi.go.jp/xyz/{layer}/{z}/{x}/{y}.{ext}'

# 名前: (西, 南, 東, 北, 標高のズーム, 写真のズーム)
AREAS = {
    'wide': (138.74, 36.66, 139.08, 36.98, 13, 13),
    'yubiso': (138.935, 36.775, 139.035, 36.855, 14, 16),
    'matsukawa': (138.795, 36.855, 138.895, 36.935, 14, 16),
    'yuzawa': (138.775, 36.905, 138.845, 36.965, 14, 16),
}


def tile(layer, z, x, y):
    ext = 'jpg' if layer == 'seamlessphoto' else 'png'
    rel = f'{layer}/{z}/{x}/{y}.{ext}'
    for base in (SHARED, OUT / 'gsi'):
        if (base / rel).exists():
            return (base / rel).read_bytes()
    try:
        time.sleep(0.1)
        data = urllib.request.urlopen(urllib.request.Request(URL.format(layer=layer, z=z, x=x, y=y, ext=ext), headers={'User-Agent': 'geo-video'}), timeout=30).read()
    except Exception as e:  # 無いタイルは空
        print('無い', rel, e)
        return None
    (OUT / 'gsi' / rel).parent.mkdir(parents=True, exist_ok=True)
    (OUT / 'gsi' / rel).write_bytes(data)
    return data


def px(lon, lat, z):
    n = 2 ** z * 256
    return (lon + 180) / 360 * n, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n


def mosaic(layer, z, west, south, east, north):
    x0, y0 = (math.floor(v) for v in px(west, north, z))
    x1, y1 = (math.ceil(v) for v in px(east, south, z))
    out = np.zeros((y1 - y0, x1 - x0, 3), 'u1')
    for ty in range(y0 // 256, (y1 - 1) // 256 + 1):
        for tx in range(x0 // 256, (x1 - 1) // 256 + 1):
            data = tile(layer, z, tx, ty)
            if data is None:
                continue
            t = np.asarray(Image.open(io.BytesIO(data)).convert('RGB'))
            ax, ay, bx, by = max(x0, tx * 256), max(y0, ty * 256), min(x1, tx * 256 + 256), min(y1, ty * 256 + 256)
            out[ay - y0:by - y0, ax - x0:bx - x0] = t[ay - ty * 256:by - ty * 256, ax - tx * 256:bx - tx * 256]
    return out, x0, y0


def height(rgb):
    v = rgb[..., 0].astype('i4') * 65536 + rgb[..., 1].astype('i4') * 256 + rgb[..., 2]
    h = np.where(v < 2 ** 23, v, v - 2 ** 24) * 0.01
    h[v == 2 ** 23] = np.nan
    return h.astype('f4')


def area(name):
    west, south, east, north, zd, zp = AREAS[name]
    rgb, x0, y0 = mosaic('seamlessphoto', zp, west, south, east, north)
    up = 2 ** (zp - zd)
    d, dx0, dy0 = mosaic('dem_png', zd, west - 0.002, south - 0.002, east + 0.002, north + 0.002)
    h = height(d)
    h[np.isnan(h)] = np.nanmin(h)
    im = Image.fromarray(h, 'F')
    # 写真の格子に合わせて、標高を拡大して切り出す
    big = im.resize((im.width * up, im.height * up), Image.BICUBIC) if up > 1 else im
    ox, oy = x0 - dx0 * up, y0 - dy0 * up
    dem = np.asarray(big.crop((ox, oy, ox + rgb.shape[1], oy + rgb.shape[0])), 'f4')
    n = 2 ** zp * 256
    np.savez_compressed(OUT / f'{name}.npz', dem=dem, rgb=rgb, x0=x0, y0=y0, z=zp)
    print(name, dem.shape, float(dem.min()), float(dem.max()), 'm/px', 40075016.7 * math.cos(math.radians((south + north) / 2)) / n)


def lines():
    """上越線の 2 本 (joetsu_loops.json の profile) と、上越新幹線 (shinkansen_tracks.json)。"""
    d = json.loads((REPO / 'tmp/.cache/route-terrain/joetsu_loops.json').read_text())
    out = {'old': d['古い線 (1931 年、ループあり)']['profile'], 'new': d['新しい線 (1967 年)']['profile'],
           'loops': d['古い線 (1931 年、ループあり)']['loops'], 'straight_km': d['straight_km']}
    s = json.loads((REPO / 'tmp/.cache/route-terrain/shinkansen_tracks.json').read_text())['上越']
    a, b = s['stations']['上毛高原'][2], s['stations']['越後湯沢'][2]
    out['shinkansen'] = [p for p in s['track'] if a - 0.3 <= p[2] <= b + 0.3]  # 経度、緯度、大宮からの km
    out['shinkansen_all'] = s['track']
    out['shinkansen_stations'] = s['stations']
    (OUT / 'lines.json').write_text(json.dumps(out, ensure_ascii=False))


def coast():
    src = REPO / 'tmp/.cache/first-sunrise/coast.npz'
    z = np.load(src)
    rings = np.split(z['pts'], np.cumsum(z['n'])[:-1])
    keep = [r for r in rings if r[:, 0].max() > 135.5 and r[:, 0].min() < 142.5 and r[:, 1].max() > 34.4 and r[:, 1].min() < 39.2 and len(r) > 30]
    np.savez_compressed(OUT / 'coast.npz', pts=np.concatenate(keep).astype('f4'), n=np.array([len(r) for r in keep]))
    print('coast', len(keep))


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    lines()
    coast()
    import sys
    for k in sys.argv[1:] or AREAS:
        area(k)
