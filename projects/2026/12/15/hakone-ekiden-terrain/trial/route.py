"""Rebuild the Hakone Ekiden course (outbound, legs 1-5, plus leg 10 via Nihonbashi) on OSM roads.

データ: REPO/tmp/.cache/hakone-ekiden-terrain/roads.parquet (extract_roads.py が OSM 2026-08-31 から作る)
方法: 一般道 (motorway と自動車専用道と有料道路を除く) をグラフにし、道路の種別で重みを付け
      (trunk/primary 1.0, secondary 1.5, tertiary 2.5, その他 6.0)、waypoints.json の通過点を順に
      最短経路でつなぐ。通過点は trunk/primary/secondary の最寄りの節点へ寄せる。
      区間 (leg) ごとの距離を、公式の区間距離 (waypoints.json の official_km) と並べて出す。
      各点に「橋の上か」(OSM bridge=yes) を持たせ、標高の補間に使う。
出力: REPO/tmp/.cache/hakone-ekiden-terrain/course.parquet (leg, seq, lon, lat, cum_m, bridge)
      と course.geojson
使い方: systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
        uv run --no-project --with networkx --with shapely --with numpy --with pyarrow python -I route.py
"""
import json, math
from pathlib import Path
import numpy as np, networkx as nx, pyarrow.parquet as pq, pyarrow as pa
from shapely import wkb

HERE = Path(__file__).resolve().parent
CACHE = next(p for p in HERE.parents if (p / 'AGENTS.md').exists()) / 'tmp/.cache/hakone-ekiden-terrain'
W = {'trunk': 1.0, 'primary': 1.0, 'trunk_link': 1.2, 'primary_link': 1.2, 'secondary': 1.5, 'secondary_link': 1.6,
     'tertiary': 2.5, 'tertiary_link': 2.5}
import os
DEBUG_REFS = set(filter(None, os.environ.get('DEBUG_REFS', '').split(',')))
MAIN = {'trunk', 'primary', 'secondary'}


def hav(a, b):
    lon1, lat1 = map(math.radians, a); lon2, lat2 = map(math.radians, b)
    h = math.sin((lat2 - lat1) / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2
    return 2 * 6371008.8 * math.asin(math.sqrt(h))


def build_graph():
    t = pq.read_table(CACHE / 'roads.parquet').to_pylist()
    g = nx.Graph(); main_nodes = set()
    for r in t:
        hw = r['highway']
        if hw.startswith('motorway') or r['motorroad'] or (r['toll'] or 'no') != 'no':
            continue
        geom = wkb.loads(r['geom'])
        lines = [geom] if geom.geom_type == 'LineString' else list(getattr(geom, 'geoms', []))
        br = (r['bridge'] or 'no') not in ('no',)
        tu = (r['tunnel'] or 'no') not in ('no',)
        for ln in lines:
            cs = [(round(x, 7), round(y, 7)) for x, y in ln.coords]
            for a, b in zip(cs, cs[1:]):
                d = hav(a, b)
                w = d * W.get(hw, 6.0)
                if not g.has_edge(a, b) or g[a][b]['w'] > w:
                    g.add_edge(a, b, w=w, d=d, bridge=br, tunnel=tu, name=r['name'], ref=r['ref'], hw=hw)
                if hw in MAIN:
                    main_nodes.update((a, b))
    return g, main_nodes


def main():
    cfg = json.loads((HERE / 'waypoints.json').read_text())
    g, main_nodes = build_graph()
    mn = np.array(list(main_nodes)); mlist = list(main_nodes)
    def snap(p):
        d = (mn[:, 0] - p[0]) ** 2 * math.cos(math.radians(p[1])) ** 2 + (mn[:, 1] - p[1]) ** 2
        return mlist[int(d.argmin())]
    rows = []; feats = []
    for leg in cfg['legs']:
        pts = [snap(tuple(p['lonlat'])) for p in leg['points']]
        path = [pts[0]]
        marks = [(leg['points'][0]['name'], 0)]
        for k, (a, b) in enumerate(zip(pts, pts[1:])):
            path += nx.shortest_path(g, a, b, weight='w')[1:]
            marks.append((leg['points'][k + 1]['name'], len(path) - 1))
        cum = 0.0; refs = {}
        for i, p in enumerate(path):
            if i:
                e = g[path[i - 1]][p]; cum += e['d']
                refs[e['ref'] or e['name'] or '?'] = refs.get(e['ref'] or e['name'] or '?', 0) + e['d']
                br = e['bridge'] or e['tunnel']
                if e['ref'] in DEBUG_REFS:
                    print('   debug', leg['leg'], e['ref'], e['name'], e['hw'], round(cum), p)
            else:
                br = False
            rows.append({'leg': leg['leg'], 'seq': i, 'lon': p[0], 'lat': p[1], 'cum_m': cum, 'bridge': br})
        cums = [r['cum_m'] for r in rows if r['leg'] == leg['leg']]
        print('   ' + ' / '.join(f'{n} {cums[i]/1000:.2f}' for n, i in marks))
        top = sorted(refs.items(), key=lambda kv: -kv[1])[:5]
        print(f"leg {leg['leg']:>3}: {cum/1000:6.2f} km (official {leg['official_km']}) diff {cum/1000-leg['official_km']:+.2f}  roads: " +
              ', '.join(f'{k} {v/1000:.1f}' for k, v in top))
        feats.append({'type': 'Feature', 'properties': {'leg': leg['leg'], 'km': round(cum / 1000, 3)},
                      'geometry': {'type': 'LineString', 'coordinates': path}})
    pq.write_table(pa.Table.from_pylist(rows), CACHE / 'course.parquet')
    (CACHE / 'course.geojson').write_text(json.dumps({'type': 'FeatureCollection', 'features': feats}))


if __name__ == '__main__':
    main()
