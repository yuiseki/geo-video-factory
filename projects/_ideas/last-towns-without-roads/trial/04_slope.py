"""仮説 H1 (崖) を見る。places.csv の「つながった」所のまわり 2 km の陸の傾き (中央値) と、車が来た年の順位相関。
標高は国土地理院の標高タイル (dem_png、z13)。1 枚ずつ、0.3 秒あけて取り、tmp/.cache/last-towns-without-roads/dem/ に置く。
使い方: systemd-run ... python3 04_slope.py。関数 dem(lat, lon, km, z) は 05 でも使う。"""
import csv, io, math, time, urllib.request
from pathlib import Path
import numpy as np
from PIL import Image
C = Path('tmp/.cache/last-towns-without-roads/dem'); C.mkdir(exist_ok=True)
def tile(z, x, y):
    f = C / f'{z}_{x}_{y}.png'
    if not f.exists():
        try: b = urllib.request.urlopen(f'https://cyberjapandata.gsi.go.jp/xyz/dem_png/{z}/{x}/{y}.png', timeout=30).read()
        except urllib.error.HTTPError: b = b''
        f.write_bytes(b); time.sleep(.3)
    b = f.read_bytes()
    if not b: return np.full((256, 256), np.nan)
    a = np.asarray(Image.open(io.BytesIO(b)).convert('RGB')).astype(np.int64); v = a[..., 0]*65536 + a[..., 1]*256 + a[..., 2]
    return np.where(v == 1 << 23, np.nan, np.where(v > 1 << 23, v - (1 << 24), v) * .01)
def px(la, lo, z):
    n = 256 * 2**z; return (lo + 180)/360*n, (1 - math.asinh(math.tan(math.radians(la)))/math.pi)/2*n
def dem(la, lo, km, z):
    """中心から東西南北 km の四角。返り値は標高、1 画素の m、左上の画素の位置"""
    r = 156543.034*math.cos(math.radians(la))/2**z; h = int(km*1000/r); X, Y = px(la, lo, z); x0, y0 = int(X)-h, int(Y)-h
    tx = range(x0//256, (x0+2*h)//256+1); ty = range(y0//256, (y0+2*h)//256+1)
    M = np.block([[tile(z, a, b) for a in tx] for b in ty]); return M[y0-ty[0]*256:, x0-tx[0]*256:][:2*h, :2*h], r, (x0, y0)
if __name__ == '__main__':
    from scipy.stats import spearmanr
    R = []
    for p in csv.DictReader(open(Path(__file__).parent / 'places.csv')):
        if p['kind'] != 'つながった': continue
        d, r, _ = dem(float(p['lat']), float(p['lon']), 2, 13); gy, gx = np.gradient(d, r); s = np.degrees(np.arctan(np.hypot(gx, gy)))
        h = len(d)//2; yy, xx = np.mgrid[-h:h, -h:h]; k = np.isfinite(s) & (np.hypot(yy, xx)*r < 2000)
        R.append((int(p['first_car']), p['name'], np.median(s[k]), np.mean(s[k] > 30), '船' in p['before'] or '舟' in p['before']))
    R.sort()
    for a in R: print(a[0], a[1], '傾きの中央値 %.1f 度' % a[2], '30 度より急 %.0f %%' % (a[3]*100), '海か湖か川' if a[4] else '山')
    Y = [a[0] for a in R]; print('全部', len(R), spearmanr(Y, [a[2] for a in R])); W = [a for a in R if a[4]]; print('水辺だけ', len(W), spearmanr([a[0] for a in W], [a[2] for a in W]))
