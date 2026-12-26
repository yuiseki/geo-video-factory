"""描画に要る下絵とデータを tmp/.cache/loop-railways-render/ に置く (母艦で 1 回だけ流す)。

  CENSUS_DIR=<250 m メッシュの T001142.parquet があるフォルダ> python3 body/prepare.py            全部
  python3 body/prepare.py photos     名前を並べると、その部分だけ (relief、photos、data)

読む物: tmp/.cache/loop-railways/ (trial/01〜03 の結果)、国土数値情報 N02 (鉄道) と N05 (鉄道時系列)、
        地理院タイル (標高 dem_png、空中写真 seamlessphoto)。OSM の公開サーバーは呼ばない。
タイルの取得と陰影は、straightest-road の prepare.py の関数をそのまま使う。
"""
import importlib.util
import json
import sys
from pathlib import Path

import shapely

ROOT = next(p for p in Path(__file__).resolve().parents if (p / 'AGENTS.md').exists())
SRC, OUT = ROOT / 'tmp/.cache/loop-railways', ROOT / 'tmp/.cache/loop-railways-render'
N05 = ROOT / 'tmp/.cache/seeds-triage/2026-12-23-stage2/work-t2/dl/n05/UTF-8/N05-23_RailroadSection2.geojson'


def load(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


B = load('base', ROOT / 'projects/2026/12/23/straightest-road/body/prepare.py')
B.OUT, B.TILES = OUT, SRC / 'tiles'

# 名前: (西, 南, 東, 北, 幅の画素, 標高タイルのズーム, 明るさが頭打ちになる標高, 道を描くか)
RELIEF = {
    'japan': (128.0, 30.2, 147.0, 45.9, 4000, 7, 2200, False),
    'tokyo': (139.40, 35.46, 140.04, 35.88, 4200, 11, 300, True),
    'nagoya': (136.70, 35.03, 137.14, 35.29, 3800, 11, 300, True),
    'osaka': (135.33, 34.58, 135.67, 34.78, 3600, 11, 300, True),
    'yokohama': (139.36, 35.33, 139.84, 35.62, 3800, 11, 300, True),
    'kyoto': (135.63, 34.94, 135.89, 35.10, 3400, 12, 700, True),
    'hakodate': (140.40, 41.90, 141.05, 42.24, 3400, 11, 1100, False),
}
# 名前: (ズーム, 緯度, 経度, 横のタイル数, 縦のタイル数)
PHOTO = {
    'sapporo': (15, 43.0445, 141.344, 14, 8), 'hiroshima': (15, 34.3845, 132.465, 12, 7), 'matsuyama': (15, 33.8465, 132.7635, 12, 7),
    'maihama': (16, 35.6295, 139.883, 12, 8), 'port': (15, 34.6735, 135.211, 12, 8), 'toyama': (16, 36.6945, 137.2125, 12, 8),
    'yukari': (16, 35.736, 140.1515, 12, 8), 'okayama': (16, 34.6605, 133.9305, 12, 8), 'kobe': (14, 34.677, 135.171, 12, 7),
    'sannomiya': (17, 34.6925, 135.1945, 12, 8), 'castle': (15, 35.176, 136.904, 12, 7),
}


def relief(n):
    B.LAYERS.clear()
    w, s, e, no, px, z, high, roads = RELIEF[n]
    B.relief(n, w, s, e, no, px, z, high, roads)
    return dict(B.LAYERS)


def photo(n):
    B.LAYERS.clear()
    B.photo(n, *PHOTO[n])
    return dict(B.LAYERS)


def data():
    import geopandas as gpd
    M = load('measure', ROOT / 'projects/2026/12/26/loop-railways/trial/01_measure.py')
    s = gpd.read_file(M.N02 / 'N02-25_RailroadSection.geojson')
    st = gpd.read_file(M.N02 / 'N02-25_Station.geojson')
    R = lambda g, tol: [[round(x, 5), round(y, 5)] for x, y in shapely.simplify(g, tol).coords]
    out = {'loops': {}, 'rail': {}, 'stations': {}, 'meijo': [], 'density': {}}
    meta = {r['name']: r for r in json.loads((SRC / 'loops.json').read_text())}
    for f in json.loads((SRC / 'loops.geojson').read_text())['features']:
        n = f['properties']['name']
        out['loops'][n] = dict(ring=f['geometry']['coordinates'][0], km=meta[n]['official_km'] or meta[n]['measured_km'], center=meta[n]['center'], names=meta[n]['station_names'])
    out['plans'] = json.loads((SRC / 'plans.json').read_text())
    for n, b in {k: v[:4] for k, v in RELIEF.items()}.items():
        q = s[s.intersects(shapely.box(*b))]
        tol = 0.004 if n == 'japan' else 0.00003
        out['rail'][n] = [R(g, tol) for g in q.geometry]
    line = lambda co, ln: [R(g, 0.00001) for a, b, g in zip(s.N02_004, s.N02_003, s.geometry) if a.startswith(co) and ln in b]
    out['lines'] = {k: line(*v) for k, v in {
        'hakodate': ('北海道旅客', '函館線'), 'chuo': ('東日本旅客', '中央線'), 'nagasaki': ('九州旅客', '長崎線'), 'green': ('横浜市', '4号線'), 'oedo': ('東京都', '大江戸線'),
        'yamate': ('神戸市', '山手'), 'kaigan': ('神戸市', '海岸'), 'okaden': ('岡山電気', ''), 'port': ('神戸新交通', 'ポート'), 'yukari': ('山万', ''),
        'toyama': ('富山地方', ''), 'matsuyama': ('伊予鉄道', '花園線')}.items()}
    pick = {'山手線': ('東日本旅客', ''), '名城線': ('名古屋市', ''), '大阪環状線': ('西日本旅客', ''), '大江戸線の輪': ('東京都', '大江戸'), '神戸': ('神戸市', ''),
            '札幌市電': ('一般社団法人札幌', ''), '富山 環状線': ('富山地方', ''), '岡山': ('岡山電気', '')}
    for k, (co, ln) in pick.items():
        got = {}
        for a, b, c, g in zip(st.N02_004, st.N02_003, st.N02_005, st.geometry):
            if a.startswith(co) and ln in b:
                p = g.interpolate(.5, normalized=True)
                got.setdefault(f'{c}|{b}' if k == '神戸' else c, [round(p.x, 5), round(p.y, 5)])
        if k in out['loops']:
            got = {n: q for n, q in got.items() if n in out['loops'][k]['names']}
        out['stations'][k] = got
    # 名城線の、年ごとの開業区間: その年の線路から、前の年までの線路を引いた残り
    t = gpd.read_file(N05)
    t = t[(t.N05_003 == '名古屋市') & t.N05_002.isin(['2号線名城線', '4号線名城線', '2号線名港線'])]
    ring = shapely.LineString(out['loops']['名城線']['ring'])
    done = None
    for y in (1965, 1967, 1971, 1974, 2000, 2003, 2004):
        now = shapely.union_all([g for g, a, b in zip(t.geometry, t.N05_005b, t.N05_005e) if int(a) <= y <= int(b)])
        near = shapely.union_all([p for p in shapely.get_parts(shapely.intersection(now, shapely.buffer(ring, 0.0009)))])
        new = near if done is None else shapely.difference(near, shapely.buffer(done, 0.0004))
        done = near if done is None else shapely.union(done, near)
        parts = [R(p, 0.00002) for p in shapely.get_parts(shapely.line_merge(shapely.union_all(shapely.get_parts(new)))) if p.geom_type == 'LineString' and p.length > 0.0008]
        out['meijo'].append([y, parts, round(M.G.geometry_length(shapely.MultiLineString(parts)) / 1000, 1)])
        print('名城線', y, len(parts), out['meijo'][-1][2], 'km')
    # 輪の外側 2 km の帯、大江戸線の道順 (光が丘 → 都庁前 → 六本木まわり → 都庁前)、地方の輪
    import networkx as nx
    from pyproj import Transformer
    from shapely.ops import transform
    for n in ('山手線', '名城線', '大阪環状線'):
        cx, cy = out['loops'][n]['center']
        T = Transformer.from_crs('EPSG:6668', f'+proj=laea +lat_0={cy} +lon_0={cx} +ellps=GRS80', always_xy=True)
        q = transform(T.transform, shapely.Polygon(out['loops'][n]['ring'])).buffer(0).buffer(2000)
        out['loops'][n]['band2'] = R(transform(lambda x, y: T.transform(x, y, direction='INVERSE'), q).exterior, 0.0001)
    g = M.graph([shapely.LineString(q) for q in out['lines']['oedo']])
    P = {c: ge.interpolate(.5, normalized=True).coords[0] for b, c, ge in zip(st.N02_003, st.N02_005, st.geometry) if '大江戸' in b}
    near = lambda n: min(g.nodes, key=lambda v: M.gd(v, P[n]))
    r = out['loops']['大江戸線の輪']['ring']
    r = r[:-1] if r[0] == r[-1] else r
    side = {tuple(round(v, 5) for v in q) for q in r}
    q = nx.shortest_path(g, near('光が丘'), near('六本木'), weight='w')
    i = next(k for k, v in enumerate(q) if v in side)
    j = min(range(len(r)), key=lambda k: M.gd(r[k], q[i]))
    turn = [r[(j + k) % len(r)] for k in range(len(r) + 1)]
    at = lambda n: min(range(len(turn)), key=lambda k: M.gd(turn[k], P[n]))
    turn = turn if at('六本木') < at('飯田橋') else turn[::-1]
    path = list(q[:i]) + turn
    out['oedo_path'] = [list(q) for q in path]
    print('大江戸線', round(M.G.line_length(*zip(*path)) / 1000, 1), 'km')
    for k, b in {'hakodate': (140.4, 41.95, 140.95, 42.2), 'chuo': (137.9, 35.9, 138.12, 36.15), 'nagasaki': (129.8, 32.7, 130.1, 32.9)}.items():
        co, ln = {'hakodate': ('北海道旅客', '函館線'), 'chuo': ('東日本旅客', '中央線'), 'nagasaki': ('九州旅客', '長崎線')}[k]
        q = s[s.N02_004.str.startswith(co) & s.N02_003.str.contains(ln) & s.intersects(shapely.box(*b))]
        c, L = M.largest_cycle(M.graph(q.geometry))
        out['loops'][k] = dict(ring=[list(v) for v in c], km=round(L / 1000, 1))
        print(k, out['loops'][k]['km'])
    # 人口のマス目 (1 km2 あたり)
    c = M.census()
    for n in ('tokyo', 'nagoya', 'osaka'):
        w, so, e, no = RELIEF[n][:4]
        q = c[c.x.between(w, e) & c.y.between(so, no) & (c['pop'] > 0)]
        out['density'][n] = [[round(x, 5), round(y, 5), int(v)] for x, y, v in zip(q.x, q.y, q['pop'])]
        print('マス目', n, len(q))
    (OUT / 'data.json').write_text(json.dumps(out, ensure_ascii=False))


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    want = set(sys.argv[1:]) or {'relief', 'photos', 'data'}
    p = OUT / 'layers.json'
    L = json.loads(p.read_text()) if p.exists() else {}
    if 'relief' in want or want & set(RELIEF):
        for n in RELIEF:
            if 'relief' in want or n in want:
                L.update(relief(n))
    if 'photos' in want or want & set(PHOTO):
        for n in PHOTO:
            if 'photos' in want or n in want:
                L.update(photo(n))
    old = json.loads(p.read_text()) if p.exists() else {}
    if want != {'data'}:
        p.write_text(json.dumps({**old, **L}, ensure_ascii=False, indent=1))
    if 'data' in want:
        data()
