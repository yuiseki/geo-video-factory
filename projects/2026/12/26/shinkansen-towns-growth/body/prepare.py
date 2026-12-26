"""描画に要る下絵とデータを tmp/.cache/towns-growth-render/ に置く (1 回だけ流す)。

  python3 body/prepare.py [relief | photos | data ...]    何も並べなければ全部。geopandas が要る

読む物: projects/_ideas/shinkansen-towns-growth/research/towns.csv、国土数値情報 N02 (鉄道)、市町村の境、地理院タイル。
全国の下絵は loop-railways の物を写す。タイルの取得と陰影は straightest-road の prepare.py を使う。
"""
import csv
import importlib.util
import json
import shutil
import sys
from pathlib import Path

import numpy as np
import shapely
from PIL import Image

ROOT = next(p for p in Path(__file__).resolve().parents if (p / 'AGENTS.md').exists())
OUT, JAPAN = ROOT / 'tmp/.cache/towns-growth-render', ROOT / 'tmp/.cache/loop-railways-render'
IDEAS = ROOT / 'projects/_ideas'
N02 = ROOT / 'tmp/.cache/lost-rail-cities/n02/N02-25_GML/UTF-8'
sys.path.insert(0, str(ROOT / 'projects/2026/12/23/straightest-road/body'))
s = importlib.util.spec_from_file_location('base', ROOT / 'projects/2026/12/23/straightest-road/body/prepare.py')
B = importlib.util.module_from_spec(s)
s.loader.exec_module(B)
B.OUT, B.TILES = OUT, ROOT / 'tmp/.cache/shinkansen-towns-growth/tiles'

RELIEF = {'fukushima': (139.75, 36.95, 140.65, 37.35, 3600, 11, 1500)}
# 駅のまわり。old は 1974〜1978 年の写真、now はいまの写真
SPOTS = {'新白河': 'shirakawa', '三河安城': 'anjo', '東広島': 'higashi', '新尾道': 'onomichi', '新下関': 'shimonoseki', 'くりこま高原': 'kurikoma'}


def stations():
    return {r['station']: r for r in csv.DictReader((IDEAS / 'shinkansen-station-offset/research/distances.csv').open())}


def data():
    import geopandas as gpd
    st = stations()
    F = lambda v: float(v) if v else None
    towns = []
    for r in csv.DictReader((IDEAS / 'shinkansen-towns-growth/research/towns.csv').open()):
        if int(r['opened']) > 2016:
            continue
        q = st[r['station']]
        towns.append({'name': r['name'], 'station': r['station'], 'opened': int(r['opened']), 'x': F(q['x']), 'y': F(q['y']), 'pop0': int(F(r['pop0'])), 'pop1': int(F(r['pop2025'])),
                      'grow': F(r['g_now']), 'gap': F(r['d_now']), 'before': F(r['d_pre10'])})
    rows = json.loads((N02 / 'N02-25_RailroadSection.geojson').read_text())['features']
    line = lambda g, tol: [[round(x, 5), round(y, 5)] for x, y in shapely.simplify(g, tol).coords]
    G = [(shapely.LineString(f['geometry']['coordinates']), f['properties']['N02_002'] == '1') for f in rows]
    box = shapely.box(*RELIEF['fukushima'][:4])
    m = gpd.read_parquet(ROOT / 'tmp/.cache/lost-rail-cities/muni.parquet')
    muni = {}
    for n in ('西郷村', '白河市'):
        g = m[m['name'].str.endswith(n) & (m['pref'] == '福島県')].geometry.union_all().simplify(0.0002)
        muni[n] = [[[round(x, 5), round(y, 5)] for x, y in p.exterior.coords] for p in (g.geoms if g.geom_type == 'MultiPolygon' else [g]) if p.area > 1e-5]
    out = {'towns': towns, 'muni': muni, 'rail': {'shinkansen': [line(g, 0.003) for g, k in G if k], 'fukushima': [line(g, 0.0002) for g, k in G if k and g.intersects(box)],
                                                  'near': [line(g, 0.00002) for g, k in G if k and any(g.distance(shapely.Point(float(st[n]['x']), float(st[n]['y']))) < 0.03 for n in SPOTS)]},
           'spots': {n: [float(st[n]['x']), float(st[n]['y'])] for n in SPOTS}}
    (OUT / 'data.json').write_text(json.dumps(out, ensure_ascii=False))
    up, vs = sum(t['pop1'] > t['pop0'] for t in towns), [t for t in towns if t['gap'] is not None]
    print(len(towns), up, len(vs), sum(t['gap'] > 0 for t in vs), {k: len(v) for k, v in muni.items()}, {k: len(v) for k, v in out['rail'].items()})


def photos():
    st = stations()
    keep = B.mosaic
    for n, key in SPOTS.items():
        for kind, tag in (('gazo1', 'old'), ('seamlessphoto', 'now')):
            B.LAYERS.clear()
            B.mosaic = lambda _, *a, kind=kind: keep(kind, *a)
            name = f'{key}-{tag}'
            if (OUT / f'{name}.layer.json').exists():
                continue
            B.photo(name, 16, float(st[n]['y']), float(st[n]['x']), 10, 8)
            # 昔の写真は撮った日ごとに色が違うので、昔も今も、色を抜いて明るさをそろえる
            v = B.LAYERS[name]
            g = B.tone.even(np.asarray(Image.open(OUT / v['file']).convert('RGB')), spread=0.16)
            B.save(name, g, v['west'], v['north'], v['k'], q=90)
            (OUT / f'{key}-{tag}.layer.json').write_text(json.dumps(B.LAYERS))


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    want = set(sys.argv[1:]) or {'relief', 'photos', 'data'}
    if 'data' in want:
        data()
    if 'photos' in want:
        photos()
    if 'relief' in want:
        for n, v in RELIEF.items():
            B.LAYERS.clear()
            B.relief(n, *v, False)
            (OUT / f'{n}.layer.json').write_text(json.dumps(B.LAYERS))
        shutil.copy(JAPAN / 'japan.png', OUT / 'japan.png')
        (OUT / 'japan.layer.json').write_text(json.dumps({'japan': json.loads((JAPAN / 'layers.json').read_text())['japan']}))
