"""全国の地名の代表点 (と周り約 1 km) を覆う、地理院 標高タイル dem_png のズーム 12 を取ってキャッシュする。

データ: 国土地理院 標高タイル dem_png (DEM10B 由来、ズーム 12 で 1 画素 約 31 m @ 北緯 35 度)。出典: 国土地理院 (地理院タイル利用規約)。
方法: points.parquet の各点に ±0.012 度 (経度) ±0.01 度 (緯度) の 9 点を足し、それが落ちるタイルを全部取る。
  1 枚ずつ、0.12 秒の間隔を空けて取る。キャッシュは共有の REPO/tmp/.cache/gsi/dem_png/12/x/y.png
  (gsi_footprints._cached と同じ形。空ファイルは 404 = データ無し)。
使い方: systemd-run ... uv run --no-project --with 'duckdb>=1.5.5' --with numpy python -I trial/02_fetch_dem.py
最後に "== done ==" と枚数を書く。
"""
import sys, time, pathlib
import duckdb, numpy as np
REPO = pathlib.Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / 'packages/pipeline'))
from plateau_pp.gsi_footprints import _cached, default_fetch
Z = 12
CACHE = REPO / 'tmp/.cache/gsi'
a = np.array(duckdb.connect().execute(f"select lon,lat from '{REPO}/tmp/.cache/valley-place-names/points.parquet' where lon is not null").fetchall())
n = 2 ** Z; tiles = set()
for dx in (-0.012, 0, 0.012):
    for dy in (-0.01, 0, 0.01):
        lon = a[:, 0] + dx; lat = a[:, 1] + dy
        x = np.floor((lon + 180) / 360 * n).astype(int)
        y = np.floor((1 - np.arcsinh(np.tan(np.radians(lat))) / np.pi) / 2 * n).astype(int)
        tiles |= set(zip(x.tolist(), y.tolist()))
tiles = sorted(tiles)
print('tiles', len(tiles), flush=True)
got = 0
for i, (x, y) in enumerate(tiles):
    rel = f'dem_png/{Z}/{x}/{y}.png'
    if not (CACHE / rel).exists():
        _cached(CACHE, rel, f'https://cyberjapandata.gsi.go.jp/xyz/dem_png/{Z}/{x}/{y}.png', default_fetch)
        got += 1
        time.sleep(0.12)
    if i % 500 == 0:
        print(i, got, flush=True)
print('== done ==', len(tiles), 'fetched', got, flush=True)
