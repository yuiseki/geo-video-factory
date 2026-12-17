"""Chapter 5, 予想よりずっと少ない町 (scripts/script.md): the opening's scatter, now with names; how well the prediction
works; the towns far over and far under the line; then the top "many people, few stores" towns checked from the air.

The opening's 5th cut (trial/make_opening_shot.py) is the same scatter, centred, without names; the approved scene
(scenes/make_scenes.py, scene 5) puts it on the left with a counter pair and a photo on the right.
東池袋一丁目 (35 stores) is a point on the scatter but stays unnamed: it is the highest peak, kept for chapter 8.
"""
import random, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import *

L = narration(5)
assert len(L) == 12, [l['text'] for l in L]

# --- decisions
OVER = ['歌舞伎町一丁目', '道玄坂一丁目']                       # named above the line (東池袋一丁目 is kept for chapter 8)
UNDER = ['内神田二丁目', '日本橋室町一丁目', '日本橋人形町二丁目']  # named and lit below the line
SC_OPEN = {'screen': [480, 60], 'width': 960, 'height': 860}     # the opening's layout
SC_SCENE = {'screen': [70, 60], 'width': 900, 'height': 860}     # the approved scene's layout
PH_KABUKI = (109, '新宿区歌舞伎町一丁目の夜 (歌舞伎町一番街)')
PH_NIHONBASHI = (112, '日本橋のそばの、金融会社の入るビルの入り口')  # a Bank of America entrance: say what it is
PH_AOYAMA = (119, '青山霊園 (港区南青山二丁目)')
PH_GYOEN = (122, '新宿御苑 (新宿区内藤町)')
CAND_N = 5          # the top of the "many people, few stores, stores allowed" list shown as bars
DOT_R = 22          # store dots on the aerial maps, metres (zoom 15)
MAP_TINT = 0.45    # darken the aerial so the reach and the dots read
OUTER_R = 650       # metres around 南砂二丁目's cell: the stores outside its walking reach

# --- data
exp = [r for r in rows('walk5_expected.csv') if r['artefact'] == 'False']
by_cho = lambda cho, key: max((r for r in exp if r['cho'] == cho), key=key)
over = {c: by_cho(c, lambda r: float(r['gap'])) for c in OVER}
under = {c: by_cho(c, lambda r: -float(r['gap'])) for c in UNDER}
k1, m1 = over['歌舞伎町一丁目'], under['日本橋室町一丁目']
assert int(k1['n']) == 32 and round(float(k1['mu'])) == 11      # 「予想の十一店に対して、三十二店」
assert int(m1['n']) == 9 and round(float(m1['mu'])) == 22       # 「予想の二十二店に対して、九店」
assert int(over['道玄坂一丁目']['n']) == 28 and round(float(over['道玄坂一丁目']['mu'])) == 10
assert int(under['内神田二丁目']['n']) == 16 and round(float(under['内神田二丁目']['mu'])) == 31
assert int(under['日本橋人形町二丁目']['n']) == 15 and round(float(under['日本橋人形町二丁目']['mu'])) == 29

# the opening's scatter sample (same seed and order), plus the named cells if the sample missed them
short = sorted(exp, key=lambda r: float(r['gap']))[:8]
random.seed(5)
sample = random.sample([r for r in exp if r not in short], 1400) + short
for r in list(over.values()) + list(under.values()):
    if r not in sample:
        sample.append(r)
idx = {r['cho']: sample.index(r) for r in list(over.values()) + list(under.values())}
POINTS = [[round(float(r['mu']), 2), int(r['n'])] for r in sample]
top = max(sample, key=lambda r: int(r['n']))
assert top['cho'] not in OVER + UNDER and int(top['n']) < 35    # the highest point stays unnamed; the 35-store cell is not drawn

# how well the prediction works (pseudo R², trial/walk5_expected.py; checked again with statsmodels on 2026-12-13)
walk = (P / 'research_walk5.md').read_text(encoding='utf-8')
m = re.search(r'擬似 R²\) は ([0-9.]+)。住む人だけでは ([0-9.]+) で、昼の人口を入れると ([0-9.]+) に上がる', walk)
R2_FULL, R2_RES, R2_DAY = (float(v) for v in m.groups())
assert (R2_RES, R2_DAY, R2_FULL) == (0.07, 0.42, 0.49)
assert '擬似 R² 0.492' in (P / 'results' / 'walk5_expected.md').read_text(encoding='utf-8')

# the "many people, few stores, and a store could be built" towns (walk5_expected.md's last list), one cell per 町丁
cand, seen = [], set()
for r in sorted(exp, key=lambda r: float(r['p_fewer'])):
    if '低層住居専用' in r['zone'] or r['zone'] == '(用途地域なし)' or float(r['gap']) > -4 or r['cho'] in seen:
        continue
    seen.add(r['cho'])
    cand.append(r)
cand = cand[:CAND_N]
assert [r['cho'] for r in cand] == ['越中島二丁目', '南青山二丁目', '内藤町', '南砂二丁目', '市谷加賀町二丁目']
C = {r['cho']: r for r in cand}
minamisuna = C['南砂二丁目']
assert int(minamisuna['n']) == 0 and round(float(minamisuna['res']), -3) == 10000   # 「一万人が住んでいるのに…ありません」


def cho_point(name):
    x, y = db().sql(f"select ST_X(ST_PointOnSurface(g)), ST_Y(ST_PointOnSurface(g)) from cho where name = '{name}'").fetchall()[0]
    return pt(x, y)


def reach_overlays(key, show=ALL, r=DOT_R):
    rg, (x, y), st = reach(key)
    ov = [{'type': 'polygon', 'coords': rg, 'fill': '#ffffff', 'fillOpacity': 0.16, 'outline': '#ffffff', 'width': 6, 'show': show}]
    ov += [dot(a, b, COL.get(ch, COL['other']), r, show=show) for ch, a, b in st]
    return ov, (x, y), st


# --- layout helpers
def scatter(layout, show=ALL, **kw):
    return {'type': 'scatter', 'points': POINTS, 'xmin': 0, 'xmax': 36, 'ymin': 0, 'ymax': 36, 'diagonal': True,
            'diagonalLabel': '予想どおり', 'dropSec': 1.6, 'pointR': 4,
            'xticks': [[0, '0'], [10, '10'], [20, '20'], [30, '30']], 'yticks': [[0, '0'], [10, '10'], [20, '20'], [30, '30']],
            'xlabel': '予想した店の数', 'ylabel': '実際の店の数', **layout, 'show': show, **kw}


def on_scatter(layout, x, y):
    """Screen position of a data point on a scatter card (overlay-charts.ts: card padding 18/16, plot pad [24, 30, 74, 96])."""
    W, H = layout['width'], layout['height']
    px = 96 + x / 36 * (W - 96 - 30)
    py = 24 + (1 - y / 36) * (H - 24 - 74)
    return layout['screen'][0] + 18 + px, layout['screen'][1] + 16 + py


shots = []

# --- shot 1: the opening's scatter, centred, as it was (L1-2)
A = L[0:2]
at, end = timeline(A)
D = round(end + 0.5, 2)
shots.append({'duration': D, 'from': {**TOKYO, 'zoom': 10.5}, 'to': {**TOKYO, 'zoom': 10.6}, 'tint': 0.78,
              'lines': line_specs(A, at), 'overlays': [scatter(SC_OPEN)]})

# --- shot 2: how well the prediction works; residents alone hardly, the daytime crowd a lot (L3-4)
A = L[2:4]
at, end = timeline(A)
D = round(end + 0.8, 2)
t_day = at[0][0] + A[0]['sec'] * 0.5      # 「昼にいる人の数を入れると」, the second half of line 3
t_full = at[1][0]
shots.append({'duration': D, 'from': {**TOKYO, 'zoom': 10.6}, 'to': {**TOKYO, 'zoom': 10.7}, 'tint': 0.8,
              'vfxIn': {'type': 'crossfade', 'duration': 0.5}, 'lines': line_specs(A, at), 'overlays': [
    {'type': 'bars', 'labels': ['住む人の数だけ', '＋昼にいる人', '＋駅の乗降など', 'すべて当たると'],
     'values': [[R2_RES, 0, 0, 1], [R2_RES, R2_DAY, 0, 1], [R2_RES, R2_DAY, R2_FULL, 1]], 'steps': [t_day, t_full], 'stepSec': 0.9,
     'sort': False, 'highlight': [1], 'colors': ['#8b949e', '#8b949e', '#8b949e', '#55555c'], 'showValues': True, 'decimals': 2,
     'caption': '店の数の予想が当たる度合い (擬似R²)', 'screen': [460, 220], 'width': 1000, 'height': 420, 'show': ALL},
    {'type': 'note', 'text': '予想は負の二項回帰。説明に使ったのは、住む人、平日の昼にいる人、夜の人、駅の乗り降り、駅までの距離', 'show': ALL}]})

# --- shot 3: the scene's layout; the towns far over the line, then far under it (L5-7)
A = L[4:7]
at, end = timeline(A)
D = round(end + 0.6, 2)
f = lambda s: round(min(1, max(0, s / D)), 4)
t_over, t_under = at[0][0] + 0.3, at[1][0] + 0.3
W_OVER, W_UNDER = [f(t_over), f(at[1][0] - 0.2)], [f(at[1][0]), 1]
ov = [scatter(SC_SCENE, highlight=[idx[c] for c in UNDER], highlightAt=round(t_under, 2))]
LABEL_AT = {'歌舞伎町一丁目': (-150, 0), '道玄坂一丁目': (-130, 0), '内神田二丁目': (-30, -52), '日本橋人形町二丁目': (0, 48),
            '日本橋室町一丁目': (0, 48)}
for c, r in {**over, **under}.items():
    x, y = on_scatter(SC_SCENE, float(r['mu']), int(r['n']))
    dx, dy = LABEL_AT[c]
    ov.append({'type': 'label', 'screen': [round(x + dx), round(y + dy)], 'text': c, 'show': [f(t_over + 0.4 * OVER.index(c)), 1]
               if c in over else [f(t_under + 0.3 * UNDER.index(c)), 1]})
ov += [{'type': 'counter', 'screen': [1040, 90], 'caption': '歌舞伎町一丁目の店 (実際)', 'value': int(k1['n']), 'unit': '店', 'show': W_OVER},
       {'type': 'counter', 'screen': [1460, 90], 'caption': '歌舞伎町一丁目の予想', 'value': round(float(k1['mu'])), 'unit': '店', 'show': W_OVER},
       photo(PH_KABUKI[0], PH_KABUKI[1], screen=(1040, 330), width=820, height=600, show=W_OVER),
       {'type': 'counter', 'screen': [1040, 90], 'caption': '日本橋室町一丁目の店 (実際)', 'value': int(m1['n']), 'unit': '店', 'show': W_UNDER},
       {'type': 'counter', 'screen': [1460, 90], 'caption': '日本橋室町一丁目の予想', 'value': round(float(m1['mu'])), 'unit': '店', 'show': W_UNDER},
       photo(PH_NIHONBASHI[0], PH_NIHONBASHI[1], screen=(1040, 330), width=820, height=600, show=W_UNDER)]
shots.append({'duration': D, 'from': {**TOKYO, 'zoom': 10.5}, 'to': {**TOKYO, 'zoom': 10.6}, 'tint': 0.78,
              'vfxIn': {'type': 'swipe', 'duration': 0.5}, 'lines': line_specs(A, at), 'overlays': ov})

# --- shot 4: the top of the "many people, few stores" list: what was expected, then what is there (L8)
A = L[7:8]
at, end = timeline(A)
D = round(end + 0.6, 2)
shots.append({'duration': D, 'from': {**TOKYO, 'zoom': 10.7}, 'to': {**TOKYO, 'zoom': 10.8}, 'tint': 0.8,
              'vfxIn': {'type': 'crossfade', 'duration': 0.5}, 'lines': line_specs(A, at), 'overlays': [
    {'type': 'bars', 'labels': [r['cho'] for r in cand], 'values': [[float(r['mu']) for r in cand], [int(r['n']) for r in cand]],
     'steps': [at[0][0] + A[0]['sec'] * 0.3], 'stepSec': 1.0, 'sort': False, 'showValues': True, 'decimals': 1, 'unit': '店',
     'stepCaptions': ['歩いて5分の店の数 (予想)', '歩いて5分の店の数 (実際)'],
     'caption': '人が多いのに店が少ない町 (コンビニを建てられる用途地域)', 'screen': [460, 200], 'width': 1000, 'height': 480, 'show': ALL}]})

# --- shot 5: group 1, nobody lives there: 青山霊園 and 新宿御苑, from the air and in photos (L9)
A = L[8:9]
at, end = timeline(A)
D = round(end + 0.6, 2)
f = lambda s: round(min(1, max(0, s / D)), 4)
t_naito = at[0][0] + A[0]['sec'] * 0.72     # 「内藤町は」, the last sentence
ova, (ax, ay), sta = reach_overlays(C['南青山二丁目']['key'])
ovn, (nx, ny), stn = reach_overlays(C['内藤町']['key'])
assert len(sta) == 0 and len(stn) == 0
for o in ova: o['show'] = [0, f(t_naito)]
for o in ovn: o['show'] = [f(t_naito), 1]
CAM_A = {'center': [ax + 0.006, ay], 'zoom': 15.0, 'pitch': 0, 'bearing': 0}
CAM_N = {'center': [nx + 0.006, ny], 'zoom': 15.0, 'pitch': 0, 'bearing': 0}
xa = round((t_naito - 0.6) / D, 4)
xb = round((t_naito + 0.6) / D, 4)
shots.append({'duration': D, 'ease': 'linear', 'keys': [{'t': 0, **CAM_A, 'zoom': 14.8}, {'t': xa, **CAM_A}, {'t': xb, **CAM_N, 'zoom': 14.9},
              {'t': 1, **CAM_N}], 'tint': MAP_TINT, 'vfxIn': {'type': 'crossfade', 'duration': 0.6}, 'lines': line_specs(A, at), 'overlays': ova + ovn + [
    {'type': 'label', 'at': pt(ax, ay), 'text': '港区南青山二丁目', 'offset': [0, -230], 'leader': True, 'show': [f(0.3), f(t_naito - 0.4)]},
    {'type': 'label', 'at': pt(nx, ny), 'text': '新宿区内藤町', 'offset': [0, -230], 'leader': True, 'show': [f(t_naito + 0.7), 1]},
    {'type': 'counter', 'screen': [70, 780], 'caption': '南青山二丁目も内藤町も、歩いて5分のコンビニは', 'value': 0, 'unit': '店', 'show': ALL},
    photo(PH_AOYAMA[0], PH_AOYAMA[1], screen=(1060, 160), width=800, height=600, show=[f(0.4), f(t_naito - 0.2)]),
    photo(PH_GYOEN[0], PH_GYOEN[1], screen=(1060, 160), width=800, height=600, show=[f(t_naito), 1])]})

# --- shot 6: group 2, the daytime crowd borrowed from a big neighbour: 市谷加賀町二丁目 and 防衛省 (L10)
A = L[9:10]
at, end = timeline(A)
D = round(end + 0.6, 2)
f = lambda s: round(min(1, max(0, s / D)), 4)
ich = C['市谷加賀町二丁目']
ovi, (ix, iy), sti = reach_overlays(ich['key'])
assert len(sti) == int(ich['n']) == 1
mod = cho_point('市谷本村町')   # 防衛省 (市ヶ谷地区) stands in 市谷本村町
t_mod = at[0][0] + A[0]['sec'] * 0.8
CAM = {'center': [(ix + mod[0]) / 2 + 0.004, (iy + mod[1]) / 2], 'zoom': 15.0, 'pitch': 0, 'bearing': 0}
shots.append({'duration': D, 'from': {**CAM, 'zoom': 14.8}, 'to': CAM, 'tint': MAP_TINT, 'vfxIn': {'type': 'crossfade', 'duration': 0.6},
              'lines': line_specs(A, at), 'overlays': ovi + [
    {'type': 'label', 'at': pt(ix, iy), 'text': '新宿区市谷加賀町二丁目', 'offset': [0, -200], 'leader': True, 'show': [f(0.3), 1]},
    {'type': 'label', 'at': mod, 'text': '防衛省', 'style': 'tag', 'color': ACCENT, 'offset': [0, -90], 'leader': True, 'show': [f(t_mod), 1]},
    {'type': 'counter', 'screen': [70, 110], 'caption': '市谷加賀町二丁目の平日の昼にいる人', 'value': round(float(ich['day']), -2) / 1e4,
     'decimals': 1, 'unit': '万人', 'show': [f(0.5), 1]},
    {'type': 'counter', 'screen': [70, 330], 'caption': '市谷加賀町二丁目に住む人', 'value': round(float(ich['res']), -2) / 1e4,
     'decimals': 1, 'unit': '万人', 'show': [f(0.9), 1]},
    {'type': 'note', 'text': '昼にいる人は 1 km のメッシュを面積で配ったので、大きな施設の人が隣の町にも配られる', 'show': ALL}]})

# --- shot 7: group 3, a dense back-street neighbourhood: 南砂二丁目, no store inside, stores on the avenues (L11-12)
A = L[10:12]
at, end = timeline(A)
D = round(end + 0.9, 2)
f = lambda s: round(min(1, max(0, s / D)), 4)
ovs, (sx, sy), sts = reach_overlays(minamisuna['key'])
assert len(sts) == 0
t_out = at[0][0] + A[0]['sec'] * 0.86     # 「店は、外側の大通りに並んでいます」
outer = stores_within(sx, sy, OUTER_R)
assert outer and min(d for *_, d in outer) > 200
ovs += [dot(a, b, COL.get(ch, COL['other']), DOT_R, show=[f(t_out + 0.05 * i), 1]) for i, (ch, a, b, _) in enumerate(outer)]
CAM = {'center': [sx + 0.0045, sy], 'zoom': 15.3, 'pitch': 0, 'bearing': 0}
shots.append({'duration': D, 'keys': [{'t': 0, **CAM}, {'t': round(t_out / D, 4), **CAM, 'zoom': 15.2}, {'t': 1, **CAM, 'zoom': 14.8}],
              'ease': 'linear', 'tint': MAP_TINT, 'vfxIn': {'type': 'crossfade', 'duration': 0.6}, 'lines': line_specs(A, at), 'overlays': ovs + [
    {'type': 'label', 'at': pt(sx, sy), 'text': '江東区南砂二丁目', 'offset': [0, -220], 'leader': True, 'show': [f(0.3), 1]},
    {'type': 'counter', 'screen': [70, 110], 'caption': '南砂二丁目から歩いて5分の範囲に住む人', 'value': round(float(minamisuna['res']), -2) / 1e4,
     'decimals': 1, 'unit': '万人', 'show': [f(0.5), 1]},
    {'type': 'counter', 'screen': [70, 330], 'caption': '南砂二丁目から歩いて5分のコンビニ', 'value': int(minamisuna['n']), 'unit': '店', 'show': [f(0.9), 1]},
    *legend(x=1700, y=120, show=[f(t_out), 1])]})

write(5, shots, credits=['写真：Wikimedia Commons (作者とライセンスは写真の隅)'])
