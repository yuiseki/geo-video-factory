"""Chapter 3, 区の順位は、ひっくり返る (scripts/script.md): the opening's nameless bars get their names and three yardsticks
(per km², per 10,000 residents, per 10,000 daytime people); 千代田区 by night and by day as dots; then 足立区 on top.

Shots:
  1. lines 0-4: the opening's masked bars (per resident) for line 0, then the named bars at the scene's place, moving
     per km² -> per resident (line 2) -> per daytime person (in the pause before line 4); counters on the left.
  2. line 5: 千代田区 on the map, one dot = 10,000 people: 7 white dots for residents, then 154 violet dots for the
     weekday daytime crowd, placed by 町丁 (cho.pop, dp.dwday).
  3. line 6: a photo of 千代田区's streets, with the two yardsticks for 千代田区 side by side.
  4. line 7: the bars per daytime person again, 足立区 in yellow on top.
"""
import random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import *

# --- decisions
OPEN_BARS = {'screen': [560, 40], 'width': 800, 'height': 900}     # the opening's third shot
BARS_AT = {'screen': [1000, 40], 'width': 860, 'height': 940}      # scenes/make_scenes.py, chapter 3
CNT_X, CNT_Y = 70, [150, 370, 590]                                  # counters on the left, top to bottom
STEP_SEC = 1.3
CHIYODA_CAM = {'center': [139.741, 35.6885], 'zoom': 13.1, 'pitch': 0, 'bearing': 0}  # 千代田区 right of centre
PER_DOT = 10000          # one dot = 10,000 people
DOT_R = 55               # metres
RES_COL, DAY_COL = '#ffffff', '#c58cff'   # residents, daytime crowd (not a chain, not the accent)
PHOTO = 114              # 3 Chome Kanda Ogawamachi, Chiyoda-ku (no Marunouchi / Otemachi photo in work/photos/)
PHOTO_AT, PHOTO_W = (1150, 190), 680   # a panel's image is at most 480 px tall (flyover.css), so 4:3 fills 640 px
SEED = 3
NOTE = '昼にいる人：国土交通省 全国の人流オープンデータ 2019年の平均 (平日11〜14時の滞在人口)。買い物や観光で来ている人も入る'
LEG_X = 1700            # dot legend tags (centred)

# --- data
W = {r['ward']: r for r in rows('walk5_wards.csv')}
assert len(W) == 23
names = sorted(W)
per_km2 = [float(W[w]['stores_per_km2']) for w in names]
per_res = [float(W[w]['stores_per_10k_residents']) for w in names]
per_day = [float(W[w]['stores_per_10k_daytime']) for w in names]
I = names.index
chiyoda, chuo, adachi = I('千代田区'), I('中央区'), I('足立区')
# 「面積あたりで一番多いのは、中央区です。一平方キロメートルに、二十六店」
assert max(per_km2) == per_km2[chuo] and round(per_km2[chuo]) == 26
# 「住む人一万人あたりで比べると、千代田区が、四十一店で、飛び抜けます」
assert max(per_res) == per_res[chiyoda] and int(per_res[chiyoda]) == 41 and per_res[chiyoda] > 2 * sorted(per_res)[-2]
# 「昼にいる人一万人あたりで比べると … 千代田区は、二十三区で、一番少なくなります」
assert min(per_day) == per_day[chiyoda] and sorted(per_day)[1] > per_day[chiyoda]
# 「六万七千人ほど」「百五十万人を超える」
res_c, day_c = int(W['千代田区']['residents']), float(W['千代田区']['daytime'])
assert round(res_c / 1000) == 67 and 1.5e6 < day_c < 1.6e6
# 「昼にいる人あたりで一番多いのは、足立区でした」
assert max(per_day) == per_day[adachi] and sorted(per_day)[-2] < per_day[adachi]
N_RES, N_DAY = round(res_c / PER_DOT), round(day_c / PER_DOT)   # 7 and 154


def allocate(weights, n):
    """Largest remainder: n dots over the 町丁 by weight."""
    tot = sum(w for _, w in weights)
    raw = [(k, n * w / tot) for k, w in weights]
    out = {k: int(q) for k, q in raw}
    for k, q in sorted(raw, key=lambda kq: -(kq[1] - int(kq[1])))[:n - sum(out.values())]:
        out[k] += 1
    return out


def place_dots():
    """Points (lon, lat) for N_RES resident dots and N_DAY daytime dots inside 千代田区's 町丁, by cho.pop and dp.dwday."""
    cho = db().sql("""select c.key, c.pop, d.dwday, ST_XMin(g6), ST_YMin(g6), ST_XMax(g6), ST_YMax(g6) from
        (select key, pop, ST_Transform(g,'EPSG:4326','EPSG:6677') g6 from cho where ward='千代田区') c join dp d using (key)""").fetchall()
    assert sum(r[1] for r in cho) == res_c and abs(sum(r[2] for r in cho) - day_c) < 1
    box = {r[0]: r[3:] for r in cho}
    rng = random.Random(SEED)
    cand = []  # (key, x, y) in EPSG:6677, many per 町丁
    for k, (x0, y0, x1, y1) in box.items():
        for _ in range(60):
            cand.append((k, rng.uniform(x0, x1), rng.uniform(y0, y1)))
    vals = ','.join(f"('{k}',{x:.1f},{y:.1f})" for k, x, y in cand)
    inside = db().sql(f"""select t.k, t.x::double, t.y::double, ST_X({to4326('ST_Point(t.x,t.y)')}), ST_Y({to4326('ST_Point(t.x,t.y)')})
        from (values {vals}) t(k,x,y), (select key, ST_Transform(g,'EPSG:4326','EPSG:6677') g6 from cho where ward='千代田区') c
        where c.key = t.k and ST_Contains(c.g6, ST_Point(t.x, t.y))""").fetchall()
    by = {}
    for k, x, y, lon, lat in inside:
        by.setdefault(k, []).append((x, y, lon, lat))
    taken = []

    def pick(alloc):
        out = []
        for k, m in sorted(alloc.items(), key=lambda km: -km[1]):
            pool = by.get(k, [])
            for _ in range(m):
                best = max(pool, key=lambda p: min([((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2) ** 0.5 for q in taken] + [1e9]))
                taken.append(best)
                out.append((best[2], best[3]))
        return out
    res = pick(allocate([(r[0], r[1]) for r in cho], N_RES))
    day = pick(allocate([(r[0], r[2]) for r in cho], N_DAY))
    return res, day


L = narration(3)
assert len(L) == 8 and L[4]['pause'], [l['text'] for l in L]
counter = lambda i, caption, value, show, **kw: {'type': 'counter', 'screen': [CNT_X, CNT_Y[i]], 'caption': caption, 'value': value,
                                                 'decimals': 1, 'unit': '店', 'show': show, **kw}

# --- shot 1: the bars get their names, and the yardstick changes twice
A = L[:5]
at, end = timeline(A)
D1 = round(end + 0.9, 2)
f = lambda s: round(min(1, max(0, s / D1)), 4)
t_named = at[1][0] - 0.3                      # the named bars come in as line 1 starts
steps = [round(at[2][0] - t_named, 2), round(A[3]['sec'] + at[3][0] - t_named + 0.15, 2)]
assert at[3][1] + 0.15 + STEP_SEC < at[4][0] + 0.2  # the move to per-daytime lands in the pause, before 「千代田区は…」
shot1 = {'duration': D1, 'from': TOKYO, 'to': {**TOKYO, 'zoom': 10.5}, 'tint': 0.7, 'lines': line_specs(A, at), 'overlays': [
    {'type': 'bars', 'labels': names, 'values': [per_res], 'normalize': True, 'mask': True, 'highlight': [chiyoda],
     **OPEN_BARS, 'show': [0, f(t_named - 0.1)]},
    {'type': 'bars', 'labels': names, 'values': [per_km2, per_res, per_day], 'normalize': True, 'highlight': [chiyoda],
     'steps': steps, 'stepSec': STEP_SEC, 'showValues': True, 'decimals': 1, 'unit': '店',
     'stepCaptions': ['1平方キロメートルあたりの店', '住む人1万人あたりの店', '昼にいる人1万人あたりの店'], **BARS_AT, 'show': [f(t_named), 1]},
    counter(0, '中央区の店 (1平方キロメートルあたり)', per_km2[chuo], [f(at[1][0] + 1.2), 1]),
    counter(1, '千代田区の店 (住む人1万人あたり)', per_res[chiyoda], [f(at[2][0] + 1.0), 1]),
    counter(2, '千代田区の店 (昼にいる人1万人あたり)', per_day[chiyoda], [f(at[4][0]), 1], scale=1.25),
    ]}

# --- shot 2: 千代田区, one dot = 10,000 people; residents, then the weekday daytime crowd
B = L[5:6]
at, end = timeline(B)
D2 = round(end + 0.8, 2)
g = lambda s: round(min(1, max(0, s / D2)), 4)
text = B[0]['text']
t_day = at[0][0] + B[0]['sec'] * text.index('けれども') / len(text)  # 「けれども、平日の昼には」
res_pts, day_pts = place_dots()
assert len(res_pts) == N_RES == 7 and len(day_pts) == N_DAY == 154
outline = [r for w, r, _ in ward_parts() if w == '千代田区'][0]
pour = 2.2  # seconds over which the daytime dots pour in
day_order = sorted(range(len(day_pts)), key=lambda i: random.Random(i * 7919 + SEED).random())
ov2 = [{'type': 'line', 'coords': outline, 'color': '#ffffff', 'width': 4, 'show': ALL},
       {'type': 'label', 'at': pt(139.737, 35.699), 'text': '千代田区', 'style': 'tag', 'color': '#ffffff', 'offset': [-150, -40], 'leader': True, 'show': ALL},
       {'type': 'label', 'screen': [LEG_X, 150], 'text': '点1つ = 1万人', 'style': 'tag', 'color': '#5a6270', 'show': [g(0.2), 1]},
       {'type': 'label', 'screen': [LEG_X, 214], 'text': '住む人', 'style': 'tag', 'color': RES_COL, 'show': [g(0.2), 1]},
       {'type': 'label', 'screen': [LEG_X, 278], 'text': '平日の昼にいる人', 'style': 'tag', 'color': DAY_COL, 'show': [g(t_day - 0.2), 1]},
       {'type': 'note', 'text': NOTE, 'show': [g(t_day), 1]}]
ov2 += [{**dot(x, y, RES_COL, DOT_R, RES_COL), 'show': [g(at[0][0] + 0.4 + 0.12 * i), 1]} for i, (x, y) in enumerate(res_pts)]
ov2 += [{**dot(*day_pts[j], DAY_COL, DOT_R, DAY_COL), 'show': [g(t_day + 0.3 + pour * n / len(day_pts)), 1]} for n, j in enumerate(day_order)]
ov2 += [{'type': 'counter', 'screen': [CNT_X, 200], 'caption': '千代田区に住む人', 'value': round(res_c / 1e4, 1), 'decimals': 1, 'unit': '万人',
         'show': [g(at[0][0] + 0.2), 1]},
        {'type': 'counter', 'screen': [CNT_X, 420], 'caption': '平日の昼に千代田区にいる人', 'value': round(day_c / 1e4), 'unit': '万人', 'scale': 1.25,
         'show': [g(t_day + 0.2), 1]}]
shot2 = {'duration': D2, 'from': CHIYODA_CAM, 'to': {**CHIYODA_CAM, 'zoom': CHIYODA_CAM['zoom'] + 0.12}, 'tint': 0.45,
         'vfxIn': {'type': 'crossfade', 'duration': 0.6}, 'lines': line_specs(B, at), 'overlays': ov2}

# --- shot 3: the streets of 千代田区; one ward, two yardsticks
C = L[6:7]
at, end = timeline(C)
D3 = round(end + 0.8, 2)
h = lambda s: round(min(1, max(0, s / D3)), 4)
text = C[0]['text']
t_work = at[0][0] + C[0]['sec'] * text.index('働きに来る人') / len(text)
shot3 = {'duration': D3, 'from': {**CHIYODA_CAM, 'zoom': CHIYODA_CAM['zoom'] + 0.12}, 'to': {**CHIYODA_CAM, 'zoom': CHIYODA_CAM['zoom'] + 0.2},
         'tint': 0.8, 'lines': line_specs(C, at), 'overlays': [
    photo(PHOTO, '千代田区神田小川町の通り', screen=(PHOTO_AT[0], PHOTO_AT[1]), width=PHOTO_W, height=480, show=[0, 1]),
    counter(0, '千代田区の店 (住む人1万人あたり)', per_res[chiyoda], [h(at[0][0] + 0.3), 1]),
    counter(1, '千代田区の店 (昼にいる人1万人あたり)', per_day[chiyoda], [h(t_work), 1], scale=1.25)]}

# --- shot 4: per daytime person, 足立区 on top
E = L[7:]
at, end = timeline(E)
D4 = round(end + 1.2, 2)
k = lambda s: round(min(1, max(0, s / D4)), 4)
shot4 = {'duration': D4, 'from': {**TOKYO, 'zoom': 10.5}, 'to': {**TOKYO, 'zoom': 10.6}, 'tint': 0.7,
         'vfxIn': {'type': 'crossfade', 'duration': 0.5}, 'lines': line_specs(E, at), 'overlays': [
    {'type': 'bars', 'labels': names, 'values': [per_day], 'normalize': True, 'highlight': [adachi], 'showValues': True, 'decimals': 1,
     'unit': '店', 'stepCaptions': ['昼にいる人1万人あたりの店'], **BARS_AT, 'show': [0, 1]},
    counter(0, '足立区の店 (昼にいる人1万人あたり)', per_day[adachi], [k(at[0][1] - 1.6), 1], scale=1.25)]}

write(3, [shot1, shot2, shot3, shot4])
