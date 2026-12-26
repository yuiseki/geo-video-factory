"""描画に要る下絵とデータを tmp/.cache/muroto-render/ に置く (1 回だけ流す)。

  python3 body/prepare.py [relief | photos | data | 下絵の名前 ...]    何も並べなければ全部

読む物: tmp/.cache/muroto-missing-railway/ (trial の結果)、国土数値情報 N02 (鉄道)、地理院タイル (標高、空中写真)。
OSM の公開サーバーは呼ばない。タイルの取得と陰影は straightest-road の prepare.py を使う。全国の下絵は loop-railways の物を写す。
"""
import importlib.util
import json
import shutil
import sys
from pathlib import Path

import numpy as np
import shapely

ROOT = next(p for p in Path(__file__).resolve().parents if (p / 'AGENTS.md').exists())
SRC, OUT = ROOT / 'tmp/.cache/muroto-missing-railway', ROOT / 'tmp/.cache/muroto-render'
JAPAN = ROOT / 'tmp/.cache/loop-railways-render'
N02 = ROOT / 'tmp/.cache/lost-rail-cities/n02/N02-25_GML/UTF-8'
sys.path.insert(0, str(ROOT / 'projects/2026/12/23/straightest-road/body'))
s = importlib.util.spec_from_file_location('base', ROOT / 'projects/2026/12/23/straightest-road/body/prepare.py')
B = importlib.util.module_from_spec(s)
s.loader.exec_module(B)
B.OUT, B.TILES = OUT, SRC / 'tiles'

# 名前: (西, 南, 東, 北, 幅の画素, 標高タイルのズーム, 明るさが頭打ちになる標高)
RELIEF = {'shikoku': (131.9, 32.5, 135.5, 34.6, 4000, 9, 1500), 'cape': (133.35, 33.12, 134.95, 33.85, 4200, 10, 900),
          'wide': (130.2, 32.3, 135.6, 34.75, 4000, 9, 1500),  # サムネイル用
          'asa': (134.10, 33.46, 134.58, 33.68, 3600, 13, 500)}
# 名前: (ズーム, 緯度, 経度, 横のタイル数, 縦のタイル数)
PHOTO = {'kannoura': (17, 33.5468, 134.2877, 10, 7), 'tunnel': (17, 33.5945, 134.3530, 10, 7), 'muroto': (15, 33.262, 134.170, 10, 7),
         'nahari': (16, 33.4245, 134.0190, 10, 7), 'yanase': (14, 33.590, 134.105, 10, 7), 'coast': (15, 33.42, 134.215, 10, 7),
         'kannoura18': (18, 33.5471, 134.2884, 9, 6), 'tunnel18': (18, 33.5945, 134.3524, 9, 6)}
COLOUR = ('kannoura18', 'tunnel18')  # 1 回の撮影に収まる近い写真は、色を残す
PAIRS = [('三厩', '津軽', '津軽中里', '津軽'), ('左沢', '左沢', '荒砥', 'フラワー'), ('茂木', '真岡', '烏山', '烏山'), ('上総亀山', '久留里', '上総中野', 'いすみ'),
         ('修善寺', '駿豆', '伊豆急下田', '伊豆'), ('九頭竜湖', '越美北', '北濃', '越美南'), ('甲浦', '阿佐', '奈半利', '阿佐'), ('宇和島', '', '宿毛', '宿毛')]


def even(n, spread):
    """つぎはぎの写真を、色を抜いて 1 枚にそろえる。海は写真を使わず 1 色で塗る (straightest-road の tone.py と同じ考え)。"""
    import cv2
    from PIL import Image
    v = B.LAYERS[n]
    a = np.asarray(Image.open(OUT / v['file']).convert('RGB'))
    land = B.coast_mask(v['west'], v['north'], v['k'], v['w'], v['h'])
    # 海岸線のデータは写真より粗いので、少し外まで残して、なだらかに海の色へ変える
    r = max(3, int(0.00045 * v['k']))
    land = cv2.dilate(land, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1)))
    m = cv2.GaussianBlur(land, (0, 0), r / 2).astype('f4')[..., None] / 255
    seen = (a.max(2) > 8).astype('f4')[..., None]
    fill = np.where(land[..., None] > 0, a, np.median(a[land > 0], 0)).astype('u1')  # 海の明るさが、陸のならしに響かないように
    g = B.tone.even(fill, spread=spread).astype('f4') * m * seen + np.array(B.SEA, 'f4') * (1 - m * seen)
    B.save(n, g.round().astype('u1'), v['west'], v['north'], v['k'], q=90)


def data():
    L = json.loads((SRC / 'lines.json').read_text())
    M = json.loads((SRC / 'model.json').read_text())
    P = lambda v: [[round(q[0], 6), round(q[1], 6)] for q in v]
    out = {'lines': {k: P(v) for k, v in L.items() if k != 'stations'}, 'stations': {**L['stations'], **M['stops']}, 'routes': {k: P(v) for k, v in M['routes'].items()}}
    rows = json.loads((N02 / 'N02-25_RailroadSection.geojson').read_text())['features']
    R = lambda g, tol: [[round(x, 5), round(y, 5)] for x, y in shapely.simplify(g, tol).coords]
    G = [shapely.LineString(f['geometry']['coordinates']) for f in rows]
    box = shapely.box(*RELIEF['shikoku'][:4])
    out['rail'] = {'japan': [R(g, 0.004) for g in G], 'shikoku': [R(g, 0.0002) for g in G if g.intersects(box)]}
    # サムネイル用: 四国を海沿いに回る線路。土讃線は高知から西の海沿いだけ
    coast = ('予讃線', '高徳線', '牟岐線', '阿佐東線', '阿佐線', '中村線', '宿毛線', '土讃線')
    out['ring'] = [R(g, 0.0005) for f, g in zip(rows, G) if f['properties']['N02_003'] in coast and g.intersects(box)
                   and (f['properties']['N02_003'] != '土讃線' or g.bounds[3] < 33.62)]
    S = [(f['properties']['N02_005'], f['properties']['N02_003'], f['geometry']['coordinates']) for f in json.loads((N02 / 'N02-25_Station.geojson').read_text())['features']]
    at = lambda n, l: next(g[len(g) // 2] for a, b, g in S if a == n and l in b)
    out['pairs'] = [[a, at(a, la), b, at(b, lb)] for a, la, b, lb in PAIRS]
    # 消えた鉄道の跡、海部と甲浦の間のトンネル (手元の OSM の抜き出し)、市と町の形、山手線の輪
    old = {'aki': [], 'forest': []}
    tun = []
    for l in (SRC / 'osm/net.geojsonl').open():
        if '"railway"' not in l:
            continue
        f = json.loads(l)
        q, c = f['properties'], f['geometry']['coordinates']
        kind, name = q.get('railway'), q.get('name') or ''
        x, y = c[len(c) // 2]
        if kind in ('abandoned', 'razed', 'disused'):
            if name in ('安芸線', '高知安芸自転車道線'):
                old['aki'].append(P(c))
            elif not name and 133.95 < x < 134.30 and 33.40 < y < 33.75:
                old['forest'].append(P(c))
        elif kind == 'rail' and q.get('tunnel') and '阿佐東線' in name and y < 33.5937:
            tun.append(P(c))
    out['old'], out['tunnels'] = old, tun
    out['muni'] = json.loads((SRC / 'muni.json').read_text())
    out['yamanote'] = json.loads((JAPAN / 'data.json').read_text())['loops']['山手線']['ring']
    print({k: [len(v), sorted((q[0] for q in v), key=lambda z: z[1])[-3:]] for k, v in old.items()}, len(tun), str(out['muni'])[:120])
    (OUT / 'data.json').write_text(json.dumps(out, ensure_ascii=False))
    print({k: len(v) for k, v in out.items()}, [(a, b) for a, _, b, _ in out['pairs']])


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    want = set(sys.argv[1:]) or {'relief', 'photos', 'data'}
    if 'data' in want:
        data()
    for table, group, draw in ((RELIEF, 'relief', lambda n, v: B.relief(n, *v, False)), (PHOTO, 'photos', lambda n, v: B.photo(n, *v))):
        for n, v in table.items():
            if group in want or n in want:
                B.LAYERS.clear()
                draw(n, v)
                if table is PHOTO and n not in COLOUR:
                    even(n, 0.14)
                (OUT / f'{n}.layer.json').write_text(json.dumps(B.LAYERS))  # 1 枚ずつ別のファイルなので、並べて流せる
    if 'relief' in want:
        shutil.copy(JAPAN / 'japan.png', OUT / 'japan.png')
        (OUT / 'japan.layer.json').write_text(json.dumps({'japan': json.loads((JAPAN / 'layers.json').read_text())['japan']}))
