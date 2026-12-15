"""全国の有人メッシュの周り (南に 25 km、東西に 25 km、北に 5 km) を覆う地理院 dem_png ズーム 12 (約 30 m) のタイルを揃える。

データ: 国土地理院 標高タイル dem_png (https://cyberjapandata.gsi.go.jp/xyz/dem_png/{z}/{x}/{y}.png)。
方法: s01 のメッシュ中心から必要なタイル番号を集め、共有キャッシュ REPO/tmp/.cache/gsi/dem_png/12/ に無いものだけを 0.15 秒間隔で取る。
      404 (海) は空ファイルで記録する (plateau_pp.gsi_footprints._cached と同じ約束)。
使い方: ... uv run --no-project --with 'duckdb>=1.5.5' python -I s02_fetch_z12.py [--dry]
"""
import math, sys, time, urllib.request, urllib.error, os
from pathlib import Path
import duckdb
REPO = Path('/home/yuiseki/Workspaces/repos/__yuiseki/geo-video-factory')
CACHE = REPO / 'tmp/.cache/gsi/dem_png/12'
Z = 12
def tx(lon): return int((lon + 180) / 360 * 2**Z)
def ty(lat): return int((1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * 2**Z)
rows = duckdb.connect().execute(f"select lat, lon from '{REPO}/tmp/.cache/sunless-villages/mesh1km.parquet'").fetchall()
need = set()
for lat, lon in rows:
    dlon = 0.25 / math.cos(math.radians(lat))
    for x in range(tx(lon - dlon), tx(lon + dlon) + 1):
        for y in range(ty(lat + 0.05), ty(lat - 0.23) + 1):
            need.add((x, y))
missing = [t for t in sorted(need) if not (CACHE / str(t[0]) / f'{t[1]}.png').exists()]
print('need', len(need), 'missing', len(missing), flush=True)
if '--dry' in sys.argv: sys.exit()
for i, (x, y) in enumerate(missing):
    url = f'https://cyberjapandata.gsi.go.jp/xyz/dem_png/{Z}/{x}/{y}.png'
    data = None
    for attempt in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'geo-video-factory/1.0'}), timeout=60) as r:
                data = r.read(); break
        except urllib.error.HTTPError as e:
            if e.code == 404: data = b''; break
        except Exception: pass
        time.sleep(2 * (attempt + 1))
    if data is None: print('fail', url, flush=True); continue
    p = CACHE / str(x) / f'{y}.png'; p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(f'.png.part{os.getpid()}'); tmp.write_bytes(data); tmp.replace(p)
    if i % 200 == 0: print(i, flush=True)
    time.sleep(0.15)
print('== done ==', flush=True)
