"""One representative scene per chapter of scripts/script.md, to check the basic layout before the chapters are built.

    python scenes/make_scenes.py <project dir> <out json>   # in the directory holding chocho.duckdb

Each chapter is a 4-second shot with everything on screen by 3.5 s; the renderer's --stills writes that frame:

    node packages/renderer/dist/src/render.js <project>/scenes/shots.json --project <project> \
        --out <project>/out/scenes --from 3.5 --stills 4

then copy out/scenes/frames/* to scenes/candidates/chNN.jpg (the place to look; git keeps neither).
No narration. The numbers come from the same tables and results/*.csv as the opening (trial/make_opening_shot.py).
"""
import csv, json, os, sys
import duckdb

PROJ, OUT = sys.argv[1:3]
c = duckdb.connect('chocho.duckdb', read_only=True)
c.sql("load spatial; set geometry_always_xy=true")
COL = {'familymart': '#139a48', 'seven': '#f0662a', 'lawson': '#2a6fd6', 'other': '#8b949e', 'tie': '#8b949e'}
ACCENT = '#ffee54'
rows = lambda p: list(csv.DictReader(open(os.path.join(PROJ, 'results', p), encoding='utf-8')))
to4326 = lambda g: f"ST_Transform({g},'EPSG:6677','EPSG:4326')"
in6677 = lambda x, y: f"ST_Transform(ST_Point({x},{y}),'EPSG:4326','EPSG:6677')"
pt = lambda x, y: [round(x, 6), round(y, 6)]
ALL = [0, 1]


def ring(geojson):
    g = json.loads(geojson)
    if g['type'] == 'MultiPolygon':
        g = {'type': 'Polygon', 'coordinates': max(g['coordinates'], key=lambda p: len(p[0]))}
    return [pt(x, y) for x, y in g['coordinates'][0]]


def dot(x, y, color, r=9, outline='#ffffff'):
    gj = c.sql(f"select ST_AsGeoJSON({to4326(f'ST_Buffer({in6677(x, y)},{r},6)')})").fetchall()[0][0]
    return {'type': 'polygon', 'coords': ring(gj), 'fill': color, 'fillOpacity': 1, 'outline': outline, 'width': 3, 'show': ALL}


def reach(key, r=9):
    """The walking 5-minute reach of a cell and the stores in it, as overlays; and the count by chain."""
    gj, x, y = c.sql(f"select ST_AsGeoJSON({to4326('g')}), lon, lat from iso where key='{key}'").fetchall()[0]
    st = c.sql(f"""select s.chain, ST_X({to4326('s.g')}), ST_Y({to4326('s.g')}) from st5 s, iso i
      where i.key='{key}' and ST_Contains(i.g, s.g) order by ST_Y(s.g) desc""").fetchall()
    ov = [{'type': 'polygon', 'coords': ring(gj), 'fill': '#ffffff', 'fillOpacity': 0.14, 'outline': '#ffffff', 'width': 4, 'show': ALL}]
    ov += [dot(sx, sy, COL.get(ch, COL['other']), r) for ch, sx, sy in st]
    n = {}
    for ch, _, _ in st: n[ch] = n.get(ch, 0) + 1
    return ov, (x, y), n


def panel(src, caption, credit, x, y, w, h):
    return {'type': 'panel', 'src': src, 'caption': caption, 'credit': credit, 'screen': [x, y], 'width': w, 'height': h, 'motion': 'still', 'show': ALL}


def legend(x=200, y=330, chains=('seven', 'familymart', 'lawson')):
    name = {'seven': 'セブン-イレブン', 'familymart': 'ファミリーマート', 'lawson': 'ローソン', 'tie': '同数'}
    return [{'type': 'label', 'screen': [x, y + 64 * i], 'text': name[ch], 'style': 'tag', 'color': COL[ch], 'show': ALL} for i, ch in enumerate(chains)]


TOKYO = {'center': [139.735, 35.69], 'zoom': 10.35, 'pitch': 0, 'bearing': 0}
RAISED = {'center': [139.725, 35.70], 'zoom': 11.1, 'pitch': 58, 'bearing': -20}
CELLS = {'type': 'choropleth', 'src': 'work/opening/cells.geojson', 'property': 'n', 'breaks': [0, 1, 4, 8, 15, 25],
         'colors': ['#303039', '#3b5b92', '#4f8fc0', '#7cc4c9', '#f2eeba', '#ff7a45'], 'extrude': True, 'heightProperty': 'n',
         'heightScale': 70, 'opacity': 0.92, 'outlineWidth': 0, 'show': ALL,
         'legend': {'title': '歩いて5分で行けるコンビニ', 'unit': '店', 'labels': ['0', '1〜3', '4〜7', '8〜14', '15〜24', '25〜'], 'position': 'top-left'}}
shots = []
still = lambda cam, ov, **kw: shots.append({'duration': 4, 'from': cam, 'to': cam, 'overlays': ov, **kw})

# 1. 物差しは徒歩 5 分: the reach of the cell by 代々木駅's north exit, and the three photos
ov, (x, y), n = reach('5339452611')
assert sum(n.values()) == 14
ov += [{'type': 'counter', 'screen': [70, 110], 'caption': '歩いて5分で行けるコンビニ', 'value': 14, 'unit': '店', 'show': ALL}] + legend()
for i, (f, t) in enumerate((('12', '14時15分'), ('53', '14時17分'), ('91', '14時18分'))):
    ov.append(panel(f'work/photos/{f}.jpg', t, 'Real Estate Japan、CC BY 2.0', 1480, 50 + 330 * i, 400, 250))
still({'center': [x + 0.0025, y], 'zoom': 15.9, 'pitch': 0, 'bearing': 0}, ov)

# 2. 立ち上げた東京: named ranges, and a question mark on the highest peak
top = c.sql("select lon, lat, n from walk5 order by n desc limit 1").fetchall()[0]
assert top[2] == 35
PLACES = {'池袋': (139.7109, 35.7295, [-150, -40]), '新宿': (139.7006, 35.6938, [-140, 0]), '渋谷': (139.7016, 35.6580, [-140, 0]),
          '上野': (139.7774, 35.7138, [140, -20]), '新橋': (139.7583, 35.6663, [150, 10])}
ov = [CELLS] + [{'type': 'label', 'at': pt(px, py), 'text': nm, 'offset': off, 'leader': True, 'show': ALL} for nm, (px, py, off) in PLACES.items()]
ov.append({'type': 'label', 'at': pt(top[0], top[1]), 'text': '？', 'style': 'tag', 'color': ACCENT, 'offset': [60, -160], 'leader': True, 'show': ALL})
still(RAISED, ov)

# 3. 区の順位は、ひっくり返る: the bars named, after the switch to per daytime person; 千代田区 in a pair of counters
wards = {r['ward']: r for r in rows('walk5_wards.csv')}
names = sorted(wards)
per_res = [float(wards[w]['stores_per_10k_residents']) for w in names]
per_day = [float(wards[w]['stores_per_10k_daytime']) for w in names]
chiyoda = names.index('千代田区')
assert int(wards['千代田区']['residents']) == 66680 and round(float(wards['千代田区']['daytime']) / 1e4) == 154
still(TOKYO, [
    {'type': 'counter', 'screen': [70, 200], 'caption': '千代田区に住む人', 'value': 6.7, 'decimals': 1, 'unit': '万人', 'show': ALL},
    {'type': 'counter', 'screen': [70, 420], 'caption': '平日の昼に千代田区にいる人', 'value': 154, 'unit': '万人', 'scale': 1.25, 'show': ALL},
    {'type': 'bars', 'labels': names, 'values': [per_res, per_day], 'normalize': True, 'highlight': [chiyoda], 'steps': [0.6], 'stepSec': 1.3,
     'stepCaptions': ['住む人1万人あたりの店', '昼にいる人1万人あたりの店'], 'showValues': True, 'decimals': 1, 'unit': '店',
     'screen': [1000, 40], 'width': 860, 'height': 940, 'show': ALL}], tint=0.7)

# 4. 真ん中の 6 区だけが違う: every ward in its leading chain by store count, a tie grey
parts = c.sql(f"""with u as (select ward, unnest(ST_Dump(ST_Union_Agg(ST_Transform(g,'EPSG:4326','EPSG:6677')))) d from cho group by ward)
  select ward, ST_AsGeoJSON({to4326('ST_ExteriorRing(ST_SimplifyPreserveTopology(d.geom, 60))')}),
    ST_X({to4326('ST_PointOnSurface(d.geom)')}), ST_Y({to4326('ST_PointOnSurface(d.geom)')}), ST_Area(d.geom) a
  from u where ST_Area(d.geom) > 3e5 order by ward, a desc""").fetchall()
lead = {}
for w, r in wards.items():
    k = {ch: int(r[ch]) for ch in ('seven', 'familymart', 'lawson')}
    best = sorted(k.values())[-2:]
    lead[w] = 'tie' if best[0] == best[1] else max(k, key=k.get)
CENTRE = ['千代田区', '港区', '新宿区', '豊島区', '中央区', '渋谷区']
assert sorted(w for w, l in lead.items() if l != 'seven') == sorted(CENTRE)
ov, named = [], set()
for w, gj, lx, ly, _ in parts:
    ov.append({'type': 'polygon', 'coords': [pt(a, b) for a, b in json.loads(gj)['coordinates']], 'fill': COL[lead[w]], 'fillOpacity': 0.8,
               'outline': '#ffffff', 'width': 2, 'show': ALL})
    if w in CENTRE and w not in named:
        named.add(w)
        ov.append({'type': 'label', 'at': pt(lx, ly), 'text': w.removesuffix('区'), 'style': 'tag', 'color': '#ffffff', 'show': ALL})
still({**TOKYO, 'zoom': 10.5}, ov + legend(1560, 120, ('seven', 'familymart', 'lawson', 'tie')), tint=0.25)

# 5. 予想よりずっと少ない町: the scatter, and the office district that sits far under the line
exp = [r for r in rows('walk5_expected.csv') if r['artefact'] == 'False']
kanda = next(r for r in exp if r['cho'] == '内神田二丁目')
assert int(kanda['n']) == 16 and round(float(kanda['mu'])) == 31
short = sorted(exp, key=lambda r: float(r['gap']))[:8]
import random
random.seed(5)
sample = random.sample([r for r in exp if r not in short], 1400) + short
still({**TOKYO, 'zoom': 10.5}, [
    {'type': 'scatter', 'points': [[round(float(r['mu']), 2), int(r['n'])] for r in sample], 'xmin': 0, 'xmax': 36, 'ymin': 0, 'ymax': 36,
     'diagonal': True, 'diagonalLabel': '予想どおり', 'highlight': list(range(1400, 1408)), 'highlightAt': 2.0, 'dropSec': 1.2,
     'xticks': [[0, '0'], [10, '10'], [20, '20'], [30, '30']], 'yticks': [[0, '0'], [10, '10'], [20, '20'], [30, '30']],
     'xlabel': '予想した店の数', 'ylabel': '実際の店の数', 'screen': [70, 60], 'width': 900, 'height': 860, 'show': ALL},
    {'type': 'counter', 'screen': [1040, 90], 'caption': '内神田二丁目の店 (実際)', 'value': 16, 'unit': '店', 'show': ALL},
    {'type': 'counter', 'screen': [1460, 90], 'caption': '予想', 'value': 31, 'unit': '店', 'show': ALL},
    panel('work/photos/113.jpg', '千代田区内神田の公園', 'Syced、CC0', 1040, 330, 820, 600)], tint=0.78)

# 6. 小さな駅の出店バトル: 祐天寺駅, the 100 m circle and its six stores, with the station's photo
spot = next(r for r in rows('walk5_battle_spots.csv') if r['cho'] == '五本木一丁目')
sx, sy = float(spot['lon']), float(spot['lat'])
st = c.sql(f"select chain, ST_X({to4326('g')}), ST_Y({to4326('g')}) from st5 where ST_DWithin(g,{in6677(sx, sy)},100)").fetchall()
assert len(st) == 6
circle = ring(c.sql(f"select ST_AsGeoJSON({to4326(f'ST_Buffer({in6677(sx, sy)},100,24)')})").fetchall()[0][0])
ov = [{'type': 'line', 'coords': circle, 'color': '#ffffff', 'width': 5, 'show': ALL}] + [dot(a, b, COL.get(ch, COL['other'])) for ch, a, b in st]
ov += [{'type': 'label', 'at': pt(sx, sy), 'text': '祐天寺駅', 'offset': [0, -170], 'leader': True, 'show': ALL},
       {'type': 'counter', 'screen': [70, 110], 'caption': '半径100mのコンビニ', 'value': 6, 'unit': '店', 'show': ALL},
       {'type': 'counter', 'screen': [70, 330], 'caption': '1日の乗り降り', 'value': 3.0, 'decimals': 1, 'unit': '万人', 'show': ALL},
       panel('work/photos/101.jpg', '祐天寺駅の改札', 'MaedaAkihiko、CC0', 1300, 120, 560, 420)]
still({'center': [sx + 0.0011, sy], 'zoom': 17.4, 'pitch': 30, 'bearing': 0}, ov)

# 7. 700 m を超える町: 大泉学園町六丁目 to its nearest store, with a photo of a quiet street (田園調布; none of 大泉学園町)
fx, fy, fd = c.sql("select lon, lat, d from w5d order by d desc limit 1").fetchall()[0]
nch, nx, ny = c.sql(f"select chain, ST_X({to4326('g')}), ST_Y({to4326('g')}) from st5 order by ST_Distance(g,{in6677(fx, fy)}) limit 1").fetchall()[0]
assert round(fd) == 723
ov = [{'type': 'line', 'coords': [pt(fx, fy), pt(nx, ny)], 'color': ACCENT, 'width': 7, 'show': ALL},
      dot(fx, fy, '#ffffff', 14, '#16161d'), dot(nx, ny, COL.get(nch, COL['other']), 14),
      {'type': 'label', 'at': pt(fx, fy), 'text': '大泉学園町六丁目', 'offset': [-40, -140], 'leader': True, 'show': ALL},
      {'type': 'counter', 'screen': [70, 110], 'caption': '一番近いコンビニまで', 'value': 723, 'unit': 'm', 'show': ALL},
      panel('work/photos/129.jpg', '田園調布 (一番近い店まで 650m)', 'Syced、CC0', 1300, 120, 560, 420)]
still({'center': [(fx + nx) / 2 + 0.0035, (fy + ny) / 2], 'zoom': 15.7, 'pitch': 20, 'bearing': 0}, ov)

# 8. 一番支配された町: 東池袋一丁目, its reach and 35 stores, 23 of them FamilyMart
ov, (x, y), n = reach('5339457731', 15)
assert sum(n.values()) == 35 and n['familymart'] == 23
ov += [{'type': 'counter', 'screen': [70, 110], 'caption': '歩いて5分で行けるコンビニ', 'value': 35, 'unit': '店', 'scale': 1.25, 'show': ALL},
       {'type': 'counter', 'screen': [70, 360], 'caption': 'うちファミリーマート', 'value': 23, 'unit': '店', 'show': ALL},
       {'type': 'label', 'at': pt(x, y), 'text': '東池袋一丁目', 'offset': [0, -250], 'leader': True, 'show': ALL},
       panel('work/photos/44.jpg', 'サンシャイン60通り', '運転太郎、CC BY 3.0', 1300, 120, 560, 420)]
still({'center': [x + 0.0045, y], 'zoom': 15.5, 'pitch': 35, 'bearing': -10}, ov)

# 9. 結び: the raised wards from further back, and the question to the viewer
still({**RAISED, 'zoom': 10.7, 'bearing': 10}, [{**CELLS, 'legend': False},
      {'type': 'chapter', 'text': 'みなさんの家から歩いて5分に、コンビニは何軒？', 'show': ALL}])

doc = {
    'width': 1920, 'height': 1080, 'fps': 30, 'base': 'seamlessphoto', 'world': False, 'dem': 'gsi',
    'exaggeration': 1, 'hillshade': False, 'saturation': -0.35, 'contrast': 0.05, 'creditBar': True, 'subtitles': False,
    'credits': ['店の位置：AllThePlaces (CC0)、歩いて5分の範囲：OpenStreetMap contributors (Valhalla)',
                '人口：国勢調査 2020 (250m メッシュ)、昼の人：国土交通省 人流オープンデータ、乗降客数：国土数値情報 (駅別乗降客数)',
                '区の境界：e-Stat 国勢調査 境界データ、写真：Wikimedia Commons (作者とライセンスは写真の隅)'],
    'shots': shots,
}
json.dump(doc, open(OUT, 'w'), ensure_ascii=False, indent=1)
print(len(shots), 'scenes')
