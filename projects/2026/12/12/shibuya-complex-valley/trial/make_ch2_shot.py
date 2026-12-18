"""Chapter 2 (the platforms are stacked, not spread) as one shot with its narration: shots/ch2-v1.json.

    python3 make_ch2_shot.py        # needs VOICEVOX at 127.0.0.1:50021 to time the lines (voice_times.py)

The plates are make_platform_plates.py's (a schematic: one step per floor, not the real heights). The relief stays
3 times exaggerated, as chapter 1 leaves it. Each visual waits for the line about it:
- 「上は3階から、下は地下5階まで」: the wall of earth comes up and the camera goes to the south of the station, low;
- each floor's line: its plates come in, with a tag at the right, in the order of the floors;
- 「谷の底は、横に狭い」: the camera pulls back over the valley; the valley floor (ground under 19 m) is outlined;
- 1977, 2013, 2020: counters; the photos of the old 東横線 station (2009) and of 副都心線's platform, then of the
  platforms of 埼京線 and 山手線 side by side (research/photos.json);
- the quote from 土木学会誌 (2021-08) over the stack, then the stack from a little higher to end.
"""
import json
from pathlib import Path

import voice_times

here = Path(__file__).parent
STATION = [139.7016, 35.6582]

LINES = [  # (text, speech or None, extra pause before it)
    ('2つ目の理由は、ホームの重なり方です。', None, 0),
    ('渋谷駅のホームは、上は3階から、下は地下5階まであります。', None, 0.2),
    ('銀座線は3階。', None, 0.6),
    ('JRの山手線と埼京線、それに京王の井の頭線は2階。', None, 0.3),
    ('半蔵門線と田園都市線は地下3階。', None, 0.3),
    ('そして、副都心線と東横線は地下5階です。', 'そして、副都心線と、とうよこせんは地下5階です。', 0.3),
    ('なぜ、渋谷駅のホームは、上下にこんなに離れてしまったのでしょうか。', None, 0.8),
    ('ここでも、答えは、谷にあります。', None, 0.4),
    ('渋谷駅は、両側を坂に挟まれた、谷の底にあります。', None, 0.6),
    ('谷の底は、横に狭い場所です。', None, 0.2),
    ('新しい路線は、横ではなく、上か下に、場所を探すことになりました。', None, 0.4),
    ('1977年に開業した新玉川線、いまの田園都市線のホームは、地下3階に作られました。',
     '千九百七十七年に開業した、しんたまがわせん、いまの田園都市線のホームは、地下3階に作られました。', 0.8),
    ('2013年には、地上を走っていた東横線が、地下5階へ移りました。', '二千十三年には、地上を走っていた、とうよこせんが、地下5階へ移りました。', 0.6),
    ('東横線の地下化は、副都心線との直通運転を始めるためでした。', 'とうよこせんの、ちかかは、副都心線との直通運転を始めるためでした。', 0.2),
    ('埼京線のホームは、はじめ、山手線から南へ離れた場所にありました。', None, 0.8),
    ('埼京線のホームは、2020年に、およそ350メートル動いて、ようやく山手線の隣に並びました。',
     '埼京線のホームは、二千二十年に、およそ三百五十メートル動いて、ようやく山手線の隣に並びました。', 0.2),
    ('土木学会誌の記事にも、こう書かれています。', None, 0.8),
    ('「渋谷は谷筋という土地柄拡張する余地はなく、主に垂直方向に各路線のホームは発展しました」。', None, 0.2),
    ('渋谷駅のホームが上下に重なっているのは、谷の底が狭いからです。', None, 0.8),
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


CLOSE = {'center': [139.7022, 35.6589], 'zoom': 17.55, 'pitch': 70, 'bearing': -24}   # where chapter 1 left the camera
# from the south, the wall behind. Not closer: at zoom 18.7 and pitch 80 the 5 m DEM's tint was stretched into a blur
# that hid the aerial photo (owner, 2026-12-18: unusable).
STACK = {'center': [139.7016, 35.6579], 'zoom': 18.2, 'pitch': 74, 'bearing': 0}
VALLEY = {'center': [139.7010, 35.6582], 'zoom': 15.7, 'pitch': 62, 'bearing': 0}
keys = [
    {'t': at(0), **CLOSE},
    {'t': at(S[1]), **CLOSE, 'bearing': -16},
    {'t': at(S[2]), **STACK, 'bearing': -8},
    {'t': at(S[6]), **STACK, 'bearing': 4},
    {'t': at(S[8]), **STACK, 'bearing': 6, 'zoom': 17.6},
    {'t': at(S[8] + 2.5), **VALLEY},
    {'t': at(E[9]), **VALLEY, 'bearing': 6},
    {'t': at(S[10] + 2.0), **STACK, 'bearing': -4},
    {'t': at(S[16]), **STACK, 'bearing': 6},
    {'t': at(DURATION), **STACK, 'zoom': 17.6, 'pitch': 72, 'bearing': 10},
]

CREDITS = {r['file']: r['credit'] for r in json.loads((here.parent / 'research/photos.json').read_text())}


def photo(src, caption, a, b):
    return {'type': 'panel', 'src': f'assets/photos/{src}', 'fullscreen': True, 'caption': caption, 'credit': CREDITS[src],
            'show': win(a, b)}


floor = json.loads((here / 'out/water-levels.json').read_text())['levels'][2]   # 19 m: the valley floor
assert floor['level'] == 19.0
TAGS = [  # the floors from the top, as the lines name them; (y on screen, text, frame colour, line that names it)
    (362, '3階  銀座線', '#f39700', 2),
    (436, '2階  JR山手線・JR埼京線・京王井の頭線', '#ffffff', 3),
    (680, '地下3階  半蔵門線・田園都市線', '#8f76d6', 4),
    (776, '地下5階  副都心線・東横線', '#9c5e31', 5),
]
overlays = [
    {'type': 'label', 'screen': [1700, 34], 'style': 'tag', 'color': '#ffffff', 'text': '理由 2/7  ●●○○○○○'},
    {'type': 'label', 'screen': [180, 34], 'style': 'tag', 'color': '#ffffff', 'text': '標高方向を3倍に強調', 'enter': 'none'},
    {'type': 'label', 'text': '渋谷駅', 'at': STATION, 'dot': True, 'show': win(0.3, S[2])},
    {'type': 'label', 'screen': [1640, 92], 'style': 'tag', 'color': '#ffffff', 'text': 'ホームは階の順だけの模式図',
     'show': win(S[2], DURATION)},
    {'type': 'label', 'text': '地面', 'at': [139.7006, 35.65845], 'show': win(S[2], S[8] + 1.0)},
]
for y, text, colour, i in TAGS:
    shown = [(S[i], S[8] + 1.0), (S[10] + 2.0, DURATION)]
    overlays += [{'type': 'label', 'screen': [1530, y], 'style': 'tag', 'color': colour, 'text': text, 'show': win(a, b)}
                 for a, b in shown]
overlays += [
    {'type': 'polygon', 'coords': floor['rings'][0], 'fill': '#ffffff', 'fillOpacity': 0.18, 'outline': '#ffffff',
     'width': 2.5, 'show': win(S[8] + 2.0, S[10] + 1.5), 'fade': 0.02},
    {'type': 'label', 'text': '谷の底', 'at': [139.7010, 35.6578], 'show': win(S[9], S[10] + 1.5)},
    {'type': 'label', 'text': '道玄坂', 'at': [139.6966, 35.6575], 'show': win(S[8] + 2.5, S[10] + 1.5)},
    {'type': 'label', 'text': '宮益坂', 'at': [139.7045, 35.6604], 'show': win(S[8] + 2.5, S[10] + 1.5)},
    {'type': 'counter', 'screen': [70, 130], 'caption': '新玉川線 (いまの田園都市線) の開業、地下3階', 'value': 1977,
     'grouping': False, 'unit': '年', 'show': win(S[11] + 0.5, S[12])},
    photo('Tokyu_Shibuya_Station_2009_(3990415088).jpg', '地上にあったころの、東横線の渋谷駅 (2009年)', S[12], S[13]),
    photo('Tokyo-Metro_Series17000-17192_Shibuya-STA.jpg', 'いまの東横線・副都心線のホーム (地下5階)', S[13], E[13] + 0.4),
    {'type': 'counter', 'screen': [70, 130], 'caption': '東横線が地下5階へ', 'value': 2013, 'grouping': False, 'unit': '年',
     'show': win(S[12] + 0.6, E[13] + 0.4)},
    photo('JR_Shibuya_Station_from_platform_3_2022_July_12_04-44PM.jpeg', '山手線の隣に並んだ、埼京線のホーム (2022年)',
          S[14], E[15] + 0.4),
    {'type': 'counter', 'screen': [70, 130], 'caption': '2020年、埼京線のホームが動いた距離', 'prefix': '約', 'value': 350,
     'unit': 'm', 'countUp': win(S[15] + 2.0, S[15] + 4.0), 'show': win(S[15] + 1.5, E[15] + 0.4)},
    {'type': 'quote', 'source': '土木学会誌', 'date': '2021年8月号', 'screen': [70, 150], 'width': 820,
     'text': '渋谷は谷筋という土地柄拡張する余地はなく、主に垂直方向に各路線のホームは発展しました', 'show': win(S[16], E[17] + 0.6)},
]

X = lambda name, opacity: {'manifest': f'out/plates/{name}/manifest.json', 'heightOffset': 0,  # noqa: E731
                           'appearance': False, 'xray': {'opacity': 0.92}, 'opacity': opacity}
shot = {
    'width': 1920, 'height': 1080, 'fps': 30,
    'base': 'seamlessphoto', 'world': False, 'dem': 'gsi5a', 'exaggeration': 3, 'hillshade': 0.6,
    'colorRelief': {'stops': [[12, '#17585c'], [20, '#2f7f9e'], [28, '#9fc7a0'], [36, '#e5e5dd'], [44, '#c9773c']],
                    # thinned at the stack so the aerial photo shows; full for the valley overview
                    'opacity': [[0, 1], [S[2], 0.45], [S[8], 0.45], [S[8] + 2.5, 1], [E[9], 1], [S[10] + 2.0, 0.45]]},
    'plateauBuildings': [
        {'manifest': 'out/plateau/manifest.json', 'heightOffset': -39, 'workers': 3,
         'opacity': [[0, 0.22], [S[1], 0.22], [S[2], 0.08]], 'outline': {'color': '#ffffff', 'opacity': 0.3}},
        # the wall first, then the plates from the deepest up: later entries draw over earlier ones
        X('section', [[S[1] + 0.5, 0], [S[2], 0.6]]),
        X('fukutoshin', [[S[5] + 0.3, 0], [S[5] + 1.2, 1]]),
        X('hanzomon', [[S[4] + 0.3, 0], [S[4] + 1.2, 1]]),
        X('yamanote', [[S[3] + 0.6, 0], [S[3] + 1.4, 1]]),
        X('saikyo', [[S[3] + 1.4, 0], [S[3] + 2.2, 1]]),
        X('inokashira', [[S[3] + 2.6, 0], [S[3] + 3.4, 1]]),
        X('ginza', [[S[2] + 0.2, 0], [S[2] + 1.0, 1]]),
    ],
    'creditBar': True, 'subtitles': False,
    'credits': ['建物：国土交通省 PLATEAU (3D都市モデル) を加工', 'ホームの板は階の順だけを示す模式図 (高さと位置は実際と異なる)。谷の底は3D点群(東京都デジタルツイン実現プロジェクト)の標高19 m未満'],
    'voices': {'n': {'speaker': voice_times.SPEAKER, 'name': voice_times.NAME, 'speed': voice_times.SPEED, 'color': '#ffffff'}},
    'tts': {'url': voice_times.URL, 'padStart': 0.3, 'pause': 0.25, 'padEnd': 0.4, 'wrap': 24},
    'shots': [{'duration': DURATION, 'keys': keys, 'lines': lines, 'overlays': overlays}],
}
(here / 'shots/ch2-v1.json').write_text(json.dumps(shot, ensure_ascii=False, indent=1))
print(f'{DURATION} s;', ', '.join(f'{a:.1f}' for a in S))
