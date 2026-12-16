"""Chapter 6 (rain gathers in the valley) as one shot with its narration: shots/ch6-v1.json.

    python3 make_ch6_shot.py   # after make_water_levels.py and make_underground.py; VOICEVOX times the lines

- 「雨が集まってくる」: on the 3x relief the areas below 15, 17, ... 23 m spread from the valley floor (模式図, not a
  flood forecast); the Tokyu and UR quote; the counter 1999年8月.
- 「巨大な施設が作られました」: the relief comes down to 1x so the underground keeps its true size, the buildings come
  back faint, then the west exit's pipe (2006年度) and the east exit's tank (2020) come
  in x-ray, each with its volume, then the total.
- 「驚きの仕掛け」: the camera goes down to the side of the east exit, a wall of earth behind (its top
  edge the ground, brown as chapter 1's section); the river comes in (moved in 2015), then the
  plaza under it, over the tank: the three layers, with the UR quote.
"""
import json
from pathlib import Path

import voice_times

here = Path(__file__).parent
STATION = [139.7016, 35.6582]
EAST = [139.70265, 35.6591]
PIPE_MID = [139.69962, 35.65815]

LINES = [  # (text on screen, speech, extra pause before it)
    ('6つ目の理由は、雨です。', None, 0),
    ('谷は、まわりの台地に降った雨が、集まってくる場所でもあります。', None, 0.2),
    ('渋谷の谷も、同じです。', None, 0.4),
    ('東急とUR都市機構は、「渋谷駅周辺は、すり鉢状の地形であるため、降雨時の雨水が溜まりやすい」と書いています。', None, 0),
    ('1999年8月の大雨では、半蔵門線の渋谷駅に、大量の水が流れ込みました。', '千九百九十九年八月の大雨では、半蔵門線の渋谷駅に、大量の水が流れ込みました。', 0.5),
    ('そこで、渋谷駅の地下には、雨水をためる巨大な施設が作られました。', None, 0.6),
    ('西口の地下には、2006年度に、およそ4000立方メートルの雨水をためる管ができました。', '西口の地下には、二千六年度に、およそ四千立方メートルの雨水をためる管ができました。', 1.0),
    ('そして、東口の地下にも、2020年に、もう1つ、施設ができました。', 'そして、東口の地下にも、二千二十年に、もう1つ、施設ができました。', 0.5),
    ('地下およそ25メートルの深さで、こちらも、およそ4000立方メートルの雨水をためられます。', '地下およそ二十五メートルの深さで、こちらも、およそ四千立方メートルの雨水をためられます。', 0.6),
    ('東と西を合わせると、およそ8000立方メートル。', '東と西を合わせると、およそ八千立方メートル。', 0.6),
    ('渋谷駅の地下には、それだけの雨水をためる場所が隠れているのです。', None, 0.2),
    ('そして、東口の地下には、もう1つ、驚きの仕掛けがあります。', None, 0.8),
    ('東口の地下広場を作るために、2015年に、渋谷川の流れそのものが、移されました。', '東口の地下広場を作るために、二千十五年に、渋谷川の流れそのものが、移されました。', 1.2),
    ('いま、渋谷川は、地下広場の、頭の上を流れています。', None, 0.5),
    ('上には川、真ん中には人の通る広場、そして、いちばん下には、雨水をためる巨大な箱。', None, 0.6),
    ('渋谷駅の地下では、川と、人と、雨水が、上下に重なっているのです。', None, 0.4),
]
secs = voice_times.seconds([speech or text for text, speech, _ in LINES])
lines, t = [], 0.3
for (text, speech, gap), s in zip(LINES, secs):
    t += gap
    lines.append({'at': round(t, 2), 'text': text, **({'speech': speech} if speech else {})})
    t += s + 0.25
S = [ln['at'] for ln in lines]
E = [a + s for a, s in zip(S, secs)]
DURATION = round(E[-1] + 1.8, 2)
RAMP = (S[5] + 0.5, S[5] + 4.0)      # 3x -> 1x


def at(sec):
    x = sec / DURATION
    return 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2


def win(a, b):
    return [round(max(a, 0) / DURATION, 4), round(min(b, DURATION) / DURATION, 4)]


WIDE = {'center': [139.7020, 35.6585], 'zoom': 16.0, 'pitch': 64, 'bearing': 18}
BOTH = {'center': [139.7010, 35.6585], 'zoom': 17.35, 'pitch': 62, 'bearing': 22}
WEST = {'center': [139.6998, 35.6582], 'zoom': 17.9, 'pitch': 64, 'bearing': 28}
EASTV = {'center': EAST, 'zoom': 18.2, 'pitch': 64, 'bearing': 20}
SIDE = {'center': [139.70265, 35.65905], 'zoom': 18.75, 'pitch': 80, 'bearing': 92}
keys = [
    {'t': at(0), **WIDE, 'bearing': 12},
    {'t': at(S[4]), **WIDE, 'zoom': 16.2, 'bearing': 20},
    {'t': at(RAMP[1]), **BOTH},
    {'t': at(S[6] + 0.5), **WEST},
    {'t': at(S[7]), **WEST, 'bearing': 32},
    {'t': at(S[7] + 2.0), **EASTV},
    {'t': at(S[9]), **EASTV, 'bearing': 26},
    {'t': at(S[9] + 2.0), **BOTH, 'zoom': 17.2},
    {'t': at(S[11]), **BOTH, 'zoom': 17.2, 'bearing': 30},
    {'t': at(S[12]), **SIDE},
    {'t': at(DURATION), **SIDE, 'zoom': 18.85, 'bearing': 98},
]

CREDITS = {r['file']: r['credit'] for r in json.loads((here.parent / 'research/photos.json').read_text())}
water = json.loads((here / 'out/water-levels.json').read_text())['levels']
overlays = []
for i, lv in enumerate(water):
    for ring in lv['rings']:
        overlays.append({'type': 'polygon', 'coords': ring, 'fill': '#3fa9f5', 'fillOpacity': 0.3,
                         'outline': '#bfe6ff', 'width': 1.5, 'show': win(S[1] + 0.8 + 1.0 * i, S[5] + 0.8), 'fade': 0.02})
STORE = '#1f5fbf'   # rainwater storage, west and east alike
overlays += [
    {'type': 'label', 'screen': [1700, 34], 'style': 'tag', 'color': '#ffffff', 'text': '理由 6/7  ●●●●●●○'},
    {'type': 'label', 'screen': [180, 34], 'style': 'tag', 'color': '#ffffff', 'text': '標高方向を3倍に強調', 'enter': 'none',
     'show': win(0, RAMP[1])},
    {'type': 'label', 'screen': [1640, 92], 'style': 'tag', 'color': '#ffffff', 'text': '模式図 (浸水の想定ではありません)',
     'show': win(S[1] + 0.8, S[5] + 0.8)},
    {'type': 'label', 'text': '渋谷駅', 'at': STATION, 'dot': True, 'show': win(0.3, S[6])},
    # photos (fetch_photos.py, research/photos.json): the river in flood under the quote, the river before the side view
    {'type': 'panel', 'src': 'assets/photos/Shibuya_River_at_high_level_during_typhoon.jpg', 'fullscreen': True,
     'caption': '台風で水かさの増した渋谷川 (2023年)', 'credit': CREDITS['Shibuya_River_at_high_level_during_typhoon.jpg'],
     'show': win(S[2], E[3] + 1.0)},
    {'type': 'panel', 'src': 'assets/photos/Shibuya_River_and_Shibuya_Stream.jpg', 'fullscreen': True,
     'caption': 'いまの渋谷川 (渋谷ストリームの横、2023年)', 'credit': CREDITS['Shibuya_River_and_Shibuya_Stream.jpg'],
     'show': win(S[11], S[12] + 2.5)},
    {'type': 'quote', 'source': '東急・UR都市機構', 'date': '2020-08-19', 'screen': [70, 150], 'width': 820,
     'text': '渋谷駅周辺は、すり鉢状の地形であるため、降雨時の雨水が溜まりやすいという課題がありました。',
     'show': win(S[3], E[3] + 1.0)},
    {'type': 'counter', 'screen': [70, 130], 'caption': '半蔵門線の渋谷駅に水が流れ込んだ大雨', 'value': '1999年8月',
     'show': win(S[4] + 0.5, S[5] + 0.3)},
    {'type': 'label', 'screen': [1668, 92], 'style': 'tag', 'color': '#ffffff', 'text': '地下の施設は模式図 (位置は概略)',
     'show': win(S[6], DURATION)},
    {'type': 'label', 'text': '西口の貯留管', 'style': 'tag', 'color': STORE, 'at': PIPE_MID, 'offset': [0, 70], 'leader': True,
     'show': win(S[6] + 1.2, S[7] + 1.5)},
    {'type': 'counter', 'screen': [70, 130], 'caption': '西口の雨水貯留管 (2006年度)', 'prefix': '約', 'value': 4000, 'unit': 'm³',
     'countUp': win(S[6] + 3.5, S[6] + 5.5), 'show': win(S[6] + 3.0, S[7] + 0.3)},
    {'type': 'label', 'text': '東口の貯留槽', 'style': 'tag', 'color': STORE, 'at': EAST, 'offset': [0, -120], 'leader': True,
     'show': win(S[7] + 2.2, S[9])},
    {'type': 'counter', 'screen': [70, 130], 'caption': '東口の雨水貯留槽 (2020年)、地下約25 m', 'prefix': '約', 'value': 4000,
     'unit': 'm³', 'countUp': win(S[8] + 3.5, S[8] + 5.5), 'show': win(S[8], S[9] + 0.2)},
    {'type': 'counter', 'screen': [70, 130], 'caption': '西口と東口を合わせて', 'prefix': '約', 'value': 8000, 'from': 4000, 'unit': 'm³',
     'countUp': win(S[9] + 0.6, S[9] + 2.6), 'show': win(S[9] + 0.2, S[11])},
    {'type': 'counter', 'screen': [70, 130], 'caption': '渋谷川の流れを移した年', 'value': 2015, 'grouping': False, 'unit': '年',
     'show': win(S[12] + 3.0, S[13])},
    # the three layers, named as the line names them (screen places from the side view's stills)
    {'type': 'label', 'text': '渋谷川', 'style': 'tag', 'color': '#3fa9f5', 'at': [139.70285, 35.6597], 'offset': [0, 40],
     'show': win(S[12] + 3.5, DURATION)},
    {'type': 'label', 'text': '地下広場 (人が歩く)', 'style': 'tag', 'color': '#f2c14e', 'at': [139.70265, 35.6595], 'offset': [0, 110],
     'show': win(S[13] + 1.8, DURATION)},
    {'type': 'label', 'text': '雨水の貯留槽', 'style': 'tag', 'color': STORE, 'at': [139.70265, 35.6593], 'offset': [0, 230],
     'show': win(S[14] + 4.5, DURATION)},
    {'type': 'quote', 'source': 'UR都市機構', 'screen': [70, 150], 'width': 760,
     'text': '地下広場の上には渋谷川が流れ、この下では巨大な地下貯留槽を造っています', 'show': win(S[15], DURATION)},
]

X = lambda name, opacity, xo=0.85: {'manifest': f'out/underground/{name}/manifest.json', 'heightOffset': 0,  # noqa: E731
                                    'appearance': False, 'xray': {'opacity': xo}, 'opacity': opacity}
shot = {
    'width': 1920, 'height': 1080, 'fps': 30,
    'base': 'seamlessphoto', 'world': False, 'dem': 'gsi5a',
    'exaggeration': [[RAMP[0], 3], [RAMP[1], 1]], 'hillshade': 0.6,
    'colorRelief': {'stops': [[12, '#1b3a6b'], [20, '#2f7f9e'], [28, '#9fc7a0'], [36, '#e8d48a'], [44, '#c9773c']],
                    'opacity': [[RAMP[0], 1], [RAMP[1], 0.35]]},
    'plateauBuildings': [
        {'manifest': 'out/plateau/manifest.json', 'heightOffset': -39, 'workers': 3,
         'opacity': [[RAMP[0], 0], [RAMP[1], 0.18], [S[11], 0.18], [S[12], 0.08]],
         'outline': {'color': '#ffffff', 'opacity': 0.3}},
        # the sheet on the ground, then the deepest first: each entry draws over the ones before
        X('section', [[S[11] + 2.0, 0], [S[12], 1]], 0.6),
        X('pipe', [[S[6] + 0.3, 0], [S[6] + 1.5, 1]]),
        X('tank', [[S[7] + 1.2, 0], [S[7] + 2.4, 1]]),
        X('plaza', [[S[13] + 0.8, 0], [S[13] + 2.0, 1]]),
        X('river', [[S[12] + 3.0, 0], [S[12] + 4.2, 1]]),
    ],
    'creditBar': True, 'subtitles': False,
    'credits': ['建物：国土交通省 PLATEAU (3D都市モデル) を加工', '水色の範囲は標高による模式図(浸水の想定ではありません)。地下の施設は模式図(大きさは東急・UR都市機構・東京都の発表、位置は概略)。標高は3D点群(東京都デジタルツイン実現プロジェクト)'],
    'voices': {'n': {'speaker': voice_times.SPEAKER, 'name': voice_times.NAME, 'speed': voice_times.SPEED, 'color': '#ffffff'}},
    'tts': {'url': voice_times.URL, 'padStart': 0.3, 'pause': 0.25, 'padEnd': 0.4, 'wrap': 24},
    'shots': [{'duration': DURATION, 'keys': keys, 'lines': lines, 'overlays': overlays}],
}
(here / 'shots/ch6-v1.json').write_text(json.dumps(shot, ensure_ascii=False, indent=1))
print(f'{DURATION} s;', ', '.join(f'{a:.1f}' for a in S))
