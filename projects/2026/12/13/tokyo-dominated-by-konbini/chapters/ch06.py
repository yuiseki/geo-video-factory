"""Chapter 6, 小さな駅の、壮絶な出店バトル (scripts/script.md): the opening's 100 m circle, now named 祐天寺駅; against 田町;
北綾瀬 and 青砥; 西葛西 against 渋谷 and 池袋; the closest rivals at 旗の台 (11 m); the 56 pairs within 30 m; pairs in one building.

Stores are the five AllThePlaces chains in the 23 wards (atpw5, the table walk5_battle.py counted), riders are S12 (FY2024)
as in results/walk5_battle_spots.csv and results/walk5_battle.md. Every number on screen is read from there and checked
against what the narration says.
"""
import re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import *

# --- decisions (retake here)
PH_YUTENJI = 101      # Yutenji-STA Central-Gate (the approved scene's photo)
PH_YUTENJI2 = 102     # Yutenji-STA South-Gate (the left card against 田町)
PH_TAMACHI = 90       # Tamachi station, Mita entrance / west entrance
PH_KITAAYASE = 106    # Kita-ayase station building
PH_HATANODAI = 124    # Hatanodai station east exit
PAD_END = 0.9         # seconds after the last line of a shot
LEGEND_XY = (200, 640)
IN_BUILDING = [('新宿ワシントンホテル', '新宿ワシントンホテル店', '新宿ワシントンホテルビル'),
               ('京橋エドグラン', '京橋エドグラン', '京橋エドグランフロアスリー'),
               ('東京ミッドタウン八重洲', '東京ミッドタウン八重洲', '東京ミッドタウン八重洲／Ｓ店')]

L = narration(6)
assert len(L) == 10, [l['text'] for l in L]


# --- data
def near(x, y, r):
    """[(chain, lon, lat)] of the 23-ward stores (atpw5) within r metres of a point."""
    return db().sql(f"""select chain, ST_X(g), ST_Y(g) from atpw5
      where ST_DWithin(ST_Transform(g,'EPSG:4326','EPSG:6677'),{in6677(x, y)},{r}) order by ST_Y(g) desc""").fetchall()


spots = {}
for r in rows('walk5_battle_spots.csv'):  # best spot first; keep the first of each station
    if r['station']:
        spots.setdefault(r['station'], r)
def spot(station, n, riders_man):
    r = spots[station]
    x, y = float(r['lon']), float(r['lat'])
    st = near(x, y, 100)
    assert int(r['n']) == n == len(st), (station, r['n'], len(st))
    assert round(float(r['riders']) / 1e4, 1) == riders_man, (station, r['riders'])
    return x, y, st, float(r['riders'])


YX, YY, Y_ST, Y_RIDERS = spot('祐天寺', 6, 3.0)   # 「三万人ほど」「六店」
TX, TY, T_ST, T_RIDERS = spot('田町', 7, 25.2)    # 「七店」
assert round(T_RIDERS / Y_RIDERS) == 8             # 「祐天寺の八倍」
KX, KY, K_ST, K_RIDERS = spot('北綾瀬', 5, 4.3)    # 「どちらも、百メートルの中に、五店」
AX, AY, A_ST, A_RIDERS = spot('青砥', 5, 4.9)

# radius 150 m: the spots of walk5_battle.md (the csv holds only the 100 m ones)
md = (P / 'results' / 'walk5_battle.md').read_text(encoding='utf-8')
sec150 = md.split('## 半径 150 m')[1].split('###')[0]
spot150 = {m[2]: (int(m[1]), float(m[4]), float(m[3])) for m in
           re.finditer(r'- \S+?: (\d+) 店 .*?、(\S+?)駅 \(1 日の乗降 [\d,]+ 人\)、中心 ([\d.]+),([\d.]+)', sec150)}
def spot150_of(station, n):
    k, x, y = spot150[station]
    st = near(x, y, 150)
    assert k == n == len(st), (station, k, len(st))
    return x, y, st


NX, NY, N_ST = spot150_of('西葛西', 10)   # 「百五十メートルの中に、十店」
spot150_of('渋谷', 10)                     # 「渋谷や池袋と、同じ数」
spot150_of('池袋', 10)
N_RIDERS = float(spots['西葛西']['riders'])
riders = {r['station']: float(r['riders']) for r in rows('walk5_battle_spots.csv') if r['station']}
SHIBUYA, IKEBUKURO = riders['渋谷'], riders['池袋']
assert round(SHIBUYA / N_RIDERS) == 30   # 「渋谷の三十分の一」

# rival pairs: different chains, within 30 m (rounded, as walk5_battle.py) -> 56; the closest apart from one building is 旗の台
pairs = db().sql("""with s as (select row_number() over () id, chain, branch, g g4, ST_Transform(g,'EPSG:4326','EPSG:6677') g from atpw5)
  select a.chain, a.branch, b.chain, b.branch, round(ST_Distance(a.g,b.g)) d, (ST_X(a.g4)+ST_X(b.g4))/2, (ST_Y(a.g4)+ST_Y(b.g4))/2
  from s a join s b on a.id<b.id and a.chain<>b.chain and ST_DWithin(a.g,b.g,31) where round(ST_Distance(a.g,b.g)) <= 30""").fetchall()
assert len(pairs) == 56, len(pairs)   # 「五十六組」
store = lambda branch: db().sql(f"select chain, ST_X(g), ST_Y(g) from atpw5 where branch='{branch}'").fetchall()[0]
H_FM, H_SE = store('旗の台二丁目店'), store('品川旗の台駅前')
assert (H_FM[0], H_SE[0]) == ('familymart', 'seven')
H_D = next(p[4] for p in pairs if {p[1], p[3]} == {'旗の台二丁目店', '品川旗の台駅前'})
assert H_D == 11   # 「十一メートル」
HX, HY = (H_FM[1] + H_SE[1]) / 2, (H_FM[2] + H_SE[2]) / 2
BLD = [(name, store(a), store(b)) for name, a, b in IN_BUILDING]
assert [c for c in (BLD[0][1][0], BLD[0][2][0])] == ['familymart', 'lawson']   # 「ファミリーマートとローソンが、両方」
WX, WY = (BLD[0][1][1] + BLD[0][2][1]) / 2, (BLD[0][1][2] + BLD[0][2][2]) / 2


# --- helpers
def timed(lines, pad=PAD_END):
    at, end = timeline(lines)
    D = round(end + pad, 2)
    return at, D, (lambda s: round(min(1, max(0, s / D)), 4))


def when(lines, at, i, s, after=False):
    """Seconds into the shot when line i reaches the words s (by their place in the text)."""
    t = lines[i]['text']
    k = t.index(s) + (len(s) if after else 0)
    return round(at[i][0] + lines[i]['sec'] * k / len(t), 2)


def stores(st, f, t0, step=0.18, r=9):
    return [dot(x, y, COL.get(ch, COL['other']), r, show=[f(t0 + step * i), 1]) for i, (ch, x, y) in enumerate(st)]


def legend_tags(enter=True):
    tags = legend(x=LEGEND_XY[0], y=LEGEND_XY[1])
    return tags if enter else [{**t, 'enter': 'none'} for t in tags]


shots = []

# 1. the opening's cut, then its name: the 100 m circle draws, six stores pop and are counted; 祐天寺駅, its riders, its gate
A = L[0:2]
at, D, f = timed(A)
t_pop = 0.9
t_name = when(A, at, 0, '祐天寺駅')
t_riders = when(A, at, 1, '一日の')
CAM_A = {'center': [YX, YY], 'zoom': 17.0, 'pitch': 20, 'bearing': 0}
CAM_A2 = {'center': [YX + 0.0011, YY], 'zoom': 17.4, 'pitch': 32, 'bearing': 8}
shots.append({'duration': D, 'from': CAM_A, 'to': CAM_A2, 'ease': 'smooth', 'lines': line_specs(A, at), 'overlays': [
    {'type': 'line', 'coords': circle(YX, YY, 100), 'color': '#ffffff', 'width': 5, 'draw': [f(0.2), f(t_pop - 0.2)], 'show': ALL},
    *stores(Y_ST, f, t_pop),
    {'type': 'counter', 'screen': [70, 110], 'caption': '半径100mのコンビニ', 'value': 6, 'unit': '店',
     'countUp': [f(t_pop), f(t_pop + 0.18 * 5)], 'countEase': 'linear', 'show': [f(t_pop - 0.3), 1]},
    *legend_tags(),
    {'type': 'label', 'at': pt(YX, YY), 'text': '祐天寺駅', 'offset': [0, -170], 'leader': True, 'show': [f(t_name - 0.2), 1]},
    {'type': 'counter', 'screen': [70, 330], 'caption': '祐天寺駅の1日の乗り降り', 'value': 3.0, 'decimals': 1, 'unit': '万人',
     'countUp': [f(t_riders), f(t_riders + 1.2)], 'show': [f(t_riders - 0.2), 1]},
    photo(PH_YUTENJI, '祐天寺駅の改札', show=[f(t_name + 0.4), 1])]})

# 2. against 田町駅の三田口: the bars move from riders (8 times) to stores within 100 m (6 and 7)
B = L[2:3]
at, D, f = timed(B)
t_step = when(B, at, 0, 'それでも')
shots.append({'duration': D, 'from': {**TOKYO, 'center': [139.72, 35.64], 'zoom': 12.5}, 'to': {**TOKYO, 'center': [139.72, 35.64], 'zoom': 12.7},
              'tint': 0.78, 'vfxIn': {'type': 'swipe', 'duration': 0.5}, 'lines': line_specs(B, at), 'overlays': [
    photo(PH_YUTENJI2, '祐天寺駅', screen=(150, 70), width=760, height=430, show=[f(0.1), 1]),
    photo(PH_TAMACHI, '田町駅の三田口', screen=(1010, 70), width=760, height=430, show=[f(0.5), 1]),
    {'type': 'bars', 'labels': ['祐天寺駅', '田町駅の三田口'], 'values': [[Y_RIDERS / 1e4, T_RIDERS / 1e4], [len(Y_ST), len(T_ST)]],
     'sort': False, 'highlight': [0], 'normalize': True, 'showValues': True, 'decimals': 1,
     'steps': [round(t_step - 0.6, 2)], 'stepSec': 1.3, 'stepCaptions': ['1日の乗り降り (万人)', '半径100mのコンビニ (店)'],
     'screen': [150, 630], 'width': 1620, 'height': 310, 'show': [f(0.9), 1]}]})

# 3. back at 祐天寺, lower: a small raised line among low houses, the stores round its exits
C = L[3:4]
at, D, f = timed(C)
t_ring = when(C, at, 0, '店は')
CAM_C = {'center': [YX, YY], 'zoom': 17.6, 'pitch': 50, 'bearing': -30}
shots.append({'duration': D, 'from': CAM_C, 'to': {**CAM_C, 'zoom': 17.8, 'pitch': 58, 'bearing': 15}, 'ease': 'smooth',
              'vfxIn': {'type': 'crossfade', 'duration': 0.5}, 'lines': line_specs(C, at), 'overlays': [
    {'type': 'line', 'coords': circle(YX, YY, 100), 'color': '#ffffff', 'width': 5, 'show': ALL},
    *stores(Y_ST, f, t_ring),
    *legend_tags(),
    {'type': 'label', 'at': pt(YX, YY), 'text': '祐天寺駅', 'offset': [0, -190], 'leader': True, 'show': [f(0.6), 1]}]})

# 4. 北綾瀬 then 青砥: the camera hops between the two circles; five stores each
E4 = L[4:5]
at, D, f = timed(E4)
t_a = when(E4, at, 0, '京成線')
t_both = when(E4, at, 0, 'どちらも')
CAM_K = {'center': [KX + 0.0011, KY], 'zoom': 17.4, 'pitch': 30, 'bearing': 0}
CAM_A_ = {'center': [AX + 0.0011, AY], 'zoom': 17.4, 'pitch': 30, 'bearing': 0}
mid = {'center': [(KX + AX) / 2, (KY + AY) / 2], 'zoom': 14.4, 'pitch': 20, 'bearing': 0}
go0, go1 = t_a - 0.3, t_a + 1.1  # hop while 青砥 is named
shots.append({'duration': D, 'keys': [{'t': 0, **CAM_K}, {'t': f(go0), **CAM_K}, {'t': f((go0 + go1) / 2), **mid},
                                      {'t': f(go1), **CAM_A_}, {'t': 1, **CAM_A_, 'zoom': 17.55}], 'ease': 'linear',
              'vfxIn': {'type': 'zoom-blur', 'duration': 0.6}, 'lines': line_specs(E4, at), 'overlays': [
    {'type': 'line', 'coords': circle(KX, KY, 100), 'color': '#ffffff', 'width': 5, 'show': ALL},
    {'type': 'line', 'coords': circle(AX, AY, 100), 'color': '#ffffff', 'width': 5, 'show': ALL},
    *stores(K_ST, f, 0.5, 0.0), *stores(A_ST, f, 0.5, 0.0),
    *legend_tags(enter=False),
    {'type': 'label', 'at': pt(KX, KY), 'text': '北綾瀬駅', 'offset': [0, -170], 'leader': True, 'show': [f(0.6), f(go0 + 0.2)]},
    {'type': 'label', 'at': pt(AX, AY), 'text': '青砥駅', 'offset': [0, -170], 'leader': True, 'show': [f(go1), 1]},
    {'type': 'counter', 'screen': [70, 110], 'caption': '半径100mのコンビニ', 'value': 5, 'unit': '店', 'show': [f(0.3), 1]},
    {'type': 'counter', 'screen': [70, 330], 'caption': '北綾瀬駅の1日の乗り降り', 'value': round(K_RIDERS / 1e4, 1), 'decimals': 1,
     'unit': '万人', 'show': [f(0.8), f(go0 + 0.2)]},
    {'type': 'counter', 'screen': [70, 330], 'caption': '青砥駅の1日の乗り降り', 'value': round(A_RIDERS / 1e4, 1), 'decimals': 1,
     'unit': '万人', 'show': [f(go1), 1]},
    photo(PH_KITAAYASE, '北綾瀬駅', show=[f(1.0), f(go0 + 0.2)])]})

# 5. 西葛西: 150 m, ten stores; the bars against 渋谷 and 池袋 move from riders (30 times) to stores (the same ten)
F5 = L[5:6]
at, D, f = timed(F5)
t_bars = when(F5, at, 0, '乗り降りは')
t_same = when(F5, at, 0, '渋谷や池袋と')
CAM_N = {'center': [NX + 0.0012, NY], 'zoom': 16.9, 'pitch': 25, 'bearing': 0}
names150 = ['西葛西駅', '渋谷駅', '池袋駅']
shots.append({'duration': D, 'from': CAM_N, 'to': {**CAM_N, 'zoom': 17.05, 'bearing': 6}, 'vfxIn': {'type': 'zoom-blur', 'duration': 0.6},
              'lines': line_specs(F5, at), 'overlays': [
    {'type': 'line', 'coords': circle(NX, NY, 150), 'color': '#ffffff', 'width': 5, 'draw': [f(0.2), f(1.0)], 'show': ALL},
    *stores(N_ST, f, 1.1, 0.15),
    *legend_tags(enter=False),
    {'type': 'label', 'at': pt(NX, NY), 'text': '西葛西駅', 'offset': [0, -230], 'leader': True, 'show': [f(0.8), 1]},
    {'type': 'counter', 'screen': [70, 110], 'caption': '半径150mのコンビニ', 'value': len(N_ST), 'unit': '店',
     'countUp': [f(1.1), f(1.1 + 0.15 * 9)], 'countEase': 'linear', 'show': [f(0.8), 1]},
    {'type': 'counter', 'screen': [70, 330], 'caption': '西葛西駅の1日の乗り降り', 'value': round(N_RIDERS / 1e4, 1), 'decimals': 1,
     'unit': '万人', 'show': [f(t_bars - 0.6), 1]},
    {'type': 'bars', 'labels': names150, 'values': [[N_RIDERS / 1e4, SHIBUYA / 1e4, IKEBUKURO / 1e4], [len(N_ST), 10, 10]],
     'sort': False, 'highlight': [0], 'normalize': True, 'showValues': True, 'decimals': 1,
     'steps': [round(t_same - t_bars + 0.3, 2)], 'stepSec': 1.3, 'stepCaptions': ['1日の乗り降り (万人)', '半径150mのコンビニ (店)'],
     'screen': [1100, 120], 'width': 760, 'height': 460, 'show': [f(t_bars), 1]}]})

# 6. the question, flying from the wards down to 旗の台
G6 = L[6:7]
at, D, f = timed(G6, 0.3)
CAM_H = {'center': [HX, HY], 'zoom': 19.0, 'pitch': 35, 'bearing': -20}
shots.append({'duration': D, 'from': {**TOKYO, 'center': [139.70, 35.64], 'zoom': 11.3}, 'to': CAM_H, 'path': 'fly',
              'vfxIn': {'type': 'crossfade', 'duration': 0.6}, 'lines': line_specs(G6, at), 'overlays': [*legend_tags()]})

# 7. 旗の台: FamilyMart and 7-Eleven, 11 m across one street
H7 = L[7:8]
at, D, f = timed(H7)
t_two = when(H7, at, 0, 'ファミリーマートと')
t_m = when(H7, at, 0, '十一メートル')
shots.append({'duration': D, 'from': CAM_H, 'to': {**CAM_H, 'zoom': 19.3, 'pitch': 45, 'bearing': 5}, 'ease': 'smooth',
              'lines': line_specs(H7, at), 'overlays': [
    *legend_tags(enter=False),
    {'type': 'label', 'at': pt(HX, HY), 'text': '旗の台駅の前', 'offset': [0, -220], 'leader': True, 'show': [f(0.4), 1]},
    dot(H_FM[1], H_FM[2], COL['familymart'], 3.5, show=[f(t_two), 1]),
    dot(H_SE[1], H_SE[2], COL['seven'], 3.5, show=[f(t_two + 0.7), 1]),
    {'type': 'line', 'coords': [pt(H_FM[1], H_FM[2]), pt(H_SE[1], H_SE[2])], 'color': ACCENT, 'width': 6,
     'draw': [f(t_m - 0.3), f(t_m + 0.8)], 'show': [f(t_m - 0.3), 1]},
    {'type': 'counter', 'screen': [70, 110], 'caption': 'ファミリーマートとセブン-イレブンの間', 'value': int(H_D), 'unit': 'm',
     'countUp': [f(t_m - 0.3), f(t_m + 0.8)], 'countEase': 'linear', 'show': [f(t_m - 0.5), 1]},
    photo(PH_HATANODAI, '旗の台駅の東口', show=[f(1.0), 1])]})

# 8. out to the 23 wards: the 56 pairs of rival stores within 30 m pop in, counted
I8 = L[8:9]
at, D, f = timed(I8)
t_out = 0.8
order = sorted(pairs, key=lambda p: p[5])  # west to east
step = 2.2 / len(order)
WARDS = {**TOKYO, 'zoom': 10.55}
shots.append({'duration': D, 'from': {**WARDS, 'zoom': 10.4}, 'to': WARDS,
              'vfxIn': {'type': 'zoom-blur', 'duration': 0.6}, 'lines': line_specs(I8, at), 'overlays': [
    *[{'type': 'polygon', 'coords': rg, 'fill': '#ffffff', 'fillOpacity': 0.0, 'outline': '#ffffff', 'width': 1.5, 'show': [f(t_out - 0.6), 1]}
      for _, rg, _ in ward_parts()],
    *[dot(p[5], p[6], '#ffffff', 320, outline='#16161d', show=[f(t_out + step * i), 1]) for i, p in enumerate(order)],
    {'type': 'counter', 'screen': [70, 110], 'caption': '違うチェーンの店が30m以内に並ぶ組', 'value': len(pairs), 'unit': '組',
     'countUp': [f(t_out), f(t_out + 2.2)], 'countEase': 'linear', 'show': [f(t_out - 0.3), 1]}], 'tint': 0.2})

# 9. pairs inside one building: three cards; the map is 新宿ワシントンホテル with its two stores
J9 = L[9:10]
at, D, f = timed(J9, 1.4)
t_w = when(J9, at, 0, '新宿ワシントンホテル')
CAM_W = {'center': [WX - 0.0012, WY], 'zoom': 18.6, 'pitch': 35, 'bearing': 0}
cards = []
for i, (name, a, b) in enumerate(BLD):
    t = (t_w - 0.2) if i == 0 else (t_w + 1.6 + 0.4 * i)
    y = 230 + 230 * i
    cards += [{'type': 'label', 'screen': [330, y], 'text': name, 'style': 'tag', 'color': '#ffffff', 'show': [f(t), 1]},
              {'type': 'label', 'screen': [180, y + 72], 'text': NAME[a[0]], 'style': 'tag', 'color': COL[a[0]], 'show': [f(t + 0.2), 1]},
              {'type': 'label', 'screen': [500, y + 72], 'text': NAME[b[0]], 'style': 'tag', 'color': COL[b[0]], 'show': [f(t + 0.3), 1]}]
shots.append({'duration': D, 'from': CAM_W, 'to': {**CAM_W, 'zoom': 18.8, 'bearing': 10}, 'tint': 0.2,
              'vfxIn': {'type': 'zoom-blur', 'duration': 0.6}, 'lines': line_specs(J9, at), 'overlays': [
    {'type': 'label', 'screen': [330, 120], 'text': '同じ建物の中で向かい合う店', 'style': 'tag', 'color': '#16161d', 'show': [f(0.3), 1]},
    *cards,
    dot(BLD[0][1][1], BLD[0][1][2], COL['familymart'], 4, show=[f(t_w + 0.3), 1]),
    dot(BLD[0][2][1], BLD[0][2][2], COL['lawson'], 4, show=[f(t_w + 0.5), 1]),
    {'type': 'label', 'at': pt(WX, WY), 'text': '新宿ワシントンホテル', 'offset': [0, -200], 'leader': True, 'show': [f(t_w), 1]}]})

write(6, shots)
