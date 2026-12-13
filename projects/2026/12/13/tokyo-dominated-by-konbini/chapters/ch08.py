"""Chapter 8, 東京で一番、コンビニに支配された町 (scripts/script.md): the answer to the opening's question.

Opens as the opening's last cut (the raised wards and the question), then counts down the peaks from 4位 to 2位,
turns the ？ that chapter 2 left on the highest peak into 東池袋一丁目, drops to its walking reach and 35 stores,
keeps only the 23 FamilyMart ones, ranks the top 15 towns (5 of them Ikebukuro's), shows the four clues as photo
cards, and ends over Ikebukuro with the FamilyMart stores round Sunshine 60.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import *

L = narration(8)
assert len(L) == 16, [l['text'] for l in L]

# --- data: the town of each cell's centre; a town's count is its highest cell (results/walk5_summary.md)
TOWNS = db().sql("""with t as (select w.key, c.ward, c.name, w.n, w.familymart, w.lon, w.lat,
    row_number() over (partition by c.key order by w.n desc) r
  from walk5 w join cho c on ST_Contains(c.g, ST_Point(w.lon, w.lat)))
  select key, ward, name, n, familymart, lon, lat from t where r = 1 order by n desc, key limit 15""").fetchall()
T = {name: dict(key=k, ward=w, n=n, fm=fm, at=pt(x, y)) for k, w, name, n, fm, x, y in TOWNS}
# the narration's ranks and counts
assert T['東池袋一丁目']['n'] == 35 and T['東池袋一丁目']['fm'] == 23 and T['東池袋一丁目']['ward'] == '豊島区'
assert T['歌舞伎町二丁目']['n'] == 34 and T['池袋二丁目']['n'] == 33
assert T['歌舞伎町一丁目']['n'] == 32 and T['東池袋三丁目']['n'] == 32
assert [r[3] for r in TOWNS[:5]] == [35, 34, 33, 32, 32] and TOWNS[5][3] < 32
IKEBUKURO = ('東池袋', '池袋', '南池袋', '西池袋')
ike = [r[2] for r in TOWNS if r[2].rstrip('一二三四五六七八九丁目') in IKEBUKURO]
assert len(TOWNS) == 15 and len(ike) == 5, ike  # 「上位の十五の町のうち、五つが、池袋の町」
TOP = T['東池袋一丁目']
RING, (TX, TY), STORES = reach(TOP['key'])
assert len(STORES) == 35 and sum(ch == 'familymart' for ch, _, _ in STORES) == 23

# Sunshine 60 (FamilyMart's head office until 2019) and the FamilyMart stores within 800 m of it
SUN = (139.7196, 35.7292)
SUN_FM = [(x, y) for ch, x, y, _ in stores_within(*SUN, 800) if ch == 'familymart']

# --- decisions
QUESTION = '東京で一番、コンビニに支配された町は？'
OPEN_CAM = {'center': [139.725, 35.70], 'zoom': 11.2, 'pitch': 60, 'bearing': -10}  # the opening's last cut ends here
RANK_CAM = {'center': [139.7105, 35.7115], 'zoom': 12.35, 'pitch': 56, 'bearing': -12}
TOP_CAM = {'center': [TX + 0.0045, TY], 'zoom': 15.5, 'pitch': 35, 'bearing': -10}  # scenes/make_scenes.py, scene 8
# rank tags: (town, text, label offset, when in its line as a share of the line)
RANKS = [('歌舞伎町一丁目', '4位 歌舞伎町一丁目 32店', [-330, -60], 2, 0.62),
         ('東池袋三丁目', '4位 東池袋三丁目 32店', [330, -170], 2, 0.86),
         ('池袋二丁目', '3位 池袋二丁目 33店', [-330, -250], 3, 0.12),
         ('歌舞伎町二丁目', '2位 歌舞伎町二丁目 34店', [-330, -210], 3, 0.58)]
Q_OFFSET = [60, -330]
NAME_AT = 0.42      # share of line 4 by which 「東池袋一丁目」 has been said
DOWN = (0.45, 0.80)  # share of line 4 over which the camera drops to the peak
FM_AT = 0.55        # share of line 6 at which 「二十三店が、ファミリーマート」 is said
PHOTO_TOP = 44      # サンシャイン60通り, in 東池袋一丁目
CLUES = [(21, 'ファミリーマートは、西武百貨店の流れから生まれた', '西武池袋本店'),
         (28, 'ファミリーマートの本社は、2019年までサンシャイン60に', 'サンシャイン60'),
         (18, '西武線の駅には、トモニーというファミリーマート', '東久留米駅のトモニー'),
         (49, 'ファミリーマートは、2010年に am/pm と合併', 'am/pm の店 (2010年)')]
SHORT = ['西武から生まれた', '本社がサンシャイン60にあった', '西武線の駅のトモニー', 'am/pm との合併']
END_CAM = {'center': [139.7063, 35.7300], 'zoom': 15.1, 'pitch': 35, 'bearing': 0}  # Sunshine 60 on the right half
TAG = '#ffffff'  # rank and clue tags: white, as the opening's tags; yellow only for the one to look at
PHOTO_Q = 2  # 池袋駅東口, while line 9 asks why
NOTE = '町の名前は、マスの真ん中が入る町。1つの町にマスがいくつもあるときは、一番多いマスの数'

lab = lambda name: T[name]['at']
shots = []


def frac(D):
    return lambda s: round(min(1, max(0, s / D)), 4)


# --- shot 1: the opening's question over the raised wards, then the countdown from 4位 to 2位 (lines 0-3)
A = L[:4]
at, end = timeline(A)
D1 = round(end + 0.6, 2)
f = frac(D1)
t_move0, t_move1 = at[1][1] + 0.2, at[2][0] + 1.6
t_q = t_move1 - 0.3
shot1 = {'duration': D1, 'ease': 'linear', 'keys': [
    {'t': 0, **OPEN_CAM, 'bearing': 0}, {'t': f(t_move0), **OPEN_CAM},
    {'t': f(t_move1), **RANK_CAM}, {'t': 1, **RANK_CAM, 'zoom': RANK_CAM['zoom'] + 0.08}],
    'lines': line_specs(A, at), 'overlays': [
    {**CELLS, 'show': ALL},
    {'type': 'chapter', 'text': QUESTION, 'show': [f(0.3), f(at[1][1] + 0.2)]},
    {'type': 'label', 'at': lab('東池袋一丁目'), 'text': '？', 'style': 'tag', 'color': ACCENT, 'offset': Q_OFFSET, 'leader': True,
     'show': [f(t_q), 1]},
    {'type': 'note', 'text': NOTE, 'show': [f(at[2][0]), 1]}]}
for town, text, off, li, share in RANKS:
    shot1['overlays'].append({'type': 'label', 'at': lab(town), 'text': text, 'style': 'tag', 'color': TAG, 'offset': off, 'leader': True,
                              'show': [f(at[li - 0][0] + A[li]['sec'] * share), 1]})
shots.append(shot1)

# --- shot 2: 1位 東池袋一丁目; down to its reach, 35 stores, then only the 23 FamilyMart ones (lines 4-7)
B = L[4:8]
at, end = timeline(B)
D2 = round(end + 0.8, 2)
f = frac(D2)
t_name = at[0][0] + B[0]['sec'] * NAME_AT
t_d0, t_d1 = at[0][0] + B[0]['sec'] * DOWN[0], at[0][0] + B[0]['sec'] * DOWN[1]
t_dots = t_d1
t_fm = at[2][0] + B[2]['sec'] * FM_AT
ov = [{**CELLS, 'legend': False, 'show': [0, f(t_d0 + 0.25 * (t_d1 - t_d0))], 'fade': 0.04}]
for town, text, off, _, _ in RANKS:
    ov.append({'type': 'label', 'at': lab(town), 'text': text, 'style': 'tag', 'color': TAG, 'offset': off, 'leader': True, 'enter': 'none',
               'show': [0, f(t_d0)]})
ov += [{'type': 'label', 'at': lab('東池袋一丁目'), 'text': '？', 'style': 'tag', 'color': ACCENT, 'offset': Q_OFFSET, 'leader': True,
        'enter': 'none', 'show': [0, f(at[0][0] + 0.6)]},
       {'type': 'label', 'at': lab('東池袋一丁目'), 'text': '1位 東池袋一丁目 35店', 'style': 'tag', 'color': ACCENT, 'offset': Q_OFFSET,
        'leader': True, 'show': [f(at[0][0] + 0.8), f(t_d0 + 0.4)]},
       {'type': 'polygon', 'coords': RING, 'fill': '#ffffff', 'fillOpacity': 0.14, 'outline': '#ffffff', 'width': 4,
        'show': [f(t_dots - 0.3), 1]},
       {'type': 'label', 'at': pt(TX, TY), 'text': '東池袋一丁目', 'offset': [0, -250], 'leader': True, 'show': [f(t_dots), 1]}]
POP = 0.05  # seconds between store pops
for i, (ch, x, y) in enumerate(STORES):
    d = dot(x, y, COL.get(ch, COL['other']), 15, show=[f(t_dots + POP * i), 1 if ch == 'familymart' else f(t_fm)])
    ov.append(d)
ov += [{'type': 'counter', 'screen': [70, 110], 'caption': '歩いて5分で行けるコンビニ', 'value': 35, 'unit': '店', 'scale': 1.25,
        'countUp': [f(t_dots), f(t_dots + POP * 34)], 'countEase': 'linear', 'show': [f(t_dots - 0.2), 1]},
       {'type': 'counter', 'screen': [70, 360], 'caption': 'うちファミリーマート', 'value': 23, 'unit': '店',
        'countUp': [f(t_fm), f(t_fm + 0.9)], 'countEase': 'linear', 'show': [f(t_fm - 0.2), 1]},
       photo(PHOTO_TOP, 'サンシャイン60通り', show=[f(at[1][0]), 1])]
ov += legend(x=200, y=640, show=[f(t_dots), 1])
shots.append({'duration': D2, 'ease': 'linear', 'keys': [
    {'t': 0, **RANK_CAM, 'zoom': RANK_CAM['zoom'] + 0.08}, {'t': f(t_d0), **RANK_CAM, 'zoom': RANK_CAM['zoom'] + 0.2},
    {'t': f(t_d1), **TOP_CAM}, {'t': 1, **TOP_CAM, 'zoom': TOP_CAM['zoom'] + 0.15, 'bearing': TOP_CAM['bearing'] - 4}],
    'tint': 0.3, 'lines': line_specs(B, at), 'overlays': ov})

# --- shot 3: the top 15 towns; Ikebukuro's five in yellow (line 8)
C = L[8:9]
at, end = timeline(C)
D3 = round(end + 0.8, 2)
f = frac(D3)
names = [r[2] for r in TOWNS]
shots.append({'duration': D3, 'from': {**TOKYO, 'zoom': 10.5}, 'to': {**TOKYO, 'zoom': 10.6}, 'tint': 0.78,
              'vfxIn': {'type': 'swipe', 'duration': 0.5}, 'lines': line_specs(C, at), 'overlays': [
    {'type': 'bars', 'labels': names, 'values': [[r[3] for r in TOWNS]], 'highlight': [names.index(n) for n in ike],
     'caption': '歩いて5分で行けるコンビニが多い町', 'showValues': True, 'unit': '店', 'screen': [820, 110], 'width': 1030, 'height': 880,
     'show': ALL},
    {'type': 'counter', 'screen': [70, 300], 'caption': '上位15の町のうち、池袋の町', 'value': len(ike), 'unit': 'つ', 'scale': 1.25,
     'countUp': [f(at[0][0] + C[0]['sec'] * 0.5), f(at[0][0] + C[0]['sec'] * 0.5 + 0.8)], 'countEase': 'linear',
     'show': [f(at[0][0] + C[0]['sec'] * 0.45), 1]},
    {'type': 'note', 'text': NOTE, 'show': ALL}]})

# --- shots 4 and 5: the four clues, two photo cards a cut (lines 9-11, 12-13)
HEAD = '池袋にファミリーマートが多い理由の手がかり'
for k, (lines, clues) in enumerate(((L[9:12], CLUES[:2]), (L[12:14], CLUES[2:]))):
    at, end = timeline(lines)
    D = round(end + 0.6, 2)
    f = frac(D)
    first = 1 if k == 0 else 0  # in the first cut, line 9 only names the four clues
    ov = [{'type': 'label', 'screen': [960, 90], 'text': HEAD, 'style': 'tag', 'color': TAG, 'show': ALL, **({'enter': 'none'} if k else {})}]
    if k == 0:
        ov.append(photo(PHOTO_Q, '池袋駅の東口', screen=(530, 190), width=860, height=620, show=[0, f(at[1][0] - 0.3)]))
    for j, (n, cap, _) in enumerate(clues):
        ov.append(photo(n, cap, screen=(70 + 920 * j, 190), width=860, height=620, show=[f(at[first + j][0] - 0.1), 1]))
    shots.append({'duration': D, 'from': END_CAM, 'to': {**END_CAM, 'zoom': END_CAM['zoom'] + 0.1}, 'tint': 0.85,
                  'vfxIn': {'type': 'crossfade', 'duration': 0.5}, 'lines': line_specs(lines, at), 'overlays': ov})

# --- shot 6: the clues reach only so far; FamilyMart keeps opening round Sunshine 60 (lines 14-15)
E = L[14:16]
at, end = timeline(E)
D6 = round(end + 1.0, 2)
f = frac(D6)
ov = [{'type': 'label', 'screen': [420, 150 + 80 * i], 'text': f'{s} … つながりはある', 'style': 'tag', 'color': TAG, 'show': [f(0.3 + 0.2 * i), 1]}
      for i, s in enumerate(SHORT)]
ov.append({'type': 'label', 'screen': [420, 520], 'text': '「だから多い」の証拠は見つかっていない', 'style': 'tag', 'color': ACCENT,
           'show': [f(at[0][0] + E[0]['sec'] * 0.7), 1]})
t_s = at[1][0]
ov += [{'type': 'label', 'at': pt(*SUN), 'text': 'サンシャイン60 (2019年までファミリーマートの本社)', 'offset': [-260, -230], 'leader': True,
        'show': [f(t_s), 1]}]
ov += [dot(x, y, COL['familymart'], 16, show=[f(t_s + 0.5 + 0.03 * i), 1]) for i, (x, y) in enumerate(SUN_FM)]
ov += legend(('familymart',), x=420, y=640, show=[f(t_s + 0.4), 1])
shots.append({'duration': D6, 'from': END_CAM, 'to': {**END_CAM, 'zoom': END_CAM['zoom'] + 0.25, 'bearing': END_CAM['bearing'] + 8},
              'tint': 0.35, 'vfxIn': {'type': 'crossfade', 'duration': 0.6}, 'lines': line_specs(E, at), 'overlays': ov})

write(8, shots, credits=['写真：Wikimedia Commons (作者とライセンスは写真の隅)'])
