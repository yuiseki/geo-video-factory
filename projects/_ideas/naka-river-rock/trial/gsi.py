"""地理院タイルを 1 枚ずつ取り、bbox の画像か標高の配列にする。控えは tmp/.cache/legend-terrain/naka-river-rock/gsi/。"""
import io, math, time, urllib.error, urllib.request
from pathlib import Path
import numpy as np
from PIL import Image
WORK = Path(__file__).resolve().parents[4]/'tmp/.cache/legend-terrain/naka-river-rock'
JPG = {'seamlessphoto'}
def px(lon, lat, z):
    n = 256*2**z
    return (lon+180)/360*n, (1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n
def lonlat(x, y, z):
    n = 256*2**z
    return x/n*360-180, math.degrees(math.atan(math.sinh(math.pi*(1-2*y/n))))
def tile(layer, z, x, y):
    ext = 'jpg' if layer in JPG else 'png'
    p = WORK/'gsi'/layer/str(z)/str(x)/f'{y}.{ext}'
    if not p.exists():
        try:
            rq = urllib.request.Request(f'https://cyberjapandata.gsi.go.jp/xyz/{layer}/{z}/{x}/{y}.{ext}', headers={'User-Agent': 'geo-video-factory/1.0'})
            data = urllib.request.urlopen(rq, timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code != 404: raise
            data = b''  # 404 は「無い」の印として空で控える
        p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(data); time.sleep(.25)
    b = p.read_bytes()
    return Image.open(io.BytesIO(b)) if b else None
def mosaic(layer, bbox, z, blank=(255, 255, 255)):
    """bbox (西, 南, 東, 北) の RGB 画像と、左上の画素座標を返す。"""
    x0, y0 = px(bbox[0], bbox[3], z); x1, y1 = px(bbox[2], bbox[1], z)
    x0, y0, x1, y1 = map(int, (x0, y0, x1, y1))
    im = Image.new('RGB', (x1-x0, y1-y0), blank)
    for x in range(x0//256, x1//256+1):
        for y in range(y0//256, y1//256+1):
            t = tile(layer, z, x, y)
            if t is None: continue
            t = t.convert('RGBA'); im.paste(t, (x*256-x0, y*256-y0), t)
    return im, (x0, y0)
def dem(layer, bbox, z):
    """標高タイルを m の配列にする。無効値は nan。"""
    im, o = mosaic(layer, bbox, z, (128, 0, 0))
    a = np.asarray(im).astype(np.int64); v = a[..., 0]*65536+a[..., 1]*256+a[..., 2]
    e = np.where(v < 2**23, v, v-2**24)*0.01
    return np.where(v == 2**23, np.nan, e), o
