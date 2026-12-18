"""Chapter 5 (slopes and the station, joined up and down) as one shot with its narration: shots/ch5-v1.json.

    python3 make_ch5_shot.py        # needs VOICEVOX at 127.0.0.1:50021 to time the lines (voice_times.py)

The relief stays 3 times exaggerated. Each visual waits for the line about it:
- 「東には宮益坂、西には道玄坂」: the camera looks up 宮益坂 from the valley, then turns to 道玄坂; the photo of 宮益坂;
- 「3階から地下5階まで」: chapter 2's plates come back over and under the station (make_platform_plates.py);
- 「ビルの中に、縦の通路」: one pink column from the deepest platform up to the uplands' height (out/plates/core,
  schematic: no one building), pink as the opening's pedestrian decks; the quote from 東急 ([F6]);
- 「歩行者デッキ」: the decks (the opening's pink lines) draw in, and the photo of a deck from 渋谷ストリーム.
Photos: research/photos.json (fetch_photos.py).
"""
import json
from pathlib import Path

import voice_times

here = Path(__file__).parent
STATION = [139.7016, 35.6582]
PINK = '#ff6ec7'

LINES = [  # (text, speech or None, extra pause before it)
    ('5つ目の理由は、縦の通路です。', None, 0),
    ('渋谷駅の東には宮益坂、西には道玄坂があります。', None, 0.2),
    ('どちらも、谷の底から、台地の上へ上がっていく坂です。', None, 0.4),
    ('そして、駅のホームは、3階から地下5階まで、上下に散らばっています。', None, 0.6),
    ('坂の上の街と、谷の底の駅と、地下深くのホーム。', None, 0.6),
    ('渋谷では、この高さの差を乗り越えるために、ビルの中に、縦の通路が作られてきました。', None, 0.4),
    ('東急は、この縦の通路を、「アーバン・コア」と呼んでいます。', None, 0.6),
    ('アーバン・コアは、「スリバチ状の地形である渋谷の縦移動を便利にするため」の通路です。', None, 0.2),
    ('さらに、線路や大きな道路で分断された街をつなぐために、駅の周りには、歩行者デッキも架けられました。', None, 0.8),
    ('こうして、渋谷駅の周りには、地下から、地上、デッキまでを、上下に結ぶ、立体的な歩行者の道ができあがりました。', None, 0.6),
    ('渋谷を歩くと、エスカレーターを何度も乗り継ぐのは、谷を、縦に歩いているからなのです。', None, 0.8),
]
lines, t = [], 0.3
secs = voice_times.seconds([speech or text for text, speech, _ in LINES])
for (text, speech, gap), s in zip(LINES, secs):
    t += gap
    lines.append({'at': round(t, 2), 'text': text, **({'speech': speech} if speech else {})})
    t += s + 0.25
S = [ln['at'] for ln in lines]
E = [a + s for a, s in zip(S, secs)]
DURATION = round(E[-1] + 1.8, 2)


def at(sec):
    """The key's t that the inOut-eased shot reaches at sec (make_opening_shot.py)."""
    x = sec / DURATION
    return 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2


def win(a, b):
    return [round(max(a, 0) / DURATION, 4), round(min(b, DURATION) / DURATION, 4)]


CREDITS = {r['file']: r['credit'] for r in json.loads((here.parent / 'research/photos.json').read_text())}


def photo(src, caption, a, b):
    return {'type': 'panel', 'src': f'assets/photos/{src}', 'fullscreen': True, 'caption': caption, 'credit': CREDITS[src],
            'show': win(a, b)}


decks = [o for o in json.loads((here / 'shots/thumb-bg-crammed.json').read_text())['shots'][0]['overlays']
         if o.get('color') == PINK]
SLOPES = {'center': [139.7012, 35.6582], 'zoom': 16.25, 'pitch': 76, 'bearing': -18}   # from the south: both slopes, the Y
MIYAMASU_LINE = [[139.7036, 35.6592], [139.7055, 35.6603], [139.7076, 35.6614]]          # 宮益坂下 to 宮益坂上, about
DOGEN_LINE = [[139.6996, 35.6586], [139.6972, 35.6576], [139.6945, 35.6567]]             # 道玄坂下 to 道玄坂上, about
STACK = {'center': [139.7020, 35.6580], 'zoom': 18.0, 'pitch': 78, 'bearing': 0}         # chapter 2's view, a little back
DECKS = {'center': [139.7022, 35.6584], 'zoom': 17.2, 'pitch': 66, 'bearing': 20}
keys = [
    {'t': at(0), 'center': STATION, 'zoom': 16.6, 'pitch': 66, 'bearing': 10},
    {'t': at(S[1]), **SLOPES, 'bearing': -24},
    {'t': at(E[2]), **SLOPES, 'bearing': -10},
    {'t': at(S[3] + 1.5), **STACK, 'bearing': -6},
    {'t': at(S[6]), **STACK, 'bearing': 6},
    {'t': at(S[8] + 1.0), **DECKS, 'bearing': 12},
    {'t': at(S[10]), **DECKS, 'bearing': 24},
    {'t': at(DURATION), **DECKS, 'zoom': 16.8, 'bearing': 30},
]

overlays = [
    {'type': 'label', 'screen': [1700, 34], 'style': 'tag', 'color': '#ffffff', 'text': '理由 5/7  ●●●●●○○'},
    {'type': 'label', 'screen': [180, 34], 'style': 'tag', 'color': '#ffffff', 'text': '標高方向を3倍に強調', 'enter': 'none'},
    {'type': 'label', 'text': '渋谷駅', 'at': STATION, 'dot': True, 'show': win(0.3, S[3])},
    {'type': 'line', 'coords': MIYAMASU_LINE, 'color': '#ffffff', 'width': 16, 'draw': win(S[1] + 1.0, S[1] + 2.5),
     'show': win(S[1] + 1.0, S[3] + 0.5), 'fade': 0.01},
    {'type': 'line', 'coords': DOGEN_LINE, 'color': '#ffffff', 'width': 16, 'draw': win(S[1] + 2.2, S[1] + 3.7),
     'show': win(S[1] + 2.2, S[3] + 0.5), 'fade': 0.01},
    {'type': 'label', 'text': '宮益坂', 'style': 'tag', 'color': '#ffffff', 'at': [139.7055, 35.6603], 'show': win(S[1] + 1.5, S[3])},
    {'type': 'label', 'text': '台地', 'at': [139.7076, 35.6614], 'show': win(S[2], S[3])},
    {'type': 'label', 'text': '道玄坂', 'style': 'tag', 'color': '#ffffff', 'at': [139.6972, 35.6576], 'show': win(S[1] + 2.7, S[3])},
    {'type': 'label', 'text': '台地', 'at': [139.6945, 35.6567], 'show': win(S[2], S[3])},
    {'type': 'label', 'text': '谷の底', 'at': [139.7000, 35.6585], 'show': win(S[2] + 1.5, S[3])},
    photo('Miyamasu-Zaka-Shibuya-01.jpg', '宮益坂 (渋谷駅の東の坂、2013年)', S[2] + 2.8, S[3] + 0.6),
    {'type': 'label', 'screen': [1640, 92], 'style': 'tag', 'color': '#ffffff', 'text': 'ホームと縦の通路は模式図',
     'show': win(S[3] + 1.0, S[8] + 1.0)},
    {'type': 'label', 'screen': [1530, 300], 'style': 'tag', 'color': '#ffffff', 'text': '坂の上の街 (台地)', 'show': win(S[4], S[8])},
    {'type': 'label', 'screen': [1530, 420], 'style': 'tag', 'color': '#ffffff', 'text': '谷の底の駅', 'show': win(S[4] + 1.2, S[8])},
    {'type': 'label', 'screen': [1530, 880], 'style': 'tag', 'color': '#ffffff', 'text': '地下深くのホーム', 'show': win(S[4] + 2.4, S[8])},
    {'type': 'label', 'text': '縦の通路 (アーバン・コア)', 'style': 'tag', 'color': PINK, 'at': [139.7030, 35.6588], 'offset': [-230, -110],
     'show': win(S[5] + 3.0, S[8])},
    {'type': 'quote', 'source': '東急', 'screen': [70, 150], 'width': 760, 'text': 'スリバチ状の地形である渋谷の縦移動を便利にするため',
     'show': win(S[7], E[7] + 0.8)},
    photo('Views_from_Shibuya_Stream_3.jpg', '道路の上を渡る歩行者デッキ (渋谷ストリームから、2023年)', S[8] + 3.5, E[8] + 0.6),
    {'type': 'label', 'text': '歩行者デッキ', 'style': 'tag', 'color': PINK, 'at': [139.7046, 35.6587], 'offset': [0, -70],
     'show': win(E[8] + 0.6, DURATION)},
]
overlays += [{**o, 'width': 9, 'draw': win(S[8] + 1.0, S[8] + 3.0), 'show': win(S[8] + 1.0, DURATION), 'fade': 0.01}
             for o in decks]

X = lambda name, opacity: {'manifest': f'out/plates/{name}/manifest.json', 'heightOffset': 0,  # noqa: E731
                           'appearance': False, 'xray': {'opacity': 0.9}, 'opacity': opacity}
PLATES = [[S[3] + 0.8, 0], [S[3] + 2.0, 0.85], [S[8], 0.85], [S[8] + 1.0, 0.3]]
shot = {
    'width': 1920, 'height': 1080, 'fps': 30,
    'base': 'seamlessphoto', 'world': False, 'dem': 'gsi5a', 'exaggeration': 3, 'hillshade': 0.6,
    'colorRelief': {'stops': [[12, '#17585c'], [20, '#2f7f9e'], [28, '#9fc7a0'], [36, '#e5e5dd'], [44, '#c9773c']],
                    # full for the slopes; thinned at the stack and the decks so the aerial photo shows (a full tint
                    # close up is a blur, owner 2026-12-18)
                    'opacity': [[0, 1], [E[2], 1], [S[3] + 1.5, 0.45]]},
    'plateauBuildings': [
        {'manifest': 'out/plateau/manifest.json', 'heightOffset': -39, 'workers': 3,
         'opacity': [[0, 0.22], [S[1], 0.22], [S[1] + 1.0, 0.06], [S[8], 0.06], [S[8] + 1.0, 0.18]],
         'outline': {'color': '#ffffff', 'opacity': 0.3}},
        X('section', [[S[3] + 0.5, 0], [S[3] + 1.5, 0.5], [S[8], 0.5], [S[8] + 1.0, 0]]),
        *[X(n, PLATES) for n in ('fukutoshin', 'hanzomon', 'yamanote', 'saikyo', 'inokashira', 'ginza')],
        X('core', [[S[5] + 2.0, 0], [S[5] + 3.2, 1]]),
    ],
    'creditBar': True, 'subtitles': False,
    'credits': ['建物：国土交通省 PLATEAU (3D都市モデル) を加工', 'ホームの板と縦の通路は模式図 (どのビルの通路かは描いていない)。歩行者デッキはOpenStreetMap'],
    'voices': {'n': {'speaker': voice_times.SPEAKER, 'name': voice_times.NAME, 'speed': voice_times.SPEED, 'color': '#ffffff'}},
    'tts': {'url': voice_times.URL, 'padStart': 0.3, 'pause': 0.25, 'padEnd': 0.4, 'wrap': 24},
    'shots': [{'duration': DURATION, 'keys': keys, 'lines': lines, 'overlays': overlays}],
}
(here / 'shots/ch5-v1.json').write_text(json.dumps(shot, ensure_ascii=False, indent=1))
print(f'{DURATION} s;', ', '.join(f'{a:.1f}' for a in S), f'; {len(decks)} decks')
