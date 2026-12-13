"""Chapter 4, 真ん中の 6 区だけが違う (scripts/script.md): the opening's ward map, the middle six opened one by one,
the chains' strongest wards as bars, and three towns where every store in the 5-minute walk is one chain.

Ward colours are by the stores in the ward (ward_leader(), results/walk5_wards.csv), not by the mesh count of
research_walk5.md. A tie (中央区, 渋谷区: as many セブン-イレブン as ファミリーマート) is striped orange and green.
"""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import *

L = narration(4)
assert len(L) == 10, [l['text'] for l in L]

# --- decisions
MAP_FROM = {**TOKYO, 'zoom': 10.45}             # the opening's 4th cut
MAP_TO = {**TOKYO, 'zoom': 10.62}
OPEN_ORDER = ['千代田区', '港区', '新宿区', '豊島区', '中央区', '渋谷区']   # as the narration names them
TAG_OFFSET = {'豊島区': [-150, -70], '新宿区': [-190, 10], '渋谷区': [-170, 80], '千代田区': [130, -120], '中央区': [170, 20],
              '港区': [60, 140]}   # screen px, with leaders; keeps the six tags apart (中央 and 千代田 touched in the scene)
DOT_R = 28                                       # store dot radius, metres
STRIPE_M = 320                                   # width of one stripe of a tie ward, metres
LEGEND_XY = (1560, 120)
BAR_SCREEN, BAR_W, BAR_H = [60, 40], 900, 940
IKEBUKURO_PHOTO = 1                              # East entrance of Ikebukuro Station (Asanagi, CC0)
TOWNS = {  # cell key of the 5-minute reach, the town, the chain every store belongs to
    'minamioizumi': ('5339449541', '練馬区 南大泉四丁目', 'familymart', 5),
    'kasumigaseki': ('5339461011', '千代田区 霞が関二丁目', 'familymart', 4),
    'okusawa': ('5339352331', '世田谷区 奥沢六丁目', 'lawson', 3),
}
TOWN_ZOOM = 15.3
FLIGHT_SEC = 1.4                                 # 南大泉 to 霞が関二丁目
TOWN_TINT = 0.35                                 # darken the photo so the counters read


def word_at(ln, at, word):
    """Roughly when a word inside a line is said: its share of the characters."""
    return at + ln['sec'] * ln['text'].index(word) / len(ln['text'])


# --- data
wards = {r['ward']: r for r in rows('walk5_wards.csv')}
lead = ward_leader()
assert sum(1 for v in lead.values() if v == 'seven') == 17               # 「十七の区は、セブン-イレブンが一番多い」
assert sorted(w for w, v in lead.items() if v != 'seven') == sorted(OPEN_ORDER)   # 「真ん中の六つの区」
assert all(lead[w] == 'familymart' for w in OPEN_ORDER[:4])              # 千代田区、港区、新宿区、豊島区
for w in OPEN_ORDER[4:]:                                                 # 中央区と渋谷区は同じ数
    assert lead[w] == 'tie' and int(wards[w]['seven']) == int(wards[w]['familymart']) > int(wards[w]['lawson']), w
names = sorted(wards)
pct7 = [float(wards[w]['pct_seven']) for w in names]
pctF = [float(wards[w]['pct_familymart']) for w in names]
kat, tos = names.index('葛飾区'), names.index('豊島区')
assert max(pct7) == pct7[kat] and 49.5 < pct7[kat] < 51                  # 「葛飾区。半分がセブン-イレブン」
assert max(pctF) == pctF[tos]                                            # 「ファミリーマートが一番強いのは、豊島区」

parts = ward_parts()
label_at = {}
for w, _, p in parts:
    label_at.setdefault(w, p)


def stripes(ward, width=STRIPE_M):
    """The diagonal bands of a ward (every other band), as rings, for the second colour of a tie."""
    g = f"""(select ST_SimplifyPreserveTopology(ST_Union_Agg(ST_Transform(g,'EPSG:4326','EPSG:6677')), 30) from cho where ward='{ward}')"""
    x0, y0, x1, y1 = db().sql(f"select ST_XMin(x), ST_YMin(x), ST_XMax(x), ST_YMax(x) from (select {g} x)").fetchall()[0]
    D = (x1 - x0) + (y1 - y0)
    bands = []
    k = x0 + y0 - D
    while k < x1 + y1 + D:
        bands.append(f"POLYGON(({x0 - D} {k - x0 + D}, {x1 + D} {k - x1 - D}, {x1 + D} {k + width - x1 - D}, {x0 - D} {k + width - x0 + D}, {x0 - D} {k - x0 + D}))")
        k += 2 * width
    out = []
    for b in bands:
        res = db().sql(f"""select ST_AsGeoJSON({to4326('d.geom')}) from (select unnest(ST_Dump(ST_Intersection({g}, ST_GeomFromText('{b}')))) d)
          where ST_GeometryType(d.geom) = 'POLYGON' and ST_Area(d.geom) > 2000""").fetchall()
        out += [ring(r[0]) for r in res]
    return out


def centre_ring():
    """The outline of the six middle wards together (the biggest part)."""
    ws = ','.join(f"'{w}'" for w in OPEN_ORDER)
    gj = db().sql(f"""select ST_AsGeoJSON({to4326('ST_ExteriorRing(d.geom)')}) from (select unnest(ST_Dump(ST_SimplifyPreserveTopology(
      ST_Union_Agg(ST_Transform(g,'EPSG:4326','EPSG:6677')), 60))) d from cho where ward in ({ws})) order by ST_Area(d.geom) desc limit 1""").fetchall()[0][0]
    return [pt(a, b) for a, b in json.loads(gj)['coordinates']]


def legend_tags(start, enter='pop', chains=('seven', 'familymart', 'lawson')):
    x, y = LEGEND_XY
    return [{'type': 'label', 'screen': [x, y + 70 * i], 'text': NAME[ch], 'style': 'tag', 'color': COL[ch], 'show': [start, 1],
             'enter': enter} for i, ch in enumerate(chains)]


shots = []

# --- shot 1 (lines 1-5): the opening's ward map; the edge fills first, the middle six open as they are named
A = L[:5]
at, end = timeline(A)
D1 = round(end + 0.7, 2)
f = lambda s: round(min(1, max(0, s / D1)), 4)
centre = [139.76, 35.685]
outer = sorted((w for w in label_at if w not in OPEN_ORDER), key=lambda w: -math.dist(label_at[w], centre))
fill_span = A[0]['sec'] * 0.85
t_fill = lambda w: at[0][0] + 0.1 + fill_span * outer.index(w) / len(outer)
t_open = {w: word_at(A[3], at[3][0], w) for w in OPEN_ORDER}
t_open['渋谷区'] = max(t_open['渋谷区'], t_open['中央区'] + 0.5)
ov = []
for w, rg, _ in parts:
    ov.append({'type': 'polygon', 'coords': rg, 'fill': '#ffffff', 'fillOpacity': 0.0, 'outline': '#ffffff', 'width': 2, 'show': ALL})
    if w in outer:
        ov.append({'type': 'polygon', 'coords': rg, 'fill': COL[lead[w]], 'fillOpacity': 0.8, 'outline': '#ffffff', 'width': 2,
                   'show': [f(t_fill(w)), 1], 'fade': 0.02})
    else:
        first = COL['seven'] if lead[w] == 'tie' else COL[lead[w]]
        ov.append({'type': 'polygon', 'coords': rg, 'fill': first, 'fillOpacity': 0.8, 'outline': '#ffffff', 'width': 2,
                   'show': [f(t_open[w]), 1], 'fade': 0.02})
for w in OPEN_ORDER[4:]:
    ov += [{'type': 'polygon', 'coords': rg, 'fill': COL['familymart'], 'fillOpacity': 0.85, 'outline': COL['familymart'], 'width': 0,
            'show': [f(t_open[w]), 1], 'fade': 0.02} for rg in stripes(w)]
t_q = t_fill(outer[-1]) + 0.3
for i, w in enumerate(OPEN_ORDER):
    off = TAG_OFFSET.get(w)
    q = {'type': 'label', 'at': label_at[w], 'text': '？', 'style': 'tag', 'color': '#ffffff', 'show': [f(t_q + 0.08 * i), f(t_open[w])], 'fade': 0.01}
    nm = {'type': 'label', 'at': label_at[w], 'text': w, 'style': 'tag', 'color': '#ffffff', 'show': [f(t_open[w]), 1]}
    if off:
        nm.update(offset=off, leader=True)
    ov += [q, nm]
ov += legend_tags(f(at[0][0]))
ov.append({'type': 'counter', 'screen': [70, 110], 'caption': 'セブン-イレブンが一番多い区', 'value': 17, 'unit': '区',
           'show': [f(at[1][0] + 0.3), f(at[3][0])]})
ov.append({'type': 'note', 'text': '区の色：区の中の店の数で一番多いチェーン (縞は同じ数)', 'show': [f(at[0][0] + 0.5), 1]})
ov.append({'type': 'line', 'coords': centre_ring(), 'color': ACCENT, 'width': 6, 'show': [f(at[4][0]), 1],
           'draw': [f(at[4][0]), f(at[4][0] + 1.6)]})
shots.append({'duration': D1, 'from': MAP_FROM, 'to': MAP_TO, 'tint': 0.25, 'ease': 'smooth', 'lines': line_specs(A, at), 'overlays': ov})

# --- shot 2 (lines 6-7): each chain's share by ward; 葛飾区 for セブン-イレブン, then 豊島区 (池袋) for ファミリーマート
B = L[5:7]
at, end = timeline(B, start=0.6)
D2 = round(end + 0.6, 2)
g = lambda s: round(min(1, max(0, s / D2)), 4)
# the value goes into the label: the renderer centres showValues text on the bar's end, so it sits on the bar
bars = dict(normalize=False, screen=BAR_SCREEN, width=BAR_W, height=BAR_H)
lab = lambda vs: [f'{w} {v:.1f}%' for w, v in zip(names, vs)]
ov = [
    {'type': 'bars', **bars, 'labels': lab(pct7), 'values': [pct7], 'colors': [COL['seven']] * len(names), 'highlight': [kat],
     'caption': '区の中のコンビニのうち、セブン-イレブンの割合', 'show': [0, g(at[1][0] - 0.2)], 'fade': 0.02},
    {'type': 'counter', 'screen': [1100, 200], 'caption': '葛飾区のコンビニのうち、セブン-イレブン', 'value': pct7[kat], 'decimals': 1,
     'unit': '%', 'scale': 1.25, 'show': [g(word_at(B[0], at[0][0], '葛飾区')), g(at[1][0] - 0.2)], 'fade': 0.02},
    {'type': 'bars', **bars, 'labels': lab(pctF), 'values': [pctF], 'colors': [COL['familymart']] * len(names), 'highlight': [tos],
     'caption': '区の中のコンビニのうち、ファミリーマートの割合', 'show': [g(at[1][0] - 0.2), 1]},
    {'type': 'counter', 'screen': [1100, 110], 'caption': '豊島区のコンビニのうち、ファミリーマート', 'value': pctF[tos], 'decimals': 1,
     'unit': '%', 'show': [g(at[1][0] + 0.4), 1]},
    photo(IKEBUKURO_PHOTO, '池袋駅の東口 (豊島区)', screen=(1100, 400), width=760, height=520, show=[g(word_at(B[1], at[1][0], '池袋')), 1]),
]
shots.append({'duration': D2, 'from': MAP_TO, 'to': {**MAP_TO, 'zoom': 10.7}, 'tint': 0.8, 'vfxIn': {'type': 'swipe', 'duration': 0.5},
              'lines': line_specs(B, at), 'overlays': ov})


def town(key, name, chain, n, show, counter_y=110):
    rg, (x, y), st = reach(key)
    assert len(st) == n and all(ch == chain for ch, _, _ in st), (name, st)
    ov = [{'type': 'polygon', 'coords': rg, 'fill': '#ffffff', 'fillOpacity': 0.14, 'outline': '#ffffff', 'width': 4, 'show': show}]
    ov += [dot(sx, sy, COL[ch], DOT_R, show=show) for ch, sx, sy in st]
    ov += [{'type': 'label', 'at': pt(x, y), 'text': name, 'offset': [0, -230], 'leader': True, 'show': show},
           {'type': 'counter', 'screen': [70, counter_y], 'caption': f'{name.split()[1]}から歩いて5分のコンビニ', 'value': n, 'unit': '店', 'show': show},
           {'type': 'counter', 'screen': [70, counter_y + 230], 'caption': f'うち{NAME[chain]}', 'value': n, 'unit': '店', 'show': show}]
    return ov, (x, y)


# --- shot 3 (lines 8-9): 南大泉, then over to 霞が関二丁目
C = L[7:9]
at, end = timeline(C, start=0.5)
D3 = round(end + 0.8, 2)
h = lambda s: round(min(1, max(0, s / D3)), 4)
k_arrive = h(word_at(C[1], at[1][0], '千代田区'))      # the camera leaves 南大泉 as 千代田区 is said
k_leave = max(0.05, k_arrive - FLIGHT_SEC / D3)
ov1, (mx, my) = town(*TOWNS['minamioizumi'], show=[h(at[0][0] + 0.8), k_leave])
ov2, (kx, ky) = town(*TOWNS['kasumigaseki'], show=[k_arrive, 1])
for o in ov1 + ov2:
    o.setdefault('fade', 0.015)
cam = lambda x, y, z=TOWN_ZOOM, **kw: {'center': [x + 0.0035 * 2 ** (TOWN_ZOOM - z), y], 'zoom': z, 'pitch': 30, 'bearing': 0, **kw}
mid = cam((mx + kx) / 2, (my + ky) / 2, 11.6)
shots.append({'duration': D3, 'ease': 'linear', 'tint': TOWN_TINT, 'vfxIn': {'type': 'crossfade', 'duration': 0.6}, 'lines': line_specs(C, at), 'keys': [
    {'t': 0, **cam(mx, my, 14.0)}, {'t': h(at[0][0] + 2.0), **cam(mx, my)}, {'t': k_leave, **cam(mx, my)},
    {'t': round((k_leave + k_arrive) / 2, 4), **mid}, {'t': k_arrive, **cam(kx, ky)}, {'t': 1, **cam(kx, ky, TOWN_ZOOM + 0.15)}],
    'overlays': ov1 + ov2 + legend_tags(0)})

# --- shot 4 (line 10): 奥沢, every store a ローソン
E = L[9:]
at, end = timeline(E, start=0.6)
D4 = round(end + 1.2, 2)
ov3, (ox, oy) = town(*TOWNS['okusawa'], show=ALL)
shots.append({'duration': D4, 'from': cam(ox, oy, TOWN_ZOOM - 0.4), 'to': cam(ox, oy), 'tint': TOWN_TINT, 'vfxIn': {'type': 'crossfade', 'duration': 0.6},
              'lines': line_specs(E, at), 'overlays': ov3 + legend_tags(0, enter='none')})

write(4, shots)
