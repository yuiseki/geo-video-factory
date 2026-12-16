"""Chapter 4 (three layers at the bottom of the valley) as one shot with its narration: shots/ch4-v1.json.

    python3 make_ch4_shot.py        # needs VOICEVOX at 127.0.0.1:50021 to time the lines (voice_times.py)

The layers are make_three_layers.py's (out/layer-{road,jr,shuto}). Each visual waits for the line about it:
- 「道路にとっても」: the valley, 3 times exaggerated, from the south-west;
- 「西の台地から谷へ下り」: Route 246 (OSM's 玉川通り) is drawn from the plateau (about 35 m) down to the crossing (about 12 m);
  the relief comes back to life size as the camera comes down to the crossing, and the road's slab comes in;
- 「JRの線路が、高架で」「首都高速」: the JR layer, then the expressway's, each with its tag;
- 「下から、国道、鉄道、高速道路」: the camera goes low, across Route 246, so the three stand one over another;
- 「渋谷区の資料も」: the quote from 渋谷区's council paper ([N8]);
- 「空中まで、混み合っている」: the photos (PHOTOS) from the street, if any were picked, then the whole valley again.
The photos are not in git: fetch_photos.py takes them (slot 4a, 4b) and writes their credits to research/photos.json.
"""
import json
from pathlib import Path

import voice_times

here = Path(__file__).parent
STATION = [139.7016, 35.6582]
CROSSING = [139.7019, 35.6577]
WEST_TOP = [139.6956, 35.6559]          # 玉川通り on the plateau, ground about 35 m (point cloud)

LINES = [
    ('4つ目の理由は、道路です。', None),
    ('渋谷の谷は、道路にとっても、越えなければならない場所でした。', None),
    ('国道246号は、西の台地から谷へ下り、渋谷駅のすぐ南で、谷の底を横切ります。', 0.4),
    ('その国道246号の上を、JRの線路が、高架でまたいでいます。', 0.6),
    ('そして、JRの線路の、さらに上を、首都高速3号渋谷線が通っています。', 0.6),
    ('下から、国道、鉄道、高速道路。', 0.8),
    ('谷の底の同じ場所に、3つの交通が、3層に重なっているのです。', None),
    ('渋谷区の資料も、国道246号の上の空は、鉄道や首都高速の施設で塞がれている、と書いています。', 0.6),
    ('谷の底は、地下だけでなく、空中まで、混み合っているのです。', 0.6),
]
# what VOICEVOX reads where the text would be misread: 「上の空」 is ウワノソラ (absent-minded)
SPEECH = {7: '渋谷区の資料も、国道246号の、うえのそらは、鉄道や首都高速の施設で塞がれている、と書いています。'}
# (file in assets/photos/, caption, credit), shown full screen over the last line; filled in from photos-candidates-a.md
CREDITS = {r['file']: r['credit'] for r in json.loads((here.parent / 'research/photos.json').read_text())}
PHOTOS = [(f, c, CREDITS[f]) for f, c in (
    ('Shibuya_station_redevelopment,_July_2026_(48965).jpg', '国道246号の上に、JR線と首都高速が重なる (2026年)'),
    ('Shibuya_station_renewal,_April_2025_(42580).jpg', '国道246号の空を覆う、首都高速 (2025年)'),
)]

lines, t = [], 0.3
secs = voice_times.seconds([SPEECH.get(i, text) for i, (text, _) in enumerate(LINES)])
for i, ((text, gap), s) in enumerate(zip(LINES, secs)):
    t += gap or 0
    lines.append({'at': round(t, 2), 'text': text, **({'speech': SPEECH[i]} if i in SPEECH else {})})
    t += s + 0.25
S = [ln['at'] for ln in lines]
E = [a + s for a, s in zip(S, secs)]
TAIL = 3.5 if PHOTOS else 1.6
DURATION = round(E[-1] + TAIL, 2)
RAMP = (E[2] - 1.0, E[2] + 2.0)          # 3 times to life size, while the camera comes down


def at(sec):
    """The key's t that the inOut-eased shot reaches at sec (make_opening_shot.py)."""
    x = sec / DURATION
    return 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2


def win(a, b):
    return [round(max(a, 0) / DURATION, 4), round(min(b, DURATION) / DURATION, 4)]


def route_246():
    """玉川通り from the plateau to the crossing, the eastbound ways in order (OSM ids)."""
    ways = {w['id']: w for w in json.loads((here / 'out/osm/roads.json').read_text())['elements']}
    coords = []
    for wid in (28195682, 215958749, 753434618, 1117318756):
        pts = [[round(p['lon'], 7), round(p['lat'], 7)] for p in ways[wid]['geometry']]
        coords += pts if not coords or coords[-1] != pts[0] else pts[1:]
    return coords + [CROSSING]


WIDE = {'center': [139.6990, 35.6566], 'zoom': 16.3, 'pitch': 66, 'bearing': 20}
DOWN = {'center': CROSSING, 'zoom': 18.3, 'pitch': 68, 'bearing': -20}
LOW = {'center': [139.70195, 35.65785], 'zoom': 19.5, 'pitch': 82, 'bearing': -15}   # across Route 246 (it runs about 75 deg)
keys = [
    {'t': at(0), **WIDE, 'bearing': 14},
    {'t': at(S[2]), **WIDE},
    {'t': at(E[2] - 0.5), **WIDE, 'center': [139.6998, 35.6568], 'zoom': 16.6},
    {'t': at(S[3] + 0.5), **DOWN},
    {'t': at(S[4]), **DOWN, 'bearing': -12},
    {'t': at(S[5]), **DOWN, 'bearing': -6, 'zoom': 18.4},
    {'t': at(S[6]), **LOW},
    {'t': at(E[7]), **LOW, 'bearing': -9},
    {'t': at(DURATION), **WIDE, 'center': [139.7005, 35.6572], 'zoom': 16.8, 'pitch': 70, 'bearing': 4},
]

ROAD, JR, SHUTO = '#8a8f98', '#9acd32', '#f2f2f2'
overlays = [
    {'type': 'label', 'screen': [1700, 34], 'style': 'tag', 'color': '#ffffff', 'text': '理由 4/7  ●●●●○○○'},
    {'type': 'label', 'screen': [180, 34], 'style': 'tag', 'color': '#ffffff', 'text': '標高方向を3倍に強調', 'enter': 'none',
     'show': win(0, RAMP[1])},
    {'type': 'label', 'text': '渋谷駅', 'at': STATION, 'dot': True, 'show': win(0.3, S[2] + 3.8)},
    {'type': 'line', 'coords': route_246(), 'color': '#e6e6e6', 'width': 14,
     'draw': win(S[2] + 0.8, S[2] + 4.5), 'show': win(S[2] + 0.8, S[3] + 1.0), 'fade': 0.01},
    {'type': 'label', 'text': '国道246号', 'style': 'tag', 'color': '#e6e6e6', 'at': [139.6985, 35.6567], 'offset': [0, -70],
     'show': win(S[2] + 1.2, S[3])},
    {'type': 'label', 'text': '台地 (標高 約35 m)', 'at': WEST_TOP, 'show': win(S[2] + 1.0, S[3])},
    {'type': 'label', 'text': '谷の底 (標高 約12 m)', 'at': CROSSING, 'dot': True, 'show': win(S[2] + 4.0, S[3])},
    # the stack, named from the bottom up as the narration names them; kept in the same order on screen
    {'type': 'label', 'screen': [1640, 800], 'style': 'tag', 'color': ROAD, 'text': '国道246号', 'show': win(S[3], E[7])},
    {'type': 'label', 'screen': [1640, 720], 'style': 'tag', 'color': JR, 'text': 'JR線', 'show': win(S[3] + 1.5, E[7])},
    {'type': 'label', 'screen': [1640, 640], 'style': 'tag', 'color': SHUTO, 'text': '首都高速3号渋谷線',
     'show': win(S[4] + 2.0, E[7])},
    {'type': 'label', 'screen': [1668, 92], 'style': 'tag', 'color': '#ffffff', 'text': '3層の形は点群から (模式図)',
     'show': win(S[3], E[7])},
    {'type': 'quote', 'source': '渋谷区 (渋谷駅周辺地域の整備に関する調整協議会)', 'date': '2024-05-22', 'screen': [70, 150],
     'width': 820, 'text': '国道246号の上空は、鉄道や横断橋、首都高速の施設により塞がれ', 'show': win(S[7], E[7] + 0.4)},
]
if PHOTOS:
    span = (DURATION - 1.2 - S[8]) / len(PHOTOS)
    for i, (src, caption, credit) in enumerate(PHOTOS):
        overlays.append({'type': 'panel', 'src': f'assets/photos/{src}', 'fullscreen': True, 'caption': caption,
                         'credit': credit, 'show': win(S[8] + i * span, S[8] + (i + 1) * span)})

X = lambda name, opacity: {'manifest': f'out/layer-{name}/manifest.json', 'heightOffset': 0,  # noqa: E731
                           'appearance': False, 'xray': {'opacity': 0.92}, 'opacity': opacity}
shot = {
    'width': 1920, 'height': 1080, 'fps': 30,
    'base': 'seamlessphoto', 'world': False, 'dem': 'gsi5a',
    'exaggeration': [[RAMP[0], 3], [RAMP[1], 1]], 'hillshade': 0.6,
    'colorRelief': {'stops': [[12, '#1b3a6b'], [20, '#2f7f9e'], [28, '#9fc7a0'], [36, '#e8d48a'], [44, '#c9773c']],
                    'opacity': [[RAMP[0], 1], [RAMP[1], 0.35]]},
    'plateauBuildings': [
        {'manifest': 'out/plateau/manifest.json', 'heightOffset': -39, 'workers': 3,
         'opacity': [[RAMP[0], 0.12], [RAMP[1], 0.18], [S[5], 0.18], [S[6], 0.08]],
         'outline': {'color': '#ffffff', 'opacity': 0.3}},
        X('road', [[S[3] - 0.6, 0], [S[3] + 0.6, 1]]),
        X('jr', [[S[3] + 1.2, 0], [S[3] + 2.4, 1]]),
        X('shuto', [[S[4] + 1.6, 0], [S[4] + 2.8, 1]]),
    ],
    'creditBar': True, 'subtitles': False,
    'credits': ['建物：国土交通省 PLATEAU (3D都市モデル) を加工', '3層の形と標高は3D点群(東京都デジタルツイン実現プロジェクト)とOpenStreetMapから作成した模式図'],
    'voices': {'n': {'speaker': voice_times.SPEAKER, 'name': voice_times.NAME, 'speed': voice_times.SPEED, 'color': '#ffffff'}},
    'tts': {'url': voice_times.URL, 'padStart': 0.3, 'pause': 0.25, 'padEnd': 0.4, 'wrap': 24},
    'shots': [{'duration': DURATION, 'keys': keys, 'lines': lines, 'overlays': overlays}],
}
(here / 'shots/ch4-v1.json').write_text(json.dumps(shot, ensure_ascii=False, indent=1))
print(f'{DURATION} s;', ', '.join(f'{a:.1f}' for a in S))
