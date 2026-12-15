"""各地名の代表点で、標高と、周り (半径 500 m と 1 km) の中での相対的な高さを測る。

データ: points.parquet (01_points.py)、地理院 標高タイル dem_png ズーム 12 (02_fetch_dem.py がキャッシュ)。
方法: 代表点のタイルと周りの 3x3 タイルをつないで、点の標高 h0 (双一次補間なしの最寄り画素) と、
  半径 r の円の中の画素 (データ無し = 海など は除く) について
    tpi_r = h0 - 円内の平均 (m、負なら周りより低い)
    pct_r = 円内で h0 より低い画素の割合 (0 = 円の中で一番低い、1 = 一番高い)
  を出す。画素の大きさは 38.2 m x cos(緯度)。
使い方: systemd-run ... uv run --no-project --with 'duckdb>=1.5.5' --with numpy --with pillow python -I trial/03_relief.py
出力: REPO/tmp/.cache/valley-place-names/relief.parquet
"""
import sys, pathlib, functools
import duckdb, numpy as np
REPO = pathlib.Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / 'packages/pipeline'))
from plateau_pp.gsi_dem_grid import _decode_dem_png_nan
Z = 12; N = 2 ** Z
CACHE = REPO / 'tmp/.cache/gsi/dem_png' / str(Z)
OUT = REPO / 'tmp/.cache/valley-place-names/relief.parquet'

@functools.lru_cache(maxsize=4096)
def tile(x, y):
    p = CACHE / str(x) / f'{y}.png'
    if not p.exists():
        return None
    return _decode_dem_png_nan(p.read_bytes() or None)

def block(x, y):
    g = np.full((768, 768), np.nan, dtype=np.float32)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            t = tile(x + dx, y + dy)
            if t is not None:
                g[(dy + 1) * 256:(dy + 2) * 256, (dx + 1) * 256:(dx + 2) * 256] = t
    return g

con = duckdb.connect()
rows = con.execute(f"select lg_code, oaza_cho, lon, lat from '{REPO}/tmp/.cache/valley-place-names/points.parquet' where lon is not null").fetchall()
lon = np.array([r[2] for r in rows]); lat = np.array([r[3] for r in rows])
fx = (lon + 180) / 360 * N
fy = (1 - np.arcsinh(np.tan(np.radians(lat))) / np.pi) / 2 * N
tx = np.floor(fx).astype(int); ty = np.floor(fy).astype(int)
order = np.lexsort((ty, tx))
res = np.full((len(rows), 5), np.nan)
masks = {}
def disk(r_px):
    k = int(np.ceil(r_px)); yy, xx = np.mgrid[-k:k + 1, -k:k + 1]
    return k, (xx ** 2 + yy ** 2) <= r_px ** 2
cur = None
for n, i in enumerate(order):
    key = (tx[i], ty[i])
    if key != cur:
        cur = key; g = block(*key)
    px = int((fx[i] - tx[i]) * 256) + 256; py = int((fy[i] - ty[i]) * 256) + 256
    h0 = g[py, px]
    if np.isnan(h0):
        continue
    m = 38.22 * np.cos(np.radians(lat[i]))
    out = [h0]
    for r in (500, 1000):
        rp = round(r / m, 1)
        if rp not in masks:
            masks[rp] = disk(rp)
        k, d = masks[rp]
        w = g[py - k:py + k + 1, px - k:px + k + 1][d]
        w = w[~np.isnan(w)]
        out += [h0 - w.mean(), (w < h0).mean()]
    res[i] = out
    if n % 20000 == 0:
        print(n, flush=True)
import csv
tsv = OUT.with_suffix('.tsv')
with open(tsv, 'w', newline='') as f:
    w = csv.writer(f, delimiter='\t')
    w.writerow(['lg_code', 'oaza_cho', 'lon', 'lat', 'h0', 'tpi500', 'pct500', 'tpi1k', 'pct1k'])
    for r, (x, y), v in zip(rows, zip(lon, lat), res):
        w.writerow([r[0], r[1], x, y] + ['' if np.isnan(t) else round(float(t), 4) for t in v])
con.execute(f"copy (select * from read_csv('{tsv}', delim='\t', header=true, quote='', types={{'lg_code':'VARCHAR'}})) to '{OUT}' (format parquet)")
tsv.unlink()
print('== done ==', len(rows), 'with h0', int((~np.isnan(res[:, 0])).sum()))
