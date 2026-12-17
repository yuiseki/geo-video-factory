"""Chapter 1, 3 分で 3 社: 物差しは徒歩 5 分 (scripts/script.md).

Opens as the opening's first cut (three storefront photos, 代々木一丁目, 2020-10-15 14:15, 14:17, 14:18), then the cards
go to the stores on the aerial photo, the 159 m from the FamilyMart to the Lawson is drawn, and the measure is set up:
8,210 cells of 250 m, the walking 5-minute reach of the cell by 代々木駅's north exit (14 stores), the cells by store count
(median 3) and the 94 % of residents with at least one store within the walk.

The Seven-Eleven in photo 53 is not matched to an AllThePlaces store for sure (渋谷代々木１丁目 is only the likely one),
so its card points at that store but no distance to it is ever drawn or shown.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import *

L = narration(1)
assert len(L) == 11, [l['text'] for l in L]

# --- decisions
PHOTOS = [  # (photo no., the opening's caption, the name revealed now, st5 id of the store it shows)
    (12, '14時15分', 'ファミリーマート', 12284),
    (53, '14時17分', 'セブン-イレブン', 41269),  # likely store only: never show a distance to it
    (91, '14時18分', 'ローソン', 21990),
]
FM_ID, LAWSON_ID = 12284, 21990
YOYOGI_CELL = '5339452611'  # the 250 m cell by 代々木駅's north exit
Y1 = {**TOKYO, 'center': [139.7015, 35.6845], 'zoom': 16.2}  # the opening's first cut
CAM_CARDS = {'center': [139.7003, 35.6843], 'zoom': 16.95, 'pitch': 0, 'bearing': 0}  # cards on the left, stores right of centre
CAM_AROUND = {'center': [139.7003, 35.6843], 'zoom': 15.9, 'pitch': 0, 'bearing': 0}
AROUND_R = 320  # metres around the FamilyMart-Lawson midpoint for "違うチェーンのコンビニに、いくつも"
CARD = dict(x=50, y0=30, dy=340, w=560, h=320)
OPENING_HOLD = 2.2  # seconds of the opening's look before the first word

# --- data, checked against what the narration says
s = {i: db().sql(f"select chain, ST_X({to4326('g')}), ST_Y({to4326('g')}) from st5 where id={i}").fetchall()[0] for i in (12284, 41269, 21990)}
assert [s[i][0] for i in (12284, 41269, 21990)] == ['familymart', 'seven', 'lawson']
d_fl = db().sql(f"select ST_Distance(a.g,b.g) from st5 a, st5 b where a.id={FM_ID} and b.id={LAWSON_ID}").fetchall()[0][0]
assert 155 < d_fl < 165, d_fl  # 「百六十メートルほど」
D_FL = round(d_fl)
n_cells, median_n, share = db().sql("select count(*), quantile_disc(n,0.5), sum(pop) filter (where n>=1)/sum(pop) from walk5").fetchall()[0]
assert n_cells == 8210 and median_n == 3 and round(share * 100) == 94, (n_cells, median_n, share)  # 八千二百十個、三店、九十四パーセント
SHARE = round(share * 100)
cell = db().sql(f"select n, lon, lat from walk5 where key='{YOYOGI_CELL}'").fetchall()[0]
assert cell[0] == 14  # 「十四店」
reach_ring, (cx, cy), reach_st = reach(YOYOGI_CELL)
assert len(reach_st) == 14
hist = dict(db().sql("select n, count(*) from walk5 group by n").fetchall())
BAR_MAX = 10  # bars for 0..10 stores, then one for 11 or more
bar_labels = [f'{k}店' for k in range(BAR_MAX + 1)] + [f'{BAR_MAX + 1}店以上']
bar_values = [hist.get(k, 0) for k in range(BAR_MAX + 1)] + [sum(v for k, v in hist.items() if k > BAR_MAX)]
assert sum(bar_values) == 8210
n_stores = sum(int(r['stores']) for r in rows('walk5_wards.csv'))
assert n_stores == 5494, n_stores  # the note on screen
mx, my = (s[FM_ID][1] + s[LAWSON_ID][1]) / 2, (s[FM_ID][2] + s[LAWSON_ID][2]) / 2
around = stores_within(mx, my, AROUND_R)

FLAT = {**CELLS, 'extrude': False, 'opacity': 0.85}
GRID = {'type': 'choropleth', 'src': CELLS['src'], 'property': 'n', 'breaks': [0, 1000], 'colors': ['#4f8fc0', '#4f8fc0'], 'opacity': 0.55,
        'outline': '#ffffff', 'outlineWidth': 0.4, 'legend': False}


def frac(D):
    return lambda sec: round(min(1, max(0, sec / D)), 4)


def say_at(at, i, x):
    """Seconds into the shot at fraction x of line i (a rough place for a word in the line)."""
    a, b = at[i]
    return a + (b - a) * x


shots = []

# shot 1: the opening's first cut as it looked, silent: three cards wipe in over the darkened aerial photo
D1 = OPENING_HOLD
f = frac(D1)
shots.append({'duration': D1, 'from': Y1, 'to': {**Y1, 'zoom': 16.3}, 'tint': 0.75, 'lines': [], 'overlays': [
    photo(n, cap, screen=(70 + 600 * i, 250), width=560, height=470, show=[f(0.3 * i), 1])
    for i, (n, cap, _, _) in enumerate(PHOTOS)]})

# shot 2: the cards go to the stores and are named; then the 159 m from the FamilyMart to the Lawson
A = L[0:2]
at, end = timeline(A, start=0.6)
D2 = round(end + 0.5, 2)
f = frac(D2)
t_line = say_at(at, 1, 0.05)
ov = legend(x=1740, y=90, show=[f(0.4), 1])
for i, (n, cap, name, sid) in enumerate(PHOTOS):
    m = photo(n, f'{cap}　{name}', screen=(CARD['x'], CARD['y0'] + CARD['dy'] * i), width=CARD['w'], height=CARD['h'],
              show=[f(0.15 + 0.25 * i), 1])
    m.pop('motion')
    ov.append({**m, 'type': 'photo_marker', 'at': pt(s[sid][1], s[sid][2]), 'targetLabel': ''})
ov += [
    {'type': 'line', 'coords': [pt(*s[FM_ID][1:]), pt(*s[LAWSON_ID][1:])], 'color': ACCENT, 'width': 7,
     'draw': [f(t_line), f(t_line + 1.6)], 'show': [f(t_line), 1]},
    {'type': 'counter', 'screen': [1400, 760], 'caption': 'ファミリーマートからローソンまで', 'value': D_FL, 'unit': 'm',
     'countUp': [f(t_line), f(t_line + 1.6)], 'countEase': 'linear', 'show': [f(t_line - 0.2), 1]}]
shots.append({'duration': D2, 'from': {**Y1, 'zoom': 16.5}, 'to': CAM_CARDS, 'ease': 'smooth', 'tint': 0.15,
              'vfxIn': {'type': 'crossfade', 'duration': 0.5}, 'lines': line_specs(A, at), 'overlays': ov})

# shot 3: a little further out, the other stores around pop in, nearest first, in their chain colours
A = L[2:3]
at, end = timeline(A, start=0.4)
D3 = round(end + 0.6, 2)
f = frac(D3)
t0, t1 = say_at(at, 0, 0.25), say_at(at, 0, 0.9)
ov = [{**t, 'enter': 'none'} for t in legend(x=1740, y=90)]
for i, (ch, x, y, _) in enumerate(around):
    ov.append(dot(x, y, COL.get(ch, COL['other']), r=14, show=[f(t0 + (t1 - t0) * i / max(1, len(around) - 1)), 1]))
shots.append({'duration': D3, 'from': {**CAM_CARDS, 'zoom': 16.6}, 'to': CAM_AROUND, 'ease': 'smooth',
              'vfxIn': {'type': 'crossfade', 'duration': 0.4}, 'lines': line_specs(A, at), 'overlays': ov})

# shot 4: the question, then the one measure
A = L[3:5]
at, end = timeline(A, start=0.4)
D4 = round(end + 0.6, 2)
f = frac(D4)
shots.append({'duration': D4, 'from': CAM_AROUND, 'to': {**CAM_AROUND, 'zoom': 15.7}, 'lines': line_specs(A, at), 'overlays': [
    {'type': 'chapter', 'text': '歩いて行ける範囲に、コンビニは何軒ある？', 'show': [f(at[0][0]), f(at[1][0] - 0.2)]},
    {'type': 'chapter', 'kicker': 'この動画の物差し', 'text': '歩いて5分', 'show': [f(at[1][0] + 0.3), 1]}]})

# shot 5: the 23 wards cut into 250 m cells, flat and all alike; the count runs to 8,210
A = L[5:6]
at, end = timeline(A, start=0.5)
D5 = round(end + 0.5, 2)
f = frac(D5)
t0 = say_at(at, 0, 0.45)
shots.append({'duration': D5, 'from': {**TOKYO, 'zoom': 10.6}, 'to': TOKYO, 'ease': 'smooth',
              'vfxIn': {'type': 'crossfade', 'duration': 0.5}, 'lines': line_specs(A, at), 'overlays': [
    {**GRID, 'show': [f(0.3), 1], 'fade': 0.1},
    {'type': 'counter', 'screen': [70, 110], 'caption': '250メートル四方のマス', 'value': 8210, 'unit': '個',
     'countUp': [f(t0), f(at[0][1])], 'show': [f(t0 - 0.2), 1]}]})

# shot 6: one cell by 代々木駅's north exit; its walking 5-minute reach grows, the stores in it appear, the count runs to 14
A = L[6:9]
at, end = timeline(A, start=0.6)
D6 = round(end + 0.8, 2)
f = frac(D6)
cell_sq = [pt(cx - 1 / 640, cy - 1 / 960), pt(cx + 1 / 640, cy - 1 / 960), pt(cx + 1 / 640, cy + 1 / 960), pt(cx - 1 / 640, cy + 1 / 960),
           pt(cx - 1 / 640, cy - 1 / 960)]
g0, g1 = say_at(at, 0, 0.35), at[0][1]  # the reach grows while 「実際の道を歩いて五分で行ける範囲」 is said
STEPS = 8
ov = [{'type': 'polygon', 'coords': cell_sq, 'fill': '#ffffff', 'fillOpacity': 0.25, 'outline': '#ffffff', 'width': 3, 'show': [f(0.2), 1]},
      dot(cx, cy, '#ffffff', r=10, outline='#16161d', show=[f(0.2), 1])]
for k in range(1, STEPS + 1):
    sc = k / STEPS
    rg = [pt(cx + (x - cx) * sc, cy + (y - cy) * sc) for x, y in reach_ring]
    t_on = g0 + (g1 - g0) * (k - 1) / STEPS
    t_off = g0 + (g1 - g0) * k / STEPS
    last = k == STEPS
    ov.append({'type': 'polygon', 'coords': rg, 'fill': '#ffffff', 'fillOpacity': 0.14, 'outline': '#ffffff', 'width': 4,
               'show': [f(t_on), 1 if last else f(t_off + 0.05)], 'fade': 0.01})
p0, p1 = say_at(at, 1, 0.05), say_at(at, 1, 0.3)  # the stores appear with 「その範囲の中にある店を、数えています」
ov += [{**t, 'show': [f(p0 - 0.3), 1]} for t in legend(x=200, y=330)]
for i, (ch, x, y) in enumerate(reach_st):
    ov.append(dot(x, y, COL.get(ch, COL['other']), r=15, show=[f(p0 + (p1 - p0) * i / 13), 1]))
ov += [
    {'type': 'note', 'text': f'店の位置は AllThePlaces (2026-12-05 の取得分) の {n_stores:,} 店。NewDays、ポプラ、チェーンでない店は入っていない。'
                             '歩いて5分の範囲は OpenStreetMap の道から求めた。', 'show': [f(at[1][0]), f(at[2][0] - 0.1)]},
    {'type': 'counter', 'screen': [70, 110], 'caption': '代々木駅の北口のマスから歩いて5分のコンビニ', 'value': 14, 'unit': '店',
     'countUp': [f(at[2][0] + 0.3), f(at[2][1] - 0.2)], 'countEase': 'linear', 'show': [f(at[2][0]), 1]}]
CAM_CELL = {'center': [cx + 0.0016, cy - 0.0003], 'zoom': 15.75, 'pitch': 0, 'bearing': 0}
shots.append({'duration': D6, 'from': {**CAM_CELL, 'zoom': 15.4}, 'to': CAM_CELL, 'ease': 'smooth',
              'vfxIn': {'type': 'zoom', 'duration': 0.6}, 'lines': line_specs(A, at), 'overlays': ov})

# shot 7: every cell by its store count; the median, 3, in yellow
A = L[9:10]
at, end = timeline(A, start=0.5)
D7 = round(end + 0.8, 2)
f = frac(D7)
shots.append({'duration': D7, 'from': TOKYO, 'to': {**TOKYO, 'zoom': 10.45}, 'tint': 0.78,
              'vfxIn': {'type': 'swipe', 'duration': 0.5}, 'lines': line_specs(A, at), 'overlays': [
    {'type': 'bars', 'labels': bar_labels, 'values': [bar_values], 'sort': False, 'highlight': [3], 'showValues': True, 'unit': 'マス',
     'caption': '歩いて5分で行けるコンビニの数ごとの、マスの数', 'screen': [380, 60], 'width': 1000, 'height': 900, 'show': ALL},
    {'type': 'label', 'screen': [1660, 390], 'text': 'マスの真ん中の値は 3店', 'style': 'tag', 'color': ACCENT,
     'show': [f(say_at(at, 0, 0.6)), 1]}]})

# shot 8: the cells coloured flat by their count; 94 % of residents have a store within the walk
A = L[10:11]
at, end = timeline(A, start=0.5)
D8 = round(end + 1.2, 2)
f = frac(D8)
t0 = say_at(at, 0, 0.45)
shots.append({'duration': D8, 'from': {**TOKYO, 'zoom': 10.45}, 'to': {**TOKYO, 'zoom': 10.6}, 'ease': 'smooth',
              'vfxIn': {'type': 'crossfade', 'duration': 0.5}, 'lines': line_specs(A, at), 'overlays': [
    {**FLAT, 'legend': {**CELLS['legend'], 'position': 'top-right'}, 'show': ALL},
    {'type': 'counter', 'screen': [70, 110], 'caption': '歩いて5分にコンビニが1軒はある、23区に住む人', 'value': SHARE, 'unit': '%',
     'countUp': [f(t0), f(at[0][1])], 'show': [f(t0 - 0.2), 1]}]})

write(1, shots, credits=['写真：Real Estate Japan (CC BY 2.0、Wikimedia Commons)'])
