"""国土地理院の標高タイル (dem5a_png、無い画素は dem_png) を 1 枚ずつ取り、bbox の標高の配列にする。
置き場は tmp/.cache/legend-terrain/omi-fuji-alone/gsi/。1 枚ごとに 0.25 秒あける。画像を公開する時は出典を書く。"""
import io, math, time, urllib.error, urllib.request
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parents[4]
WORK = ROOT/'tmp/.cache/legend-terrain/omi-fuji-alone'
CACHE = WORK/'gsi'

def px(lon, lat, z):
    n = 256*2**z
    return (lon+180)/360*n, (1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n

def lonlat(x, y, z):
    n = 256*2**z
    return x/n*360-180, math.degrees(math.atan(math.sinh(math.pi*(1-2*y/n))))

def raw(layer, z, x, y, ext='png'):
    p = CACHE/layer/str(z)/str(x)/f'{y}.{ext}'
    if not p.exists():
        data = b''
        for _ in range(4):
            try:
                rq = urllib.request.Request(f'https://cyberjapandata.gsi.go.jp/xyz/{layer}/{z}/{x}/{y}.{ext}', headers={'User-Agent': 'geo-video-factory/1.0'})
                data = urllib.request.urlopen(rq, timeout=60).read(); break
            except urllib.error.HTTPError as e:
                if e.code == 404: break
                time.sleep(2)
            except OSError: time.sleep(2)
        else: raise RuntimeError(p)
        p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(data); time.sleep(.25)
    return p.read_bytes()

def demtile(layer, z, x, y):
    b = raw(layer, z, x, y)
    if not b: return np.full((256, 256), np.nan)
    a = np.asarray(Image.open(io.BytesIO(b)).convert('RGB')).astype(np.int64)
    v = a[..., 0]*65536+a[..., 1]*256+a[..., 2]
    h = np.where(v < 2**23, v, v-2**24)*.01
    return np.where(v == 2**23, np.nan, h)

def dem(bbox, z, layer, fill=None):
    """bbox (西, 南, 東, 北) をおおうタイルをつないだ標高 [m] と、左上の画素の座標。"""
    x0, y0 = px(bbox[0], bbox[3], z); x1, y1 = px(bbox[2], bbox[1], z)
    tx0, ty0, tx1, ty1 = int(x0//256), int(y0//256), int(x1//256), int(y1//256)
    out = np.full(((ty1-ty0+1)*256, (tx1-tx0+1)*256), np.nan)
    for ty in range(ty0, ty1+1):
        for tx in range(tx0, tx1+1):
            out[(ty-ty0)*256:(ty-ty0+1)*256, (tx-tx0)*256:(tx-tx0+1)*256] = demtile(layer, z, tx, ty)
    ox, oy = tx0*256, ty0*256
    if fill and np.isnan(out).any():      # 穴は 1 段粗い dem_png (10 m) の最近傍で埋める
        lo, fx, fy = dem(bbox, z-1, fill)
        yy, xx = np.nonzero(np.isnan(out))
        ly, lx = (yy+oy)//2-fy, (xx+ox)//2-fx
        ok = (ly >= 0) & (lx >= 0) & (ly < lo.shape[0]) & (lx < lo.shape[1])
        out[yy[ok], xx[ok]] = lo[ly[ok], lx[ok]]
    return out, ox, oy
