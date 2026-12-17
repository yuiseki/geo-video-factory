"""The opening's 30 seconds as one shot, motion only (no voice yet): shots/opening-v1.json.

    python3 make_opening_shot.py   # reads shots/thumb-bg-crammed.json for the railway and road lines

0-4 s the familiar Shibuya; 4-7 the buildings turn faint; 7-11 they wither into the ground, uplands first, as the
ground turns from the aerial photo to the elevation tint; 11-16 the terrain rises 3 times and the Y-shaped valley
appears; 16-23 buildings grow back from the valley floor up; 23-30 the railways and roads draw into its bottom.
"""
import json
from pathlib import Path

import voice_times

here = Path(__file__).parent
DURATION = 41.5  # 30 s of motion, then the camera closes in on the station for the question and the count of reasons
REASON_TOTAL = 7  # the body's reasons (body.md); said here and kept in the corner through the body
lines = json.loads((here / 'shots/thumb-bg-crammed.json').read_text())['shots'][0]['overlays']
for o in lines:
    o['draw'] = [23 / DURATION, 28 / DURATION]
    o['show'] = [23 / DURATION, 1]
    o['fade'] = 0.01

# Labels, pinned to the ground so they ride up with the terrain. Each group comes in with what it names.
# (text, [lon, lat], start s, end s, dot, colour)
STATION = [139.7016, 35.6582]
PLACES = [
    # the familiar Shibuya, gone with its buildings
    ('渋谷駅', STATION, 0.5, DURATION, True, None),
    ('スクランブル交差点', [139.70054, 35.65950], 1.5, 8.5, False, None),
    ('渋谷ヒカリエ', [139.70365, 35.65900], 2.0, 8.5, False, None),
    ('渋谷マークシティ', [139.69930, 35.65780], 2.5, 8.5, False, None),
    # once the valley shows: its two slopes, the two arms of the Y, the uplands around it
    ('道玄坂', [139.6972, 35.6576], 14.0, DURATION, False, None),
    ('宮益坂', [139.7048, 35.6600], 14.3, DURATION, False, None),
    ('宇田川の谷', [139.6985, 35.6614], 14.8, DURATION, False, None),
    ('渋谷川の谷', [139.7032, 35.6628], 15.1, DURATION, False, None),
    ('桜丘', [139.6992, 35.6552], 15.6, DURATION, False, None),
    ('南平台', [139.6962, 35.6552], 15.9, DURATION, False, None),
    ('青山', [139.7115, 35.6590], 16.2, DURATION, False, None),
]
labels = [
    {'type': 'label', 'text': text, 'at': at, 'dot': dot, 'show': [start / DURATION, end / DURATION], 'fade': 0.01,
     **({'color': colour} if colour else {})}
    for text, at, start, end, dot, colour in PLACES
]

# The railways and roads, named as they draw in (23-28 s). A label sits on its own line about r metres from the
# station, on the side given by the bearing, in the line's colour; lines that run through share one label.
import math
rail_ways = json.loads((here / 'out/pointcloud/railways_osm.json').read_text())['elements']
road_ways = json.loads((here / 'out/osm/roads.json').read_text())['elements']


def on_line(ways, key, names, bearing, r):
    """The vertex of the named ways closest to r metres from the station toward bearing (degrees from north)."""
    best = None
    for w in ways:
        if w.get('tags', {}).get(key) not in names or 'geometry' not in w:
            continue
        for q in w['geometry']:
            dx, dy = (q['lon'] - STATION[0]) * 90400, (q['lat'] - STATION[1]) * 111000
            b = math.degrees(math.atan2(dx, dy))
            off = abs((b - bearing + 180) % 360 - 180)
            if off > 35:
                continue
            score = abs(math.hypot(dx, dy) - r) + off * 4
            if best is None or score < best[0]:
                best = (score, [q['lon'], q['lat']])
    assert best, (names, bearing)
    return best[1]


LINES = [  # (text, colour, ways, tag, names, bearing, r)
    ('JR山手線', '#9acd32', rail_ways, 'name', {'山手線'}, 0, 330),
    ('東京メトロ副都心線・東急東横線', '#9c5e31', rail_ways, 'name', {'東京メトロ副都心線'}, 2, 1400),
    ('JR埼京線・湘南新宿ライン', '#00ac9a', rail_ways, 'name', {'JR埼京線', '山手貨物線'}, 175, 250),
    ('東京メトロ銀座線', '#f39700', rail_ways, 'name', {'東京メトロ銀座線'}, 45, 750),
    ('東京メトロ半蔵門線・東急田園都市線', '#8f76d6', rail_ways, 'name', {'東京メトロ半蔵門線'}, 52, 1150),
    ('京王井の頭線', '#b46ad1', rail_ways, 'name', {'京王電鉄井の頭線'}, -95, 560),
    ('明治通り', None, road_ways, 'name', {'明治通り'}, 8, 1000),
    ('国道246号・首都高速3号渋谷線', None, road_ways, 'ref', {'246'}, -112, 430),
]
for i, (text, colour, ways, key, names, bearing, r) in enumerate(LINES):
    # railways: a dark tag framed in the line's colour; roads: plain white text, like their white lines
    labels.append({'type': 'label', 'text': text, 'at': on_line(ways, key, names, bearing, r),
                   'show': [(24 + 0.5 * i) / DURATION, 1], 'fade': 0.01,
                   **({'style': 'tag', 'color': colour} if colour else {})})

# the 副都心線 tag would touch the 半蔵門線 tag's corner
next(o for o in labels if o['text'].startswith('東京メトロ副都心線'))['offset'] = [-70, -18]


def at(sec):
    """A camera key's t for a moment in seconds. The renderer eases the shot's progress (inOut cubic) before it
    looks up the keys, so a key written as sec / DURATION is reached at the wrong moment; giving the key the eased
    value of sec / DURATION makes the camera reach it at sec."""
    x = sec / DURATION
    return 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2

# The count of reasons, flush in the top-right corner (owner: 進捗は画面の一番端、隅にしてください), all slots
# empty: 穴があったら埋めたくなる. It pops in with the line that says the number and stays through the body.
labels.append({'type': 'label', 'screen': [1700, 34], 'style': 'tag', 'color': '#ffffff',
               'text': f'理由 0/{REASON_TOTAL}  ' + '○' * REASON_TOTAL, 'show': [37.0 / DURATION, 1], 'fade': 0.01})

# While the relief is exaggerated, say so on screen (supervisor, script v0.3): top-left corner, from the start of the
# 1x -> 3x ramp to the end of the shot.
labels.append({'type': 'label', 'screen': [180, 34], 'style': 'tag', 'color': '#ffffff',
               'text': '標高方向を3倍に強調', 'show': [11.0 / DURATION, 1], 'fade': 0.01})

shot = {
    'width': 1920, 'height': 1080, 'fps': 30,
    'base': 'seamlessphoto', 'world': False, 'dem': 'gsi5a',
    'exaggeration': [[11, 1], [16, 3]],
    'hillshade': 0.6,
    'colorRelief': {
        'stops': [[12, '#17585c'], [20, '#2f7f9e'], [28, '#9fc7a0'], [36, '#e5e5dd'], [44, '#c9773c']],
        'opacity': [[9, 0], [11, 1]],
    },
    'plateauBuildings': {
        'manifest': 'out/plateau/manifest.json', 'heightOffset': -39, 'workers': 3,
        'opacity': [[4, 1], [7, 0.3]],
        'outline': {'color': '#ffffff', 'opacity': 0.45},
        # down from above every roof to below the valley floor, then back up from the floor to above the uplands
        'grow': {'level': [[7, 80], [11, 8], [16, 8], [23, 45]], 'width': 4},
    },
    'creditBar': True,
    'credits': ['建物：国土交通省 PLATEAU (3D都市モデル) を加工'],
    # no subtitle band: it hid the bottom of the picture (owner, 2026-12-13); the voice carries the words
    'subtitles': False,
    # the channel's narrator (voice_times.py)
    'voices': {'n': {'speaker': voice_times.SPEAKER, 'name': voice_times.NAME, 'speed': voice_times.SPEED, 'color': '#ffffff'}},
    'tts': {'url': 'http://127.0.0.1:50021', 'padStart': 0.3, 'pause': 0.25, 'padEnd': 0.4, 'wrap': 24},
    'shots': [{
        'duration': DURATION,
        'keys': [
            {'t': at(0), 'center': [139.7016, 35.6585], 'zoom': 16.7, 'pitch': 72, 'bearing': -25},
            {'t': at(11), 'center': [139.7018, 35.6586], 'zoom': 16.5, 'pitch': 70, 'bearing': -10},
            {'t': at(16), 'center': [139.7020, 35.6585], 'zoom': 16.0, 'pitch': 64, 'bearing': 5},
            # hold the whole view while the last lines and their names arrive, then close in
            {'t': at(27), 'center': [139.7020, 35.6585], 'zoom': 16.2, 'pitch': 64, 'bearing': 18},
            {'t': at(31), 'center': [139.7020, 35.6585], 'zoom': 16.2, 'pitch': 64, 'bearing': 20},
            # the question is about changing trains at the station: close in on it
            {'t': at(DURATION), 'center': [139.7017, 35.6583], 'zoom': 17.0, 'pitch': 60, 'bearing': 28},
        ],
        'lines': [  # each waits for the motion it talks about (at, seconds into the shot)
            {'at': 0.3, 'text': 'これは、いつもの渋谷駅の周りです。'},
            {'at': 3.8, 'text': '渋谷の建物を、透明にしてみます。'},
            {'at': 7.2, 'text': 'さらに、建物を、沈めてみます。'},
            {'at': 10.6, 'text': '地面の高さの差を、3倍にすると、', 'speech': '地面の高さの差を、三倍にすると、'},
            {'at': 13.9, 'text': '渋谷駅は、谷の底にあることが分かります。'},
            {'at': 17.6, 'text': 'その谷の底に、ビルが詰め込まれています。'},
            {'at': 23.3, 'text': '鉄道は谷の底に集まり、そこを大きな道路が横切ります。'},
            {'at': 27.6, 'text': 'だから、渋谷駅は、複雑なのです。'},
            {'at': 31.2, 'text': 'みなさんは、渋谷駅で、乗り換えに迷ったことはあるでしょうか？'},
            {'at': 36.3, 'text': '渋谷駅が複雑になった理由は、全部で7つあります。', 'speech': '渋谷駅が複雑になった理由は、全部で七つあります。'},
        ],
        'overlays': lines + labels,
    }],
}
(here / 'shots/opening-v1.json').write_text(json.dumps(shot, ensure_ascii=False, indent=1))
print(len(lines), 'lines,', len(labels), 'labels')
