"""Every mineral deposit point of GSJ's 「国内の鉱床・鉱徴地に関する位置データ集」, one Linked Data page at a time.

The bulk download and the SPARQL endpoint were down for maintenance (2026-12-15), but each locality is served
as JSON at https://gbank.gsj.jp/ld/resource/mine/locality/<id>.json (ids 1 to about 13,500). One request a
second; each answer is cached, so the run can be stopped and restarted.

Output: <cache_dir>/<id>.json (raw, or an empty file for an id with no record) and, at the end,
<cache_dir>/localities.csv with id, mine_name, mineral, mineral_j, mineral_id, legend_name, work_status,
map_name, map_pub_year, longitude, latitude.

Usage: python fetch_gsj_mines.py <cache_dir> [last_id]
Licence of the data: 政府標準利用規約 (第 2.0 版) compatible, credit 産総研地質調査総合センター.
"""
import csv
import json
import sys
import time
import urllib.request
from pathlib import Path

URL = 'https://gbank.gsj.jp/ld/resource/mine/locality/{}.json'
FIELDS = ['mine_locality_id', 'mine_name', 'mineral', 'mineral_j', 'mineral_id', 'legend_name', 'work_status',
          'map_name', 'map_pub_year', 'longitude', 'latitude']


def main(cache, last=13600):
    cache = Path(cache)
    cache.mkdir(parents=True, exist_ok=True)
    for i in range(1, int(last) + 1):
        p = cache / f'{i}.json'
        if p.exists():
            continue
        body = b''
        for t in range(3):
            try:
                with urllib.request.urlopen(urllib.request.Request(URL.format(i), headers={'User-Agent': 'geo-video-factory research'}), timeout=30) as r:
                    body = r.read()
                break
            except Exception:
                time.sleep(5 * (t + 1))
        try:
            json.loads(body)
        except Exception:
            body = b''
        p.write_bytes(body)
        time.sleep(1)
        if i % 500 == 0:
            print(i, flush=True)
    rows = []
    for p in sorted(cache.glob('*.json'), key=lambda x: int(x.stem)):
        if p.stat().st_size:
            d = json.loads(p.read_bytes())
            rows.append([d.get(k) for k in FIELDS])
    with open(cache / 'localities.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(FIELDS)
        w.writerows(rows)
    print(f'{len(rows)} localities', flush=True)
    print('== done ==', flush=True)


if __name__ == '__main__':
    main(*sys.argv[1:3])
