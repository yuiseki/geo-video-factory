"""The opening digest (opening.md): eight short shots, each a different way of looking at Tokyo's konbini, none of
them giving away an answer. Writes the shot JSON and the GeoJSON it reads.

    python make_opening_shot.py <project dir> <out json>   # in the directory holding chocho.duckdb, after walk5_*.py

Every number on screen or in the narration is read from the walk5 tables or results/*.csv here, and checked against
the value the narration says, so the script stops if a rerun of the research moves one of them.
The cells are written to <project dir>/work/opening/ (served with --project <project dir>).
"""
import csv, io, json, math, os, random, sys, urllib.parse, urllib.request, wave
import duckdb

PROJ, OUT = sys.argv[1:3]
WORK = os.path.join(PROJ, 'work', 'opening')
os.makedirs(WORK, exist_ok=True)
c = duckdb.connect('chocho.duckdb', read_only=True)
c.sql("load spatial; set geometry_always_xy=true")
COL = {'familymart': '#139a48', 'seven': '#f0662a', 'lawson': '#2a6fd6', 'other': '#8b949e'}  # same as thumbs.mjs
ACCENT = '#ffee54'  # the renderer's accent for highlighted bars and points
rows = lambda p: list(csv.DictReader(open(os.path.join(PROJ, 'results', p), encoding='utf-8')))
to4326 = lambda g: f"ST_Transform({g},'EPSG:6677','EPSG:4326')"
in6677 = lambda x, y: f"ST_Transform(ST_Point({x},{y}),'EPSG:4326','EPSG:6677')"
pt = lambda x, y: [round(x, 6), round(y, 6)]


def ring(geojson):
    g = json.loads(geojson)
    return [pt(x, y) for x, y in g['coordinates'][0]]


# --- narration: each line's length comes from VOICEVOX itself, so every motion is timed from the words
VOICE = {'speaker': 52, 'speed': 1.0}
def say(text):
    q = json.loads(urllib.request.urlopen(urllib.request.Request(
        'http://127.0.0.1:50021/audio_query?' + urllib.parse.urlencode({'text': text, 'speaker': VOICE['speaker']}), method='POST')).read())
    q['speedScale'] = VOICE['speed']
    wav = urllib.request.urlopen(urllib.request.Request(f"http://127.0.0.1:50021/synthesis?speaker={VOICE['speaker']}",
        data=json.dumps(q).encode(), headers={'Content-Type': 'application/json'})).read()
    with wave.open(io.BytesIO(wav)) as f: return f.getnframes() / f.getframerate()


# --- data
# 250 m cells, raised by the stores within a 5-minute walk
cells = c.sql("select key, n, lon, lat from walk5").fetchall()
assert len(cells) == 8210 and max(r[1] for r in cells) == 35
DX, DY = 1 / 320 / 2, 1 / 480 / 2  # half a 1/4 mesh (11.25" x 7.5")
json.dump({'type': 'FeatureCollection', 'features': [
    {'type': 'Feature', 'properties': {'n': n}, 'geometry': {'type': 'Polygon', 'coordinates': [[
        pt(x - DX, y - DY), pt(x + DX, y - DY), pt(x + DX, y + DY), pt(x - DX, y + DY), pt(x - DX, y - DY)]]}}
    for _, n, x, y in cells]}, open(os.path.join(WORK, 'cells.geojson'), 'w'))

# wards: outline parts over 0.3 km², and the chain with the most stores (a tie stays open)
wards = {r['ward']: r for r in rows('walk5_wards.csv')}
assert len(wards) == 23
lead = {}
for w, r in wards.items():
    k = {ch: int(r[ch]) for ch in ('seven', 'familymart', 'lawson')}
    best = sorted(k.values())[-2:]
    lead[w] = 'tie' if best[0] == best[1] else max(k, key=k.get)
CENTRE = sorted(w for w, l in lead.items() if l != 'seven')
assert CENTRE == sorted(['千代田区', '港区', '新宿区', '豊島区', '中央区', '渋谷区']), CENTRE  # 「真ん中の6つの区」
parts = c.sql(f"""with u as (select ward, unnest(ST_Dump(ST_Union_Agg(ST_Transform(g,'EPSG:4326','EPSG:6677')))) d from cho group by ward)
  select ward, ST_AsGeoJSON({to4326('ST_ExteriorRing(ST_SimplifyPreserveTopology(d.geom, 60))')}) ring,
    ST_X({to4326('ST_Centroid(d.geom)')}) x, ST_Y({to4326('ST_Centroid(d.geom)')}) y, ST_Area(d.geom) a
  from u where ST_Area(d.geom) > 3e5 order by ward, a desc""").fetchall()
ward_parts = [(w, [pt(x, y) for x, y in json.loads(gj)['coordinates']], pt(x, y)) for w, gj, x, y, a in parts]
assert {w for w, _, _ in ward_parts} == set(wards)
ward_label = {}
for w, _, at in ward_parts: ward_label.setdefault(w, at)  # the biggest part

# wards ranked two ways: stores per 10,000 residents, and per 10,000 people there in the daytime
names = sorted(wards)
per_res = [float(wards[w]['stores_per_10k_residents']) for w in names]
per_day = [float(wards[w]['stores_per_10k_daytime']) for w in names]
chiyoda = names.index('千代田区')
assert max(per_res) == per_res[chiyoda] and min(per_day) == per_day[chiyoda]  # 「ひっくり返ります」

# expected (from the daytime crowd, residents, stations) against counted, per cell
exp = [r for r in rows('walk5_expected.csv') if r['artefact'] == 'False']
short = sorted(exp, key=lambda r: float(r['gap']))[:8]
assert all(float(r['gap']) <= -10 for r in short)  # 「予想よりずっと少ない」
random.seed(5)
sample = random.sample([r for r in exp if r not in short], 1400) + short
scatter_pts = [[round(float(r['mu']), 2), int(r['n'])] for r in sample]
scatter_hi = list(range(len(sample) - len(short), len(sample)))

# a small station with six stores within 100 m (祐天寺, kept off screen)
spot = next(r for r in rows('walk5_battle_spots.csv') if r['cho'] == '五本木一丁目')
assert int(spot['n']) == 6 and 29000 < float(spot['riders']) < 31000  # 「3万人ほど」「6店」
sx, sy = float(spot['lon']), float(spot['lat'])
yut = c.sql(f"""select s.chain, ST_AsGeoJSON({to4326('ST_Buffer(s.g,9,6)')}), ST_Distance(s.g,{in6677(sx, sy)}) d
  from st5 s where ST_DWithin(s.g,{in6677(sx, sy)},100) order by d""").fetchall()
assert len(yut) == 6
circle100 = ring(c.sql(f"select ST_AsGeoJSON({to4326(f'ST_Buffer({in6677(sx, sy)},100,24)')})").fetchall()[0][0])

# the cell farthest from any store (大泉学園町, kept off screen), and that store
fx, fy, fd = c.sql("select lon, lat, d from w5d order by d desc limit 1").fetchall()[0]
nch, nx, ny, nd = c.sql(f"""select s.chain, ST_X({to4326('s.g')}), ST_Y({to4326('s.g')}), ST_Distance(s.g,{in6677(fx, fy)}) d
  from st5 s order by d limit 1""").fetchall()[0]
assert abs(nd - fd) < 1 and 700 < fd < 730, (nd, fd)  # 「700メートルを超える」
FD = round(fd)

# --- shots
TEXT = [
    'この3枚の写真は、たった3分のあいだに撮られました。',
    '東京23区を、歩いて5分で行けるコンビニの数で、立ち上げてみます。',
    '住む人の数で割るか、昼にいる人の数で割るかで、区の順位は、ひっくり返ります。',
    '区ごとに、一番多いチェーンで塗っていくと、真ん中の6つの区だけが、ほかと違います。',
    '昼にいる人の数などから店の数を予想すると、予想よりずっと少ない町も見つかります。',
    '1日の乗り降りが3万人ほどの小さな駅のまわりには、半径100メートルに、コンビニが6店あります。',
    'その一方で、一番近いコンビニまで、700メートルを超える町もあります。',
    '東京で一番、コンビニに支配された町は、どこなのでしょうか。',
]
L = [say(t) for t in TEXT]
PAD0, PAD1 = 0.35, 0.55
D = [round(PAD0 + l + PAD1, 2) for l in L]
D[7] = round(D[7] + 1.2, 2)  # the question stays on screen a moment
line = lambda i: [{'at': PAD0, 'text': TEXT[i]}]
fr = lambda i, s: round(min(1, max(0, s / D[i])), 4)  # seconds into shot i -> shot progress
TOKYO = {'center': [139.735, 35.69], 'zoom': 10.35, 'pitch': 0, 'bearing': 0}
CELLS = {'type': 'choropleth', 'src': 'work/opening/cells.geojson', 'property': 'n', 'breaks': [0, 1, 4, 8, 15, 25],
         'colors': ['#303039', '#3b5b92', '#4f8fc0', '#7cc4c9', '#f2eeba', '#ff7a45'], 'extrude': True, 'heightProperty': 'n',
         'heightScale': 70, 'opacity': 0.92, 'outlineWidth': 0,
         'legend': {'title': '歩いて5分で行けるコンビニ', 'unit': '店', 'labels': ['0', '1〜3', '4〜7', '8〜14', '15〜24', '25〜'], 'position': 'top-left'}}
shots = []

# 1: three storefronts, one photographer, three minutes (代々木一丁目, 2020-10-15 14:15, 14:17, 14:18)
PH = [('work/photos/12.jpg', '14時15分'), ('work/photos/53.jpg', '14時17分'), ('work/photos/91.jpg', '14時18分')]
Y1 = {**TOKYO, 'center': [139.7015, 35.6845], 'zoom': 16.2}
shots.append({'duration': D[0], 'from': Y1, 'to': {**Y1, 'zoom': 16.5}, 'tint': 0.75, 'lines': line(0), 'overlays': [
    {'type': 'panel', 'src': src, 'caption': cap, 'credit': 'Real Estate Japan, CC BY 2.0', 'screen': [70 + 600 * i, 250], 'width': 560, 'height': 470,
     'motion': 'in', 'show': [fr(0, 0.3 + 0.55 * i), 1]} for i, (src, cap) in enumerate(PH)]})

# 2: the 23 wards rise, cell by cell, as the camera swings round; no name on the tallest
shots.append({'duration': D[1], 'keys': [
    {'t': 0, **TOKYO},
    {'t': 0.35, **TOKYO, 'zoom': 10.6, 'pitch': 35},
    {'t': 1, 'center': [139.725, 35.70], 'zoom': 11.1, 'pitch': 58, 'bearing': -28}], 'ease': 'smooth',
    'vfxIn': {'type': 'crossfade', 'duration': 0.5}, 'lines': line(1),
    'overlays': [{**CELLS, 'rise': [fr(1, 0.8), fr(1, D[1] - 0.6)]}]})

# 3: the wards ranked per resident, then per daytime person; one bar travels from the top to the bottom
shots.append({'duration': D[2], 'from': TOKYO, 'to': {**TOKYO, 'zoom': 10.5}, 'tint': 0.7,
              'vfxIn': {'type': 'swipe', 'duration': 0.5}, 'lines': line(2), 'overlays': [
    {'type': 'bars', 'labels': names, 'values': [per_res, per_day], 'normalize': True, 'mask': True, 'highlight': [chiyoda],
     'steps': [round(PAD0 + L[2] * 0.55, 2)], 'stepSec': 1.3, 'stepCaptions': ['住む人1万人あたりの店', '昼にいる人1万人あたりの店'],
     'screen': [560, 40], 'width': 800, 'height': 900, 'show': [0, 1]}]})

# 4: the wards fill with their leading chain one by one, from the edge inwards; the middle six stay open
order = sorted(ward_label, key=lambda w: -math.dist(ward_label[w], [139.76, 35.685]))
outer = [w for w in order if w not in CENTRE]
t_fill = lambda w: PAD0 + 0.2 + 0.17 * outer.index(w)
ov4 = []
for w, rg, _ in ward_parts:
    ov4.append({'type': 'polygon', 'coords': rg, 'fill': '#ffffff', 'fillOpacity': 0.0, 'outline': '#ffffff', 'width': 2, 'show': [0, 1]})
    if w in outer:
        ov4.append({'type': 'polygon', 'coords': rg, 'fill': COL[lead[w]], 'fillOpacity': 0.8, 'outline': '#ffffff', 'width': 2,
                    'show': [fr(3, t_fill(w)), 1], 'fade': 0.03})
t_q = t_fill(outer[-1]) + 0.4
ov4 += [{'type': 'label', 'at': ward_label[w], 'text': '？', 'style': 'tag', 'color': '#ffffff', 'show': [fr(3, t_q + 0.08 * i), 1]} for i, w in enumerate(CENTRE)]
ov4 += [{'type': 'label', 'screen': [1560, 120 + 70 * i], 'text': t, 'style': 'tag', 'color': COL[ch], 'show': [fr(3, PAD0), 1]}
        for i, (ch, t) in enumerate((('seven', 'セブン-イレブン'), ('familymart', 'ファミリーマート'), ('lawson', 'ローソン')))]
shots.append({'duration': D[3], 'from': {**TOKYO, 'zoom': 10.45}, 'to': {**TOKYO, 'zoom': 10.6}, 'tint': 0.25,
              'vfxIn': {'type': 'crossfade', 'duration': 0.5}, 'lines': line(3), 'overlays': ov4})

# 5: expected against counted, cell by cell; the points far under y = x light up
shots.append({'duration': D[4], 'from': {**TOKYO, 'zoom': 10.5}, 'to': {**TOKYO, 'zoom': 10.6}, 'tint': 0.78,
              'vfxIn': {'type': 'swipe', 'duration': 0.5}, 'lines': line(4), 'overlays': [
    {'type': 'scatter', 'points': scatter_pts, 'xmin': 0, 'xmax': 36, 'ymin': 0, 'ymax': 36, 'diagonal': True, 'diagonalLabel': '予想どおり',
     'highlight': scatter_hi, 'highlightAt': round(PAD0 + L[4] * 0.62, 2), 'dropSec': 1.6, 'pointR': 4,
     'xticks': [[0, '0'], [10, '10'], [20, '20'], [30, '30']], 'yticks': [[0, '0'], [10, '10'], [20, '20'], [30, '30']],
     'xlabel': '予想した店の数', 'ylabel': '実際の店の数', 'screen': [480, 60], 'width': 960, 'height': 860, 'show': [0, 1]}]})

# 6: a small station; the 100 m circle draws and six stores pop in, counted
t_pop = PAD0 + L[5] * 0.55
ov6 = [{'type': 'line', 'coords': circle100, 'color': '#ffffff', 'width': 5, 'draw': [fr(5, 0.4), fr(5, t_pop - 0.2)], 'show': [0, 1]}]
for i, (ch, gj, _) in enumerate(yut):
    ov6.append({'type': 'polygon', 'coords': ring(gj), 'fill': COL.get(ch, COL['other']), 'fillOpacity': 1, 'outline': '#ffffff', 'width': 3,
                'show': [fr(5, t_pop + 0.18 * i), 1]})
ov6.append({'type': 'counter', 'screen': [70, 110], 'caption': '半径100m のコンビニ', 'value': 6, 'unit': '店',
            'countUp': [fr(5, t_pop), fr(5, t_pop + 0.18 * 5)], 'countEase': 'linear', 'show': [fr(5, t_pop - 0.3), 1]})
shots.append({'duration': D[5], 'from': {'center': [sx, sy], 'zoom': 17.0, 'pitch': 20, 'bearing': 0},
              'to': {'center': [sx, sy], 'zoom': 17.5, 'pitch': 40, 'bearing': 20}, 'vfxIn': {'type': 'zoom-blur', 'duration': 0.6},
              'lines': line(5), 'overlays': ov6})

# 7: the cell farthest from a store; a line walks to the nearest one and counts the metres
mid = [(fx + nx) / 2, (fy + ny) / 2]
t_go = PAD0 + 0.5
shots.append({'duration': D[6], 'from': {'center': mid, 'zoom': 15.6, 'pitch': 0, 'bearing': 0},
              'to': {'center': mid, 'zoom': 15.9, 'pitch': 30, 'bearing': -10}, 'vfxIn': {'type': 'crossfade', 'duration': 0.5},
              'lines': line(6), 'overlays': [
    {'type': 'polygon', 'coords': ring(c.sql(f"select ST_AsGeoJSON({to4326(f'ST_Buffer({in6677(fx, fy)},14,6)')})").fetchall()[0][0]),
     'fill': '#ffffff', 'fillOpacity': 1, 'outline': '#16161d', 'width': 3, 'show': [0, 1]},
    {'type': 'polygon', 'coords': ring(c.sql(f"select ST_AsGeoJSON({to4326(f'ST_Buffer({in6677(nx, ny)},14,6)')})").fetchall()[0][0]),
     'fill': COL.get(nch, COL['other']), 'fillOpacity': 1, 'outline': '#ffffff', 'width': 3, 'show': [fr(6, t_go + 2.2), 1]},
    {'type': 'line', 'coords': [pt(fx, fy), pt(nx, ny)], 'color': ACCENT, 'width': 7, 'draw': [fr(6, t_go), fr(6, t_go + 2.2)], 'show': [0, 1]},
    {'type': 'counter', 'screen': [70, 110], 'caption': '一番近いコンビニまで', 'value': FD, 'unit': 'm', 'countUp': [fr(6, t_go), fr(6, t_go + 2.2)],
     'countEase': 'linear', 'show': [fr(6, t_go - 0.2), 1]}]})

# 8: back over the raised wards, and the question
shots.append({'duration': D[7], 'from': {'center': [139.725, 35.70], 'zoom': 11.0, 'pitch': 58, 'bearing': 10},
              'to': {'center': [139.725, 35.70], 'zoom': 11.2, 'pitch': 60, 'bearing': -10}, 'vfxIn': {'type': 'crossfade', 'duration': 0.6},
              'lines': line(7), 'overlays': [{**CELLS, 'legend': False},
    {'type': 'chapter', 'text': '東京で一番、コンビニに支配された町は？', 'show': [fr(7, PAD0 + 0.3), 1]}]})

doc = {
    'width': 1920, 'height': 1080, 'fps': 30, 'base': 'seamlessphoto', 'world': False, 'dem': 'gsi',
    'exaggeration': 1, 'hillshade': False, 'saturation': -0.35, 'contrast': 0.05,
    'creditBar': True, 'subtitles': False,
    'credits': ['店の位置：AllThePlaces (CC0)、歩いて5分の範囲：OpenStreetMap contributors (Valhalla)',
                '人口：国勢調査 2020 (250m メッシュ)、昼の人：国土交通省 人流オープンデータ、乗降客数：国土数値情報 (駅別乗降客数)',
                '区の境界：e-Stat 国勢調査 境界データ、写真：Real Estate Japan (CC BY 2.0、Wikimedia Commons)、声：VOICEVOX:雀松朱司'],
    'voices': {'n': {'speaker': VOICE['speaker'], 'name': '雀松朱司', 'speed': VOICE['speed'], 'color': '#ffffff'}},
    'tts': {'url': 'http://127.0.0.1:50021', 'padStart': PAD0, 'pause': 0.25, 'padEnd': PAD1, 'wrap': 24},
    'shots': shots,
}
json.dump(doc, open(OUT, 'w'), ensure_ascii=False, indent=1)
print('lines', [round(x, 2) for x in L], 'shots', D, 'total', round(sum(D), 2))
