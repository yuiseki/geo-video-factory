"""Download the 1 km mesh population of the censuses 2000, 2005, 2010 and 2015 (e-Stat statistical GIS).

Data (e-Stat 地図で見る統計 統計GIS, 国勢調査 3次メッシュ, total population):
  2015 T000846 (その１ 人口等基本集計, by prefecture, code=01..47)
  2010 T000608, 2005 T000148, 2000 T000146 (男女別人口総数及び世帯総数, by 1st-order mesh, code=NNNN)
  URL: https://www.e-stat.go.jp/gis/statmap-search/data?statsId=<id>&code=<code>&downloadType=2
  The 1st-order meshes are those of the 2020 census rows (a mesh inhabited before but empty in all of
  2020's 1st-order squares would be missed; none is likely).
Method: one request per second; zips kept as served in REPO/tmp/.cache/largest-empty-circle/past/<year>/.
  An HTML answer (no data for that code) is recorded as missing.
Usage:
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    uv run --no-project --with 'duckdb>=1.5.5' python -I trial/06_download_past.py
"""
import time
import urllib.request
from pathlib import Path

import duckdb

REPO = Path('/home/yuiseki/Workspaces/repos/__yuiseki/geo-video-factory')
OUT = REPO / 'tmp/.cache/largest-empty-circle/past'
URL = 'https://www.e-stat.go.jp/gis/statmap-search/data?statsId={sid}&code={code}&downloadType=2'
UA = 'geo-research-client/0.1'


def fetch(url, path):
    if path.exists() or path.with_suffix('.missing').exists():
        return
    time.sleep(1.0)
    req = urllib.request.Request(url, headers={'User-Agent': UA})
    data = urllib.request.urlopen(req, timeout=120).read()
    path.parent.mkdir(parents=True, exist_ok=True)
    if data[:2] == b'PK':
        path.write_bytes(data)
    else:
        path.with_suffix('.missing').write_text('not a zip\n')


def main():
    m1 = sorted({r[0] // 10000 for r in duckdb.connect().execute(
        "select cast(KEY_CODE as bigint) from '/sata_hdd_24tb/hf_data/__published/estat-census-mesh-2020/data/parquet/T001100.parquet'").fetchall()})
    for code in [f'{i:02d}' for i in range(1, 48)]:
        fetch(URL.format(sid='T000846', code=code), OUT / '2015' / f'{code}.zip')
    for year, sid in (('2010', 'T000608'), ('2005', 'T000148'), ('2000', 'T000146')):
        for code in m1:
            fetch(URL.format(sid=sid, code=code), OUT / year / f'{code}.zip')
        print(year, 'done', flush=True)
    print('== done ==')


if __name__ == '__main__':
    main()
