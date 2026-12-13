"""The opening's first 30-odd seconds as two shots: trial/shots/opening.json (see opening.md).

    python make_opening_shot.py <out json>   # in the directory holding chocho.duckdb, after p1_chain_rank.py

Shot 1 (26 s): the 山手線 loop draws over Tokyo; 新宿, 渋谷 and 東京 get their counts; the camera flies to 池袋, whose
200 m buffer fills with its 24 stores coloured by chain; the FamilyMart stores vanish and 池袋 drops from 1st to 4th.
Shot 2 (8 s): the same view darkened, the question, and four empty slots for the four clues the body answers.
"""
import io, json, sys, urllib.parse, urllib.request, wave
import duckdb

OUT = sys.argv[1]
c = duckdb.connect('chocho.duckdb', read_only=True)
c.sql("load spatial; set geometry_always_xy=true")
to4326 = lambda g: f"ST_Transform({g},'EPSG:6677','EPSG:4326')"
COL = {'familymart': '#139a48', 'seven': '#f0662a', 'lawson': '#2a6fd6', 'other': '#8b949e'}  # same as thumbs.mjs


def ring(sql):
    g = json.loads(c.sql(sql).fetchall()[0][0])
    return [[round(x, 6), round(y, 6)] for x, y in g['coordinates'][0]]


# the loop: outer edge of the 山手線 track buffered by 20 m, one ring, drawn as one line
loop = json.loads(c.sql(f"""with u as (select unnest(ST_Dump(ST_Union_Agg(ST_Buffer(g,20)))) d from ytrack)
  select ST_AsGeoJSON({to4326('ST_Simplify(ST_ExteriorRing(d.geom),15)')}) from u order by ST_Area(d.geom) desc limit 1""").fetchall()[0][0])['coordinates']
loop = [[round(x, 6), round(y, 6)] for x, y in loop]
cent = {n: [round(x, 6), round(y, 6)] for n, x, y in c.sql(f"select name, ST_X({to4326('ST_Centroid(g)')}), ST_Y({to4326('ST_Centroid(g)')}) from ypoly").fetchall()}
buffer = ring(f"select ST_AsGeoJSON({to4326('ST_Simplify(ST_Buffer(g,200),3)')}) from ypoly where name='池袋'")
stores = c.sql(f"""select a.chain, ST_AsGeoJSON({to4326('ST_Buffer(a.g,17,6)')}) from atp6677 a, ypoly p
  where p.name='池袋' and ST_DWithin(a.g,p.g,200) order by ST_Y(a.g) desc""").fetchall()
n200 = {r[0]: r for r in c.sql("select station, total, familymart, total_wo_familymart, rank_total, rank_wo_familymart from p1_200").fetchall()}
assert len(stores) == n200['池袋'][1] == 24 and sum(ch == 'familymart' for ch, _ in stores) == n200['池袋'][2] == 15
assert n200['池袋'][4] == 1 and n200['池袋'][5] == 4

# Every motion is timed from the narration: each line's length comes from VOICEVOX itself (the same voice and speed
# as `voices` below), and the lines are laid end to end with short pauses, so nothing waits on a line that overruns.
VOICE = {'speaker': 52, 'speed': 0.95}
def say(text):
    q = json.loads(urllib.request.urlopen(urllib.request.Request(
        'http://127.0.0.1:50021/audio_query?' + urllib.parse.urlencode({'text': text, 'speaker': VOICE['speaker']}), method='POST')).read())
    q['speedScale'] = VOICE['speed']
    wav = urllib.request.urlopen(urllib.request.Request(f"http://127.0.0.1:50021/synthesis?speaker={VOICE['speaker']}",
        data=json.dumps(q).encode(), headers={'Content-Type': 'application/json'})).read()
    with wave.open(io.BytesIO(wav)) as f: return f.getnframes() / f.getframerate()
TEXT1 = ['山手線で、コンビニが一番多い駅は、どこでしょう？', '新宿でも、渋谷でも、東京でもありません。', '1位は、池袋です。',
         '駅から200メートル以内に、24店あります。', 'そのうち15店が、ファミリーマートです。', 'ファミリーマートを消すと、', '池袋は、4位に落ちます。']
TEXT2 = ['池袋は、なぜファミリーマートだらけなのか。', '手がかりは、4つあります。']
L = [say(t) for t in TEXT1]
gap = [0.4, 0.4, None, 0.4, 0.4, 0.8]  # pause before each next line; None: wait for the flight to 池袋
S = [0.3]
for i, g in enumerate(gap):
    S.append(S[-1] + (max(L[i] + 0.3, 3.4) if g is None else L[i] + g))
E = [s + l for s, l in zip(S, L)]
D1 = round(E[6] + 0.9, 2)
w = lambda a, b: [round(a / D1, 4), round(b / D1, 4)]  # seconds to shot progress
fly0, fly1 = S[2], S[3] - 0.2
ov = [{'type': 'line', 'coords': loop, 'color': '#ffffff', 'width': 7, 'draw': w(0.6, min(4.2, E[0])), 'show': w(0.6, fly0), 'fade': 0.02}]
# 新宿, 渋谷 and 東京, each as its line is said
for name, at in zip(('新宿', '渋谷', '東京'), (S[1] + 0.1, S[1] + 0.1 + L[1] / 3, S[1] + 0.1 + 2 * L[1] / 3)):
    ov.append({'type': 'label', 'at': cent[name], 'text': f'{name} {n200[name][1]}店', 'style': 'tag', 'show': w(at, fly0), 'fade': 0.02})
ov.append({'type': 'label', 'at': cent['池袋'], 'text': '池袋', 'dot': True, 'show': w(S[2], D1)})
# 池袋: the 200 m buffer, then the stores pop in one by one from north to south, counted by the counter
ov.append({'type': 'polygon', 'coords': buffer, 'fill': '#ffffff', 'fillOpacity': 0.12, 'outline': '#ffffff', 'width': 4, 'show': w(S[3] - 0.3, D1)})
pop0, pop1 = S[3] + 0.2, S[3] + 0.2 + 23 * 0.075
gone0 = E[5] - 0.5  # FamilyMart vanishes as 「消すと」 ends
for i, (ch, gj) in enumerate(stores):
    t1 = gone0 + 0.04 * i if ch == 'familymart' else D1
    ov.append({'type': 'polygon', 'coords': ring(f"select '{gj}'"), 'fill': COL[ch], 'fillOpacity': 1, 'outline': '#ffffff',
               'width': 3, 'show': w(pop0 + i * 0.075, t1), 'fade': 0.008})
ov += [
    {'type': 'counter', 'screen': [70, 110], 'caption': '駅から200m以内のコンビニ', 'value': 24, 'unit': '店', 'countUp': w(pop0, pop1),
     'countEase': 'linear', 'show': w(S[3], gone0 - 0.1)},
    {'type': 'counter', 'screen': [70, 110], 'caption': 'ファミリーマートを消すと', 'value': 9, 'from': 24, 'unit': '店', 'countUp': w(gone0, gone0 + 1.0),
     'countEase': 'linear', 'show': w(gone0 - 0.1, D1)},
    {'type': 'counter', 'screen': [70, 330], 'caption': '山手線30駅の中で', 'value': 1, 'unit': '位', 'show': w(S[2], S[6])},
    {'type': 'counter', 'screen': [70, 330], 'caption': '山手線30駅の中で', 'value': 4, 'from': 1, 'unit': '位', 'countUp': w(S[6] + 0.3, S[6] + 1.1),
     'countEase': 'linear', 'scale': 1.25, 'show': w(S[6], D1)},
]
# legend first, as the coloured stores arrive
for i, (ch, text) in enumerate((('familymart', 'ファミリーマート'), ('seven', 'セブン-イレブン'), ('lawson', 'ローソン'), ('other', 'その他'))):
    ov.append({'type': 'label', 'screen': [1560, 150 + 70 * i], 'text': text, 'style': 'tag', 'color': COL[ch], 'show': w(pop0, D1)})
ov.append({'type': 'label', 'screen': [1560, 470], 'text': 'うち 15店', 'style': 'tag', 'color': COL['familymart'], 'show': w(S[4], gone0)})

ike = cent['池袋']
shot1 = {
    'duration': D1,
    'keys': [
        {'t': 0, 'center': [139.728, 35.684], 'zoom': 11.75, 'pitch': 0, 'bearing': 0},
        {'t': round(fly0 / D1, 4), 'center': [139.729, 35.686], 'zoom': 11.9, 'pitch': 15, 'bearing': 0},
        {'t': round(fly1 / D1, 4), 'center': [ike[0] + 0.0006, ike[1] - 0.0012], 'zoom': 16.25, 'pitch': 42, 'bearing': -15},
        {'t': 1, 'center': [ike[0] + 0.0006, ike[1] - 0.0012], 'zoom': 16.35, 'pitch': 45, 'bearing': -5},
    ],
    'ease': 'linear',
    'lines': [{'at': round(s, 2), 'text': t} for s, t in zip(S, TEXT1)],
    'overlays': ov,
}
L2 = [say(t) for t in TEXT2]
S2 = [0.4, 0.4 + L2[0] + 0.4]
D2 = round(S2[1] + L2[1] + 1.6, 2)
shot2 = {
    'duration': D2,
    'from': shot1['keys'][-1], 'to': {**shot1['keys'][-1], 'zoom': 16.45},
    'tint': 0.72,
    'vfxIn': {'type': 'crossfade', 'duration': 0.6},
    'lines': [{'at': round(s, 2), 'text': t} for s, t in zip(S2, TEXT2)],
    'overlays': [{'type': 'counter', 'screen': [150 + 430 * i, 560], 'caption': f'手がかり {i + 1}', 'value': '？', 'scale': 1.3,
                  'show': [round((S2[1] + 0.6 + 0.3 * i) / D2, 4), 1]} for i in range(4)],
}
print('lines', [round(x, 2) for x in L], [round(x, 2) for x in L2], 'D1', D1, 'D2', D2, 'total', round(D1 + D2, 2))
doc = {
    'width': 1920, 'height': 1080, 'fps': 30, 'base': 'seamlessphoto', 'world': False, 'dem': 'gsi',
    'exaggeration': 1, 'hillshade': False, 'saturation': -0.35, 'contrast': 0.05,
    'creditBar': True, 'subtitles': False,
    'credits': ['店の位置：AllThePlaces (CC0、セブン-イレブン、ファミリーマート、ローソン、ミニストップ、デイリーヤマザキ)',
                '線路と駅の範囲：OpenStreetMap contributors、国土数値情報 (鉄道データ) を加工'],
    'voices': {'n': {'speaker': VOICE['speaker'], 'name': '雀松朱司', 'speed': VOICE['speed'], 'color': '#ffffff'}},
    'tts': {'url': 'http://127.0.0.1:50021', 'padStart': 0.3, 'pause': 0.25, 'padEnd': 0.4, 'wrap': 24},
    'shots': [shot1, shot2],
}
json.dump(doc, open(OUT, 'w'), ensure_ascii=False, indent=1)
print('overlays', len(ov), 'loop points', len(loop))
