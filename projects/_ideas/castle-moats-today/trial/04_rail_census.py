"""1873 年の存城、廃城の表にある「城」を全部調べ、中心に近い地上の線路を探す。

使い方 (上限の中で): python3 04_rail_census.py <planet_osm_line.parquet のあるフォルダ>
入力: Wikipedia 日本語版「全国城郭存廃ノ処分並兵営地等撰定方」の表と、各記事の座標 (CC BY-SA、事実だけを使う)
      OSM の線路 (今ある線、廃線の両方。ODbL)
出力: tmp/.cache/castle-moats-today/castles1873.csv (国、城、区分、座標、いちばん近い線路の名前と距離)
"""
import csv
import json
import math
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

import duckdb
import shapely

CACHE = Path(__file__).resolve().parents[4] / 'tmp/.cache/castle-moats-today'
R = 6378137


def api(**k):
    k.update(format='json', formatversion=2)
    r = urllib.request.Request('https://ja.wikipedia.org/w/api.php?' + urllib.parse.urlencode(k),
                               headers={'User-Agent': 'castle-moat-research/0.1'})
    time.sleep(0.5)
    return json.load(urllib.request.urlopen(r, timeout=40))


t = api(action='parse', page='全国城郭存廃ノ処分並兵営地等撰定方', prop='wikitext')['parse']['wikitext']
t = t[t.index('==存城廃城の処分リスト=='):t.index('== 記載されていない城郭')]
found = {}
for row in t.split('\n|-')[2:]:
    cells = re.split(r'\n\|', row)
    if len(cells) < 5:
        continue
    prov = re.sub(r'.*\||\]|\[', '', cells[1].split('|')[-1]).strip()
    for kind, cell in (('存城', cells[3]), ('廃城', cells[4])):
        for a, b in re.findall(r'\[\[([^\]|]+)(?:\|([^\]]+))?\]\]', cell):
            n = b or a
            if n.endswith('城'):
                found[a.split('#')[0]] = [prov, n, kind]
titles = list(found)
pos = {}
for i in range(0, len(titles), 40):
    q = api(action='query', prop='coordinates', titles='|'.join(titles[i:i + 40]), redirects=1, colimit=500)['query']
    back = {}
    for m in q.get('normalized', []) + q.get('redirects', []):
        back[m['to']] = back.get(m['from'], m['from'])
    for p in q['pages']:
        if p.get('coordinates'):
            pos[back.get(p['title'], p['title'])] = (p['coordinates'][0]['lat'], p['coordinates'][0]['lon'])
print('城', len(found), '存城', sum(v[2] == '存城' for v in found.values()), '座標あり', len(pos),
      'なし', [t for t in titles if t not in pos])
con = duckdb.connect()
con.execute("set memory_limit='3GB'; set threads=3")
con.execute('create table b(t varchar, x0 double, y0 double, x1 double, y1 double)')
xy = {}
for n, (la, lo) in pos.items():
    x, y = R * math.radians(lo), R * math.asinh(math.tan(math.radians(la)))
    h = 1500 / math.cos(math.radians(la))
    xy[n] = (x, y, la)
    con.execute('insert into b values (?,?,?,?,?)', [n, x - h, y - h, x + h, y + h])
rows = con.execute(f"""select b.t, p.name, p.railway, p.tunnel, p.way from '{sys.argv[1]}/planet_osm_line.parquet' p, b
  where p.railway in ('rail','light_rail','tram','monorail','narrow_gauge','abandoned','disused','razed')
  and p.bbox.xmax>b.x0 and p.bbox.xmin<b.x1 and p.bbox.ymax>b.y0 and p.bbox.ymin<b.y1""").fetchall()
near = {}
for n, name, kind, tun, way in rows:
    x, y, la = xy[n]
    d = shapely.distance(shapely.Point(x, y), shapely.from_wkb(way)) * math.cos(math.radians(la))
    key = ('旧' if kind in ('abandoned', 'disused', 'razed') else '') + (name or '名なし') + ('(地下)' if tun == 'yes' else '')
    near.setdefault(n, {})
    near[n][key] = min(d, near[n].get(key, 1e9))
out = []
for n, (prov, disp, kind) in found.items():
    s = sorted(near.get(n, {}).items(), key=lambda a: a[1])
    out.append([prov, disp, kind, *(pos.get(n) or ('', '')), round(s[0][1]) if s else '',
                ' / '.join(f'{a} {b:.0f}' for a, b in s[:5])])
out.sort(key=lambda r: (r[5] == '', r[5] or 0))
with open(CACHE / 'castles1873.csv', 'w', newline='') as f:
    csv.writer(f).writerows([['国', '城', '区分', '緯度', '経度', '線路までm', '近い線路'], *out])
for r in out:
    if r[5] != '' and r[5] <= 500:
        print(*r[:3], r[5], r[6][:150])
