"""いまの標高で、消えた湖に水を戻す。再現の手順は 01_extract.py の冒頭。

昔の形から 1.5 km までの標高 (国土地理院の標高タイル。DEM5A、無い所は 10 m の DEM) を使う。
水面の高さを 0.1 m ずつ変え、昔の形とつながる低い所を水とみなす。昔の形といちばん重なる高さ (IoU が最大) を選ぶ。
いまの堤防、排水路、ポンプは考えない。形を思い出すための計算で、浸水の予測ではない。
今江潟は DEM5A が四角く欠けていて使えないので外した。
出力: tmp/.cache/vanished-lakes/refill/<名前>.npz、research/refill.csv
"""
import io, math, sys, time, urllib.error, urllib.request
from pathlib import Path
import geopandas as gpd, numpy as np, pandas as pd, shapely
from PIL import Image
from scipy import ndimage as ndi
HERE = Path(__file__).resolve().parent; REPO = HERE.parents[3]
W = REPO / 'tmp/.cache/vanished-lakes'; C = REPO / 'tmp/.cache/gsi'; (W / 'refill').mkdir(exist_ok=True)
PLACES = {'大中の湖': 15, '品井沼': 15, '巨椋池': 15, '鎧潟': 15, '河北潟': 15, '八郎潟': 14}


def tile(layer, z, x, y):
    p = C / f'{layer}/{z}/{x}/{y}.png'
    if not p.exists():
        p.parent.mkdir(parents=True, exist_ok=True)
        try: d = urllib.request.urlopen(f'https://cyberjapandata.gsi.go.jp/xyz/{layer}/{z}/{x}/{y}.png', timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code != 404: raise
            d = b''
        p.write_bytes(d); time.sleep(.3)
    if not p.stat().st_size: return np.full((256, 256), np.nan)
    a = np.asarray(Image.open(p).convert('RGB')).astype(int); v = a[..., 0] * 65536 + a[..., 1] * 256 + a[..., 2]
    return np.where(v == 8388608, np.nan, np.where(v < 8388608, v, v - 16777216) * .01)


t = gpd.read_file(W / 'lakes.gpkg'); rows = []
for name, z in PLACES.items():
    geo = t[t.name == name].geometry.iloc[0]
    g3 = gpd.GeoSeries([geo], crs=t.crs).to_crs(3857).iloc[0]; a, b, c, d = gpd.GeoSeries([geo.buffer(1500)], crs=t.crs).to_crs(3857).total_bounds
    H = 20037508.342789244; s = 2 * H / 2 ** z
    X0, X1, Y0, Y1 = int((a + H) // s), int((c + H) // s), int((H - d) // s), int((H - b) // s)
    e = np.full(((Y1 - Y0 + 1) * 256, (X1 - X0 + 1) * 256), np.nan, 'float32')
    for y in range(Y0, Y1 + 1):
        for x in range(X0, X1 + 1):
            v = tile('dem5a_png', 15, x, y) if z == 15 else tile('dem_png', 14, x, y)
            if z == 15 and np.isnan(v).any():
                u = tile('dem_png', 14, x // 2, y // 2); i, j = (y % 2) * 128, (x % 2) * 128
                v = np.where(np.isnan(v), np.kron(u[i:i + 128, j:j + 128], np.ones((2, 2))), v)
            e[(y - Y0) * 256:(y - Y0 + 1) * 256, (x - X0) * 256:(x - X0 + 1) * 256] = v
    px = s / 256; x = X0 * s - H + (np.arange(e.shape[1]) + .5) * px; y = H - Y0 * s - (np.arange(e.shape[0]) + .5) * px
    gx, gy = np.meshgrid(x, y); old = shapely.contains_xy(g3, gx, gy)
    k = math.cos(math.radians(gpd.GeoSeries([geo.centroid], crs=t.crs).to_crs(4326).y.iloc[0])); cell = (px * k) ** 2 / 1e6
    core = ndi.binary_erosion(old, iterations=max(1, int(50 / (px * k))))
    f = np.where(np.isnan(e), -99, e)   # 標高の無い所は水面 (いまの湖や川)
    best = None
    for L in np.arange(-5, 90, .1) if name != '大中の湖' else np.arange(80, 90, .1):
        m = f < L
        if m[old].mean() < .3: continue
        lab, _ = ndi.label(m); ids = np.unique(lab[core]); w = np.isin(lab, ids[ids > 0])
        iou = (w & old).sum() / (w | old).sum()
        if best is None or iou > best[0]: best = (iou, L, w)
        if m[old].mean() > .995 and iou < best[0] - .1: break
    iou, L, w = best; q = e[old]; q = q[~np.isnan(q)]
    np.savez_compressed(W / f'refill/{name}.npz', e=e, old=old, water=w, L=L, px=px * k, x0=X0 * s - H, y1=H - Y0 * s, px3=px)
    rows.append(dict(name=name, dem='DEM5A' if z == 15 else 'DEM10B', level_m=round(L, 1), iou=round(iou, 2), inside=round((w & old).sum() / old.sum(), 2),
                     water_km2=round(w.sum() * cell, 2), old_km2=round(old.sum() * cell, 2), ground_median=round(float(np.median(q)), 2), below_sea=round(float((q < 0).mean()), 2)))
    print(rows[-1], flush=True)
pd.DataFrame(rows).to_csv(HERE.parent / 'research/refill.csv', index=False)
