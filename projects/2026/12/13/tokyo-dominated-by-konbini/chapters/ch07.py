"""Chapter 7, 一番近いコンビニまで 700 m を超える町 (scripts/script.md).

Opens as the opening's 7th shot (the yellow line from the farthest cell to its nearest store, counted in metres) and
names the town; then the other towns over 600 m with a photo of 田園調布; then the 23 wards with every cell 400 m or
more from a store, and the 第一種低層住居専用地域 under them; then the share by zone as bars.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import *

# --- decisions
LOW = '第１種低層住居専用地域'          # the zone's name in yt (用途地域) and results/walk5_zoning.csv
LOW_NAME = '第一種低層住居専用地域'     # as the narration writes it
LOW_COL = '#b9a3ff'                    # lavender: the 第一種低層住居専用地域, on the map and its bar (not a chain colour)
OTHER_ZONES = [('第１種住居地域', '第一種住居地域'), ('商業地域', '商業地域')]
NEXT = [('世田谷区', '野毛二丁目', '野毛', 696, [-140, -80]),   # the towns over 600 m, in the order the narration names them
        ('大田区', '田園調布五丁目', '田園調布', 650, [190, 50]),
        ('世田谷区', '成城七丁目', '成城', 635, [90, 70])]
PHOTO = 129                            # Houses in Denenchofu (Syced, CC0); 115 shows a FamilyMart, so not used here
CAM2 = {'center': [139.655, 35.619], 'zoom': 12.85, 'pitch': 0, 'bearing': 0}
CAM3 = {'center': [139.655, 35.685], 'zoom': 10.95, 'pitch': 0, 'bearing': 0}
DX, DY = 1 / 320 / 2, 1 / 480 / 2      # half a 1/4 mesh (250 m cell)

L = narration(7)
assert len(L) == 6, [l['text'] for l in L]


def word(line, at, w, after=0):
    """Roughly when word w is said: its place in the line's text, as a share of the line's seconds."""
    i = line['text'].index(w)
    return round(at[0] + (at[1] - at[0]) * (i + after * len(w)) / len(line['text']), 2)


def square(x, y):
    return [pt(x - DX, y - DY), pt(x + DX, y - DY), pt(x + DX, y + DY), pt(x - DX, y + DY), pt(x - DX, y - DY)]


def nearest(x, y):
    return db().sql(f"""select chain, ST_X({to4326('g')}), ST_Y({to4326('g')}), ST_Distance(g,{in6677(x, y)}) d
      from st5 order by d limit 1""").fetchall()[0]


def walk(x, y, d, r=14, show=ALL, draw=None):
    """A cell's centre (white), its nearest store (chain colour) and the yellow line between them."""
    ch, nx, ny, nd = nearest(x, y)
    assert abs(nd - d) < 1, (nd, d)
    ln = {'type': 'line', 'coords': [pt(x, y), pt(nx, ny)], 'color': ACCENT, 'width': 7 if r < 20 else 5, 'show': show}
    if draw:
        ln['draw'] = draw
    return [ln, dot(x, y, '#ffffff', r, '#182338', show), dot(nx, ny, COL.get(ch, COL['other']), r, show=show)]


# --- data
fx, fy, fd, fward, fcho = db().sql("select lon, lat, d, ward, cho from w5d order by d desc limit 1").fetchall()[0]
assert (fward, fcho, round(fd)) == ('練馬区', '大泉学園町六丁目', 723), (fward, fcho, fd)  # 「練馬区の、大泉学園町六丁目」「七百二十三メートル」
_, nx, ny, _ = nearest(fx, fy)
places = []
for ward, cho, short, metres, off in NEXT:
    x, y, d = db().sql(f"select lon, lat, d from w5d where ward='{ward}' and cho='{cho}' order by d desc limit 1").fetchall()[0]
    assert round(d) == metres and d > 600, (cho, d)  # 「六百メートルを超えます」
    places.append((ward, cho, short, x, y, d, off))

total = db().sql("select sum(pop) from w5d").fetchall()[0][0]
far_pop, far_cells = db().sql("select sum(pop), count(*) from w5d where d>=400 and pop>0").fetchall()[0]
low_far = db().sql(f"select sum(pop) from w5z where d>=400 and pop>0 and zone='{LOW}'").fetchall()[0][0]
FAR_MAN = round(far_pop / 1e4, 1)
FAR_PCT = round(100 * far_pop / total, 1)
LOW_PCT = round(100 * low_far / far_pop, 1)
assert (FAR_MAN, FAR_PCT, LOW_PCT) == (23.9, 2.5, 50.6), (FAR_MAN, FAR_PCT, LOW_PCT)  # 「二十四万人ほど」「その半分」
far_geo = {'type': 'FeatureCollection', 'features': [
    {'type': 'Feature', 'properties': {'v': 1}, 'geometry': {'type': 'Polygon', 'coordinates': [square(x, y)]}}
    for x, y in db().sql("select lon, lat from w5d where d>=400 and pop>0").fetchall()]}
low_geo = json.loads(db().sql(f"""select ST_AsGeoJSON(ST_Transform(ST_SimplifyPreserveTopology(ST_Union_Agg(
    ST_Transform(g,'EPSG:4326','EPSG:6677')), 20),'EPSG:6677','EPSG:4326')) from yt where zone='{LOW}'""").fetchall()[0][0])
low_geo['coordinates'] = [[[pt(a, b) for a, b in rg] for rg in poly] for poly in
                          (low_geo['coordinates'] if low_geo['type'] == 'MultiPolygon' else [low_geo['coordinates']])]
low_geo = {'type': 'FeatureCollection', 'features': [{'type': 'Feature', 'properties': {'v': 1},
           'geometry': {'type': 'MultiPolygon', 'coordinates': low_geo['coordinates']}}]}

zon = {r['zone']: r for r in rows('walk5_zoning.csv')}
bars_rows = [(LOW, LOW_NAME)] + OTHER_ZONES
bar_vals = [float(zon[z]['pct_residents_400m_plus']) for z, _ in bars_rows]
assert bar_vals == [7.2, 0.9, 0.1], bar_vals
assert int(zon[LOW]['residents_400m_plus']) == low_far

# the bar chart's geometry on screen (renderer drawBars: label column 170 + 14, card padding 18, rows below the caption)
BAR_X, BAR_Y, BAR_W, BAR_H = 120, 190, 1000, 520
CHAR_PX = 30
bar_x0 = BAR_X + 18 + 184
bar_span = BAR_W - 184 - 20
bar_cy = lambda i: round(BAR_Y + 60 + (i + 0.5) * (BAR_H - 16) / 3 + 8)

shots = []

# 1: as the opening's 7th shot; the line walks and counts, then the town is named; then the cell's square
A = L[:2]
at, end = timeline(A)
D1 = round(end + 0.6, 2)
f = lambda s: round(min(1, max(0, s / D1)), 4)
t_go, t_name = 0.9, word(A[0], at[0], '練馬区')
t_cell, t_m = word(A[1], at[1], 'マス'), word(A[1], at[1], '七百二十三')
mid = [(fx + nx) / 2, (fy + ny) / 2]
shots.append({'duration': D1, 'from': {'center': mid, 'zoom': 15.6, 'pitch': 0, 'bearing': 0},
              'to': {'center': [mid[0] + 0.0035, mid[1]], 'zoom': 15.75, 'pitch': 25, 'bearing': 0},
              'lines': line_specs(A, at), 'overlays': [
    *walk(fx, fy, fd, draw=[f(t_go), f(t_go + 2.2)]),
    {'type': 'counter', 'screen': [70, 110], 'caption': '一番近いコンビニまで', 'value': round(fd), 'unit': 'm',
     'countUp': [f(t_go), f(t_go + 2.2)], 'countEase': 'linear', 'show': [f(t_go - 0.2), 1]},
    {'type': 'label', 'at': pt(fx, fy), 'text': f'{fward}{fcho}', 'offset': [-40, -150], 'leader': True, 'show': [f(t_name), 1]},
    {'type': 'polygon', 'coords': square(fx, fy), 'fill': '#ffffff', 'fillOpacity': 0.12, 'outline': '#ffffff', 'width': 3,
     'show': [f(t_cell), 1]},
    {'type': 'note', 'text': '距離は、マスの真ん中から店までの直線', 'show': [f(t_m - 0.5), 1]}]})

# 2: the other towns over 600 m, each with its line as it is named; the photo of 田園調布 with its name
B = L[2:3]
at, end = timeline(B)
D2 = round(end + 0.8, 2)
g = lambda s: round(min(1, max(0, s / D2)), 4)
ov2 = []
for ward, cho, short, x, y, d, off in places:
    t = word(B[0], at[0], short)
    ov2 += walk(x, y, d, r=70, show=[g(t), 1], draw=[g(t), g(t + 0.8)])
    ov2.append({'type': 'label', 'at': pt(x, y), 'text': f'{ward}{cho} {round(d)}m', 'offset': off, 'leader': True, 'show': [g(t), 1]})
ov2.append(photo(PHOTO, '大田区田園調布の住宅街', screen=(1300, 120), width=560, height=420,
                 show=[g(word(B[0], at[0], '田園調布')), 1]))
shots.append({'duration': D2, 'from': {**CAM2, 'zoom': CAM2['zoom'] - 0.1}, 'to': CAM2, 'vfxIn': {'type': 'crossfade', 'duration': 0.5},
              'lines': line_specs(B, at), 'overlays': ov2})

# 3: the 23 wards; every cell 400 m or more from a store lights up, then the 第一種低層住居専用地域 comes in under them
C = L[3:5]
at, end = timeline(C)
D3 = round(end + 0.6, 2)
h = lambda s: round(min(1, max(0, s / D3)), 4)
t_low = word(C[1], at[1], LOW_NAME)
t_half = word(C[1], at[1], 'その半分')
ZONE = {'type': 'choropleth', 'data': low_geo, 'property': 'v', 'breaks': [0, 2], 'colors': [LOW_COL, LOW_COL], 'opacity': 0.55,
        'outlineWidth': 0, 'legend': False}
FAR = {'type': 'choropleth', 'data': far_geo, 'property': 'v', 'breaks': [0, 2], 'colors': [ACCENT, ACCENT], 'opacity': 1,
       'outlineWidth': 0, 'legend': False}
WARDS = [{'type': 'line', 'coords': rg, 'color': '#ffffff', 'width': 1.5, 'show': ALL} for _, rg, _ in ward_parts()]
shots.append({'duration': D3, 'from': {**CAM3, 'zoom': CAM3['zoom'] - 0.08}, 'to': CAM3, 'tint': 0.45,
              'vfxIn': {'type': 'crossfade', 'duration': 0.6}, 'lines': line_specs(C, at), 'overlays': [
    *WARDS,
    {**ZONE, 'show': [h(t_low), 1], 'fade': 0.05},
    {**FAR, 'show': [h(at[0][0]), 1]},
    {'type': 'label', 'screen': [340, 610], 'text': '一番近いコンビニまで400m以上のマス', 'style': 'tag', 'color': ACCENT, 'show': [h(at[0][0]), 1]},
    {'type': 'label', 'screen': [340, 680], 'text': LOW_NAME, 'style': 'tag', 'color': LOW_COL, 'show': [h(t_low), 1]},
    {'type': 'counter', 'screen': [70, 90], 'caption': '一番近いコンビニまで400m以上の所に住む人', 'value': FAR_MAN, 'decimals': 1,
     'unit': '万人', 'countUp': [h(at[0][0] + 1), h(at[0][1] - 1)], 'show': [h(at[0][0] + 0.8), 1]},
    {'type': 'counter', 'screen': [70, 300], 'caption': '23区に住む人のうち', 'value': FAR_PCT, 'decimals': 1, 'unit': '%',
     'show': [h(at[0][1] - 1.5), 1]},
    {'type': 'counter', 'screen': [70, 760], 'caption': f'そのうち{LOW_NAME}に住む人', 'value': LOW_PCT, 'decimals': 1, 'unit': '%',
     'countUp': [h(t_half), h(t_low + 1.5)], 'show': [h(t_half - 0.2), 1]}]})

# 4: the share living 400 m or more from a store, by zone; the 第一種低層住居専用地域 stands out
E = L[5:]
at, end = timeline(E)
D4 = round(end + 1.0, 2)
k = lambda s: round(min(1, max(0, s / D4)), 4)
shots.append({'duration': D4, 'from': CAM3, 'to': {**CAM3, 'zoom': CAM3['zoom'] + 0.05}, 'tint': 0.8, 'lines': line_specs(E, at),
              'overlays': [
    {**ZONE, 'show': ALL},
    {'type': 'bars', 'labels': [' '] * len(bars_rows), 'values': [bar_vals], 'colors': [LOW_COL, COL['other'], COL['other']],
     'caption': '一番近いコンビニまで400m以上の所に住む人の割合',
     'screen': [BAR_X, BAR_Y], 'width': BAR_W, 'height': BAR_H, 'show': [k(0.2), 1]},
    # the renderer's bar labels have room for 7 characters, so each zone's name and value sit just right of its bar
    *[{'type': 'label', 'screen': [round(bar_x0 + bar_span * v / max(bar_vals) + 24 + CHAR_PX * len(t) / 2), bar_cy(i)], 'text': t,
       'show': [k(1.4 + 0.15 * i), 1]}
      for i, ((_, name), v) in enumerate(zip(bars_rows, bar_vals)) for t in [f'{name} {v}%']],
    {'type': 'note', 'text': f'{LOW_NAME}に建てられる店は、住宅と兼ねた小さな店 (店の部分が50m²以下で、延べ面積の半分未満) など。許可による例外もある',
     'show': [k(word(E[0], at[0], '建てられるのは')), 1]}]})

write(7, shots)
