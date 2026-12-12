"""Chapters 1-3 (script v0.7): Shinkansen and Ekiden, the mountain, the ancient north road and its mystery."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from section_builder import ROOT, build  # noqa: E402

tw = json.loads((ROOT / 'shots' / 'cowrite_three_ways_v0.4.json').read_text())
LINES = {o['color']: o['coords'] for o in tw['shots'][0]['overlays'] if o['type'] == 'line'}
GREEN, ORANGE, BLUE = '#2ec4b6', '#ff6b35', '#3a86ff'
lc = json.loads((ROOT.parent / 'tokaido-hakone-least-cost' / 'tokaido_hakone_wgs84.geojson').read_text())
FEAT = {f['properties']['id']: f['geometry']['coordinates'] for f in lc['features']}
GOLD, GREY = '#f7c948', '#bbbbbb'
# One meaning per colour (owner, 2026-12-12: 色には固有の意味を持たせてください). See colors.md.
#   GREEN / ORANGE / BLUE  the three roads: north (足柄・御殿場), middle (箱根), south (熱海・丹那)
#   WHITE    the Tokaido before it splits into three (opening stubs)
#   GOLD     a computed result (the fastest road)
#   GREY     a road in a supporting role (the computed road it is compared with, a branch road)
#   MAGENTA  the Tomei expressway
#   TERRAIN  landforms and water: mountains, passes, the peninsula, lakes, rivers, the basin, the fault
#   RED      what stops people on the road: barriers, checkpoints, tolls, a road closed by the eruption
#   REASON   the mystery and the six reasons: the mystery tag, the progress tag, the reason slots and headings
#   (no colour, the default purple)  everything else the narration points at: towns, stations, events, notes
WHITE, MAGENTA, TERRAIN, RED, REASON = '#ffffff', '#e056fd', '#c8a27a', '#ff4d4d', '#ff8fab'

ODAWARA, MISHIMA = FEAT['station_odawara'], FEAT['station_mishima']


def shinkansen_track():
    """One track of the Tokaido Shinkansen, Odawara to Mishima, chained from OSM ways (assets/shinkansen_ways.json,
    overpass.yuiseki.net, data of 2025-09-14). The chain starts at the New Tanna Tunnel (way 55055883, westbound)
    and stops where the tracks branch at Odawara and Mishima stations. Returns (track, tunnel)."""
    ways = json.loads((ROOT / 'assets' / 'shinkansen_ways.json').read_text())
    by_first, by_last = {}, {}
    for w in ways:
        by_first.setdefault(w['nodes'][0], []).append(w)
        by_last.setdefault(w['nodes'][-1], []).append(w)
    tunnel = next(w for w in ways if w['id'] == 55055883)
    chain, used = [tunnel], {tunnel['id']}
    while (n := [w for w in by_first.get(chain[-1]['nodes'][-1], []) if w['id'] not in used]) and len(n) == 1:
        chain.append(n[0]); used.add(n[0]['id'])
    while (n := [w for w in by_last.get(chain[0]['nodes'][0], []) if w['id'] not in used]) and len(n) == 1:
        chain.insert(0, n[0]); used.add(n[0]['id'])
    pts = lambda w: [[p['lon'], p['lat']] for p in w['geometry']]
    track = pts(chain[0]) + [p for w in chain[1:] for p in pts(w)[1:]]
    return track, pts(tunnel)


# The south road's blue line (LINES[BLUE]) is the Tokaido Main Line along the coast, not the Shinkansen. A label
# pinned to it near Atami pointed at the sea shore, about 2 km from the tunnel (owner caught it, 2026-12-12).
SHINKANSEN, SHIN_TANNA = shinkansen_track()


def halfway(coords):
    """The point halfway along a line by length (mid() picks by vertex count, which bunches where OSM has many nodes)."""
    import math
    seg = [math.hypot((b[0] - a[0]) * math.cos(math.radians(a[1])), b[1] - a[1]) for a, b in zip(coords, coords[1:])]
    half, run = sum(seg) / 2, 0.0
    for (a, b), d in zip(zip(coords, coords[1:]), seg):
        if run + d >= half:
            f = (half - run) / d
            return [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f]
        run += d
    return coords[-1]


SHIN_TANNA_MID = halfway(SHIN_TANNA)


def length_fraction(coords, pt):
    """How far along a line (0..1, by length) its vertex nearest to pt is. Used to time a label to a line's draw-on."""
    import math
    seg = [math.hypot((b[0] - a[0]) * math.cos(math.radians(a[1])), b[1] - a[1]) for a, b in zip(coords, coords[1:])]
    i = min(range(len(coords)), key=lambda j: (coords[j][0] - pt[0]) ** 2 + (coords[j][1] - pt[1]) ** 2)
    return sum(seg[:i]) / sum(seg)


def when_drawn(draw, coords, pt):
    """The cut fraction at which a line drawn over `draw` reaches pt."""
    return round(draw[0] + (draw[1] - draw[0]) * length_fraction(coords, pt), 3)
ASHIGARA = [139.012145, 35.319765]
KAMIYAMA = [139.021, 35.233]
ASHINOKO = [139.005, 35.205]
FUJI = [138.7274, 35.3606]

WIDE = {'center': [139.0, 35.235], 'zoom': 10.25, 'pitch': 60, 'bearing': -30}
FAR = dict(WIDE, zoom=10.0, pitch=55)


def line(color, coords, draw=None, width=8):
    o = {'type': 'line', 'coords': coords, 'color': color, 'width': width, 'fade': 0}
    if draw:
        o['draw'] = draw
    return o


def tag(at, text, color=None, offset=(0, -80), show=None, dot=True):
    o = {'type': 'label', 'at': at, 'text': text, 'style': 'tag', 'offset': list(offset), 'leader': True, 'dot': dot, 'fade': 0.4}
    if color:
        o['color'] = color
    if show:
        o['show'] = show
    return o


def screen_tag(xy, text, show=None):
    o = {'type': 'label', 'screen': list(xy), 'text': text, 'style': 'tag', 'fade': 0.4}
    if show:
        o['show'] = show
    return o


def counter(xy, value, unit='', caption=None, prefix=None, show=None, count=None, scale=1.0, **kw):
    o = {'type': 'counter', 'screen': list(xy), 'value': value, 'unit': unit, 'scale': scale}
    if caption:
        o['caption'] = caption
    if prefix:
        o['prefix'] = prefix
    if show:
        o['show'] = show
    if count:
        o['countUp'] = count
    o.update(kw)
    return o


def chapter(kicker, text, show=None):
    # The chapter number (kicker, 第N章) is for the script only; viewers see just the title
    # (owner, 2026-12-12: 「第何章」みたいなものは視聴者にとっては不要).
    o = {'type': 'chapter', 'text': text}
    if show:
        o['show'] = show
    return o


def mid(coords, frac=0.5):
    return coords[int(len(coords) * frac)]


three = [line(GREEN, LINES[GREEN]), line(ORANGE, LINES[ORANGE]), line(BLUE, LINES[BLUE])]

# How many reasons the video gives, and how far it has got. The owner's "穴があったら埋めたくなる" bias: once viewers
# know there are six, they want to hear all six, so the count and the empty slots stay on screen from the opening on.
REASON_TOTAL = 6


def progress(n, new_at=None):
    """Corner tag: 理由 n/6 with n filled and 6-n empty slots. If new_at is given, n-1 turns into n there."""
    def one(k, show=None, enter='none'):
        text = f'理由 {k}/{REASON_TOTAL}  ' + '●' * k + '○' * (REASON_TOTAL - k)
        # Flush in the top-right corner (owner: 進捗は画面の一番端、隅にしてください).
        # The tag is always carried over from the cut before (it first appears in the opening), so it does not
        # move; only a newly filled slot pops in (owner, 2026-12-12: 注目させたいものだけポップインさせるべき).
        return dict(screen_tag((1734, 30), text, show=show), color=REASON, enter=enter)
    if new_at is None:
        return [one(n)]
    return [one(n - 1, show=[0, new_at]), one(n, show=[new_at, 1], enter='pop')]

IRA = 'イラスト：いらすとや'
CRED = {c['file']: c['credit_text'] for c in json.loads((ROOT / 'assets' / 'credits.json').read_text())}
CRED['assets/commons/NASA_Tokyo_2019.jpg'] = '画像：NASA Earth Observatory / Wikimedia Commons（Public domain）'


def sticker(name, center, width, show=None):
    # The renderer places a sticker by its top-left corner; callers give the centre.
    import struct
    with open(ROOT / 'assets' / 'irasutoya' / f'{name}.png', 'rb') as f:
        w, h = struct.unpack('>II', f.read(24)[16:24])
    height = width * h / w
    xy = (round(center[0] - width / 2), round(center[1] - height / 2))
    o = {'type': 'sticker', 'src': f'assets/irasutoya/{name}.png', 'screen': list(xy), 'width': width, 'credit': IRA, 'fade': 0.4}
    if show:
        o['show'] = show
    return o


def photo(name, caption, show=None, full=True, xy=None, width=None):
    src = f'assets/commons/{name}'
    o = {'type': 'panel', 'src': src, 'caption': caption, 'credit': CRED[src], 'motion': 'in'}
    if full:
        o['fullscreen'] = True
    else:
        o['screen'] = list(xy); o['width'] = width
    if show:
        o['show'] = show
    return o


def big(xy, text, scale=1.2, show=None):
    o = {'type': 'counter', 'screen': list(xy), 'value': text, 'scale': scale}
    if show:
        o['show'] = show
    return o


CARD = 0.72  # terrain tint for illustration cards: the map stays as a faint backdrop

cuts = [
    # ---- Chapter 1 (card, map, card, map, card, map)
    {'frags': ['010'], 'chapter_start': True, 'from': FAR, 'to': WIDE, 'tint': CARD,
     'overlays': [chapter('第1章', '一本だと思っている東海道'), sticker('shinkansen_n700', (560, 700), 820, show=[0.3, 1])]},
    {'frags': ['011'], 'from': dict(WIDE, center=[138.98, 35.16], zoom=10.9, pitch=55, bearing=-20),
     'to': dict(WIDE, center=[138.95, 35.15], zoom=11.0, pitch=55, bearing=-25),
     'overlays': [line(BLUE, SHINKANSEN, draw=[0.1, 0.7]),
                  # The label appears when the drawn line enters the tunnel (its east portal near Atami).
                  tag(SHIN_TANNA_MID, '東海道新幹線 (新丹那トンネル)', BLUE, (-110, 110),
                      show=[when_drawn([0.1, 0.7], SHINKANSEN, SHIN_TANNA[0]), 1]),
                  counter((70, 120), 7.9, 'km', caption='新丹那トンネルの長さ', prefix='約', decimals=1, show=[0.3, 1]),
                  counter((70, 300), 2, '分', caption='新幹線が抜けるのにかかる時間', prefix='約', show=[0.5, 1]),
                  photo('Fuji_from_Tokaido_Shinkansen_2018.jpg', '新幹線の窓から見える富士山', show=[0.78, 1], full=False, xy=(1290, 600), width=600)]},
    {'frags': ['012'], 'from': WIDE, 'to': dict(WIDE, zoom=10.35), 'tint': CARD,
     'overlays': [sticker('family_watching_tv', (560, 560), 560), sticker('ekiden_runner_man', (1360, 560), 440, show=[0.45, 1])]},
    {'frags': ['013'], 'from': dict(WIDE, center=[139.06, 35.21], zoom=11.0, pitch=62, bearing=-40),
     'to': dict(WIDE, center=[139.03, 35.2], zoom=11.2, pitch=64, bearing=-50),
     'overlays': [line(ORANGE, LINES[ORANGE], draw=[0.1, 0.9]),
                  tag(KAMIYAMA, '箱根山', TERRAIN, (0, -90)),
                  counter((70, 120), 800, 'm 以上', caption='箱根駅伝のランナーが登る標高差', show=[0.3, 1]),
                  sticker('ekiden_runner_man', (1640, 820), 300)]},
    {'frags': ['014'], 'from': WIDE, 'to': dict(WIDE, zoom=10.35), 'tint': CARD,
     'overlays': [sticker('shinkansen_n700', (520, 520), 640, show=[0.05, 1]), sticker('tunnel_construction', (520, 800), 300, show=[0.5, 1]),
                  screen_tag((520, 300), '新幹線: 箱根の山の下', show=[0.5, 1]),
                  sticker('ekiden_runner_man', (1400, 520), 380, show=[0.05, 1]), sticker('person_climbing_slope', (1400, 820), 300, show=[0.6, 1]),
                  screen_tag((1400, 300), 'ランナー: 箱根の山の上', show=[0.6, 1])]},
    {'frags': ['015'], 'from': dict(WIDE, zoom=10.35), 'to': FAR,
     'overlays': [line(ORANGE, LINES[ORANGE]), line(BLUE, LINES[BLUE]), line(GREEN, LINES[GREEN], draw=[0.4, 0.9]),
                  tag(mid(LINES[GREEN], 0.5), '箱根の山の北を、大きく回る道', GREEN, (0, -90), show=[0.55, 1])]},
    # ---- Chapter 2 (satellite, photo, map, map, painting)
    {'frags': ['016', '017'], 'chapter_start': True,
     'from': {'center': [139.0, 34.95], 'zoom': 8.6, 'pitch': 40, 'bearing': -10},
     'to': {'center': [139.0, 35.0], 'zoom': 8.8, 'pitch': 45, 'bearing': -15},
     'overlays': [chapter('第2章', '道より前に、山があった', show=[0, 0.3]),

                  tag([138.95, 34.85], '伊豆半島', TERRAIN, (0, 0), show=[0.35, 1], dot=False),
                  counter((70, 120), 4, 'cm', caption='伊豆半島が本州を押す速さ (1 年に)', prefix='約', show=[0.75, 1])]},
    {'frags': ['018'], 'from': {'center': [139.02, 35.2], 'zoom': 10.6, 'pitch': 55, 'bearing': -20},
     'to': {'center': [139.02, 35.22], 'zoom': 10.9, 'pitch': 58, 'bearing': -25},
     'overlays': [photo('Hakone_Volcano_2012.jpg', '箱根の火山と芦ノ湖'), sticker('volcano_eruption', (1700, 260), 280, show=[0.3, 1])]},
    {'frags': ['019'], 'from': {'center': [139.01, 35.21], 'zoom': 12.0, 'pitch': 60, 'bearing': -10},
     'to': {'center': [139.01, 35.215], 'zoom': 12.2, 'pitch': 62, 'bearing': -20},
     'overlays': [tag(ASHINOKO, '芦ノ湖', TERRAIN, (-160, 40)), tag(KAMIYAMA, '神山', TERRAIN, (120, -80), show=[0.25, 1]),
                  counter((70, 120), '3,000', '年前', caption='芦ノ湖ができた時', prefix='約', show=[0.4, 1])]},
    {'frags': ['020'], 'from': {'center': [139.0, 35.25], 'zoom': 10.6, 'pitch': 60, 'bearing': -40},
     'to': {'center': [138.85, 35.33], 'zoom': 10.3, 'pitch': 62, 'bearing': -55},
     'overlays': [tag(FUJI, '富士山', TERRAIN, (0, -90), show=[0.4, 1])]},
    {'frags': ['021'], 'from': WIDE, 'to': dict(WIDE, zoom=10.4),
     'overlays': [photo('Hakone_Kosui_MET_DP122184.jpg', '歌川広重『東海道五十三次 箱根 湖水図』(江戸時代)'),
                  screen_tag((960, 1000), 'この千年で変わってきたのは、山を越える道', show=[0.55, 1])]},
    # ---- Chapter 3 (map, manuscript, card, map, number card, map, card)
    {'frags': ['022', '023'], 'chapter_start': True,
     'from': dict(WIDE, center=[139.02, 35.28], zoom=10.8, bearing=-20),
     'to': dict(WIDE, center=[139.02, 35.3], zoom=11.1, bearing=-15),
     'overlays': [chapter('第3章', '北: 古代の東海道は、足柄を越えた', show=[0, 0.4]),
                  line(GREEN, LINES[GREEN], draw=[0.4, 0.8]),
                  tag(ASHIGARA, '足柄峠', TERRAIN, (0, -90), show=[0.6, 1])]},
    {'frags': ['024'], 'from': dict(WIDE, center=[139.012, 35.315], zoom=12.2, pitch=65, bearing=-30),
     'to': dict(WIDE, center=[139.012, 35.318], zoom=12.5, pitch=66, bearing=-45),
     'overlays': [photo('Manyoshu_Nishi_Honganji_bon.jpg', '『万葉集』の写本 (西本願寺本。この頁は巻 1)'),
                  screen_tag((960, 1000), '『万葉集』巻 9: 足柄の坂で、行き倒れた人を詠んだ歌', show=[0.05, 1])]},
    {'frags': ['025', '026'], 'from': FAR, 'to': WIDE, 'tint': CARD,
     'overlays': [sticker('calculator_businessman', (560, 600), 460), sticker('person_climbing_slope', (1360, 620), 420, show=[0.45, 1]),
                  screen_tag((960, 200), '今の地形で、小田原から三島まで、一番早く歩ける道は？', show=[0.2, 1])]},
    {'frags': ['027'], 'from': WIDE, 'to': dict(WIDE, zoom=10.4),
     'overlays': [tag(ODAWARA, '小田原', None, (0, -70)), tag(MISHIMA, '三島', None, (0, -70)),
                  line(GOLD, FEAT['least_walk_odawara_mishima'], draw=[0.05, 0.6]),
                  counter((70, 120), 6.3, '時間', caption='箱根の道 (計算)', prefix='約', decimals=1, show=[0.6, 1])]},
    {'frags': ['028'], 'from': dict(WIDE, zoom=10.4), 'to': FAR, 'tint': 0.6,
     'overlays': [line(GOLD, FEAT['least_walk_odawara_mishima']), line(GREY, FEAT['ashigara_walk_odawara_mishima'], draw=[0.05, 0.55]),
                  counter((260, 260), 6.3, '時間', caption='箱根の道 (計算)', prefix='約', decimals=1, scale=1.4),
                  counter((260, 520), 10.1, '時間', caption='足柄を回る道 (計算)', prefix='約', decimals=1, scale=1.4, show=[0.35, 1]),
                  counter((1100, 390), 1.6, '倍', caption='足柄を回る道にかかる時間', decimals=1, scale=2.0, show=[0.7, 1]),
                  sticker('tired_walking_woman', (1700, 800), 260, show=[0.4, 1])]},
    {'frags': ['029', '030', '031'], 'from': FAR, 'to': dict(FAR, zoom=10.15),
     'overlays': [tag(ODAWARA, '小田原', None, (0, -70)), tag(MISHIMA, '三島', None, (0, -70)),
                  line(GOLD, FEAT['least_walk_odawara_mishima']), line(GREY, FEAT['ashigara_walk_odawara_mishima']),
                  tag(ASHIGARA, '古代の東海道: 足柄峠', GREEN, (0, -90))]},
    {'frags': ['032'], 'from': dict(FAR, zoom=10.15), 'to': dict(FAR, zoom=10.25), 'tint': CARD,
     'overlays': [sticker('smartphone_woman', (960, 600), 360),
                  screen_tag((960, 200), '古代の東海道は、なぜ足柄を通った？', show=[0.3, 1])]},
]

for _c in cuts:
    _c['overlays'] = _c['overlays'] + progress(0)

base = json.loads((ROOT / 'shots' / 'opening_v0.5.json').read_text())
base = {k: v for k, v in base.items() if k != 'shots'}
base['creditBar'] = True
# The renderer already credits the aerial photo and the elevation tiles; this line repeated them.
base['credits'] = [c for c in base['credits'] if c != '地理院タイル（シームレス空中写真・標高タイル）']
base['credits'] = base['credits'] + ['計算: 国土地理院の標高 (20 m) と Tobler の歩行関数']

if __name__ == '__main__':
    name = sys.argv[1] if len(sys.argv) > 1 else 'ch01_03_v0.7'
    path, wav, total = build(name, cuts, base)
    print(path, wav, round(total, 1))
