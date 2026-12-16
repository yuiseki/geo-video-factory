"""Chapter 1 (the Ginza Line on the third floor) as one shot with its narration: shots/ch1-v1.json.

    python3 make_ch1_shot.py        # needs VOICEVOX at 127.0.0.1:50021 to time the lines (voice_times.py)

The two photos are not in git (projects/**/*.jpg is ignored). Fetch them into assets/photos/ at 1920 px from
https://commons.wikimedia.org/wiki/Special:FilePath/<file>?width=1920, the files named in
../research/ginza-viaduct-photos.md (1: Shibuya's_Ginza_line_seen_from_Hikarie_2.jpg, 4:
Under_the_Ginza_platform_in_Shibuya.jpg), saved without the apostrophe.

The relief stays 3 times exaggerated, as the opening left it. Each visual waits for the line about it:
- the line and the question: the station from close, the smoothed viaduct (make_ginza_viaduct.py) over faint buildings;
  the two photos (CC0, Syced) for 「地下ではありません」「3階の高さ」;
- 「答えは、渋谷の谷」: the buildings go, the camera pulls back to the side of the line;
- 「表参道の方から」: at the Omotesando end the band (make_ginza_ribbon.py) comes in, then the section of the ground
  under it for 「地下8メートル」, with a counter;
- 「地面は下がっていく」「20メートル近く」: the camera follows the line down to Shibuya, the counter says 20 m;
- 「空中に出てしまいます」: the viaduct comes back over the band where it leaves the ground.
"""
import json
from pathlib import Path

import voice_times

here = Path(__file__).parent
STATION = [139.7016, 35.6582]
OMOTESANDO_END = [139.71186, 35.66445]   # where the point cloud's grid ends, short of Omotesando Station

LINES = [
    ('1つ目の理由は、銀座線です。', None),
    ('銀座線は、日本でいちばん古い地下鉄の路線です。', None),
    ('ところが、渋谷駅の銀座線のホームは、地下ではありません。', None),
    ('3階の高さにあります。', None),
    ('なぜ、地下鉄の銀座線が、3階を走っているのでしょうか。', None),
    ('答えは、渋谷の谷にあります。', 0.6),            # (text, extra pause before it, s)
    ('銀座線は、表参道の方から渋谷へやって来ます。', 0.8),
    ('表参道は、台地の上にあります。', None),
    ('表参道のあたりでは、銀座線のトンネルは、地下8メートルほどの浅い所を通っています。', 0.4),
    ('ところが、地面のほうは、渋谷に向かって、どんどん下がっていきます。', 0.6),
    ('台地の上と、谷の底の渋谷駅とでは、地面の高さが、20メートル近くも違います。', None),
    ('銀座線の線路は、地面ほどには下がりません。', 0.6),
    ('すると、谷の上で、線路が地面から離れて、空中に出てしまいます。', None),
    ('こうして、地下鉄の銀座線は、渋谷駅では、3階の高さを走ることになりました。', 0.8),
    ('銀座線が3階を走っているのは、渋谷が谷だからです。', 0.4),
]
lines, t = [], 0.3
secs = voice_times.seconds([text for text, _ in LINES])
for (text, gap), s in zip(LINES, secs):
    t += gap or 0
    lines.append({'at': round(t, 2), 'text': text})
    t += s + 0.25
S = [ln['at'] for ln in lines]                        # each line's start
E = [a + s for a, s in zip(S, secs)]                  # and end
DURATION = round(E[-1] + 1.6, 2)


def at(sec):
    """The key's t that the inOut-eased shot reaches at sec (make_opening_shot.py)."""
    x = sec / DURATION
    return 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2


def win(a, b):
    return [round(a / DURATION, 4), round(min(b, DURATION) / DURATION, 4)]


CLOSE = {'center': [139.7022, 35.6589], 'zoom': 17.55, 'pitch': 70, 'bearing': -24}
SIDE = {'center': [139.7050, 35.6606], 'zoom': 16.5, 'pitch': 74, 'bearing': -31}
EAST = {'center': [139.7098, 35.6634], 'zoom': 17.1, 'pitch': 74, 'bearing': -31}
keys = [
    {'t': at(0), **CLOSE, 'bearing': -30},
    {'t': at(S[5]), **CLOSE, 'bearing': -18},             # slow turn while the station and photos are on
    {'t': at(S[6]), **SIDE},                              # 「答えは、渋谷の谷」: back to the side of the valley
    {'t': at(S[6] + 1.5), **EAST},                        # the Omotesando end
    {'t': at(S[9]), **EAST, 'zoom': 17.0, 'bearing': -29},
    {'t': at(E[10]), **SIDE},                             # down along the line to Shibuya
    {'t': at(S[13]), **SIDE, 'zoom': 16.6, 'bearing': -28},
    {'t': at(E[13]), 'center': [139.7032, 35.6596], 'zoom': 17.1, 'pitch': 74, 'bearing': -26},   # 「3階の高さ」
    {'t': at(DURATION), **SIDE, 'zoom': 16.35, 'bearing': -33},                                  # the whole valley
]

CREDITS = {r['file']: r['credit'] for r in json.loads((here.parent / 'research/photos.json').read_text())}
PHOTO_CREDIT = '写真：Syced (Wikimedia Commons, CC0)'
overlays = [
    # the reasons in the corner fill one slot
    {'type': 'label', 'screen': [1700, 34], 'style': 'tag', 'color': '#ffffff', 'text': '理由 1/7  ●○○○○○○'},
    {'type': 'label', 'screen': [180, 34], 'style': 'tag', 'color': '#ffffff', 'text': '標高方向を3倍に強調', 'enter': 'none'},
    {'type': 'label', 'text': '渋谷駅', 'at': STATION, 'dot': True, 'show': win(0.3, S[6])},
    {'type': 'label', 'text': '東京メトロ銀座線', 'style': 'tag', 'color': '#f39700', 'at': [139.7032, 35.6592],
     'offset': [0, -80], 'show': win(S[0] + 0.3, S[2])},
    {'type': 'panel', 'src': 'assets/photos/Shibuyas_Ginza_line_seen_from_Hikarie_2.jpg', 'fullscreen': True,
     'caption': '渋谷ヒカリエから見た、銀座線の渋谷駅', 'credit': PHOTO_CREDIT, 'show': win(S[2], S[3] + 0.2)},
    {'type': 'panel', 'src': 'assets/photos/Under_the_Ginza_platform_in_Shibuya.jpg', 'fullscreen': True,
     'caption': '道路の上を渡る、銀座線のホーム', 'credit': PHOTO_CREDIT, 'show': win(S[3] + 0.2, E[4] + 0.3)},
    # the valley's story
    {'type': 'label', 'text': '表参道方面', 'style': 'tag', 'color': '#ffffff', 'at': [139.7105, 35.6637],
     'offset': [-60, -70], 'show': win(S[6], S[9] + 2)},
    {'type': 'label', 'text': '台地', 'at': [139.7088, 35.6618], 'show': win(S[7], E[10])},
    {'type': 'label', 'text': '谷の底の渋谷駅', 'at': STATION, 'dot': True, 'show': win(S[10] + 1.0, DURATION)},
    {'type': 'label', 'screen': [1700, 92], 'style': 'tag', 'color': '#ffffff', 'text': '線路の高さは推定 (模式図)',
     'show': win(S[6] + 0.5, DURATION)},
    {'type': 'counter', 'screen': [70, 130], 'caption': '表参道のあたりの銀座線', 'prefix': '地下', 'value': 8, 'unit': 'm',
     'show': win(S[8] + 2.5, S[9] + 0.5)},
    {'type': 'counter', 'screen': [70, 130], 'caption': '台地の上と谷の底の、地面の高さの差', 'value': 20, 'unit': 'm 近く',
     'countUp': win(S[10] + 3.0, S[10] + 5.5), 'show': win(S[10] + 2.5, S[11] + 0.5)},
    {'type': 'label', 'text': '線路が空中に出る', 'style': 'tag', 'color': '#f39700', 'at': [139.7036, 35.6597],
     'offset': [0, -90], 'leader': True, 'show': win(S[12] + 2.5, S[13])},
    {'type': 'panel', 'src': 'assets/photos/旧東急東横線渋谷駅_-_panoramio_(1).jpg', 'fullscreen': True,
     'caption': '東急百貨店のビルから出てくる、銀座線の電車 (右端、2013年)',
     'credit': CREDITS['旧東急東横線渋谷駅_-_panoramio_(1).jpg'], 'show': win(S[13], E[13] + 0.3)},
    {'type': 'label', 'text': '3階の高さ', 'style': 'tag', 'color': '#f39700', 'at': [139.7024, 35.6590],
     'offset': [0, -100], 'leader': True, 'show': win(E[13] + 0.3, DURATION)},
]

X = lambda manifest, opacity: {'manifest': manifest, 'heightOffset': 0, 'appearance': False,  # noqa: E731
                               'xray': {'opacity': 0.9}, 'opacity': opacity}
shot = {
    'width': 1920, 'height': 1080, 'fps': 30,
    'base': 'seamlessphoto', 'world': False, 'dem': 'gsi5a', 'exaggeration': 3, 'hillshade': 0.6,
    'colorRelief': {'stops': [[12, '#1b3a6b'], [20, '#2f7f9e'], [28, '#9fc7a0'], [36, '#e8d48a'], [44, '#c9773c']],
                    'opacity': 1},
    'plateauBuildings': [
        {'manifest': 'out/plateau/manifest.json', 'heightOffset': -39, 'workers': 3,
         'opacity': [[0, 0.22], [S[5], 0.22], [S[6], 0]], 'outline': {'color': '#ffffff', 'opacity': 0.35}},
        # the section, then the viaduct, then the band: later entries draw over earlier ones
        X('out/ginza-section/manifest.json', [[S[8] + 1.0, 0], [S[8] + 2.5, 0.55]]),
        X('out/viaduct-ginza-smooth/manifest.json', [[0, 1], [S[5], 1], [S[6], 0], [S[12] + 1.5, 0], [S[12] + 3.0, 1]]),
        X('out/ginza-ribbon/manifest.json', [[S[6] + 1.5, 0], [S[6] + 3.0, 1]]),
    ],
    'creditBar': True, 'subtitles': False,
    'credits': ['建物：国土交通省 PLATEAU (3D都市モデル) を加工', '銀座線の帯は OSM の線形と推定した線路の高さによる模式図。高架と地面の断面は3D点群(東京都デジタルツイン実現プロジェクト)から作成'],
    'voices': {'n': {'speaker': voice_times.SPEAKER, 'name': voice_times.NAME, 'speed': voice_times.SPEED, 'color': '#ffffff'}},
    'tts': {'url': voice_times.URL, 'padStart': 0.3, 'pause': 0.25, 'padEnd': 0.4, 'wrap': 24},
    'shots': [{'duration': DURATION, 'keys': keys, 'lines': lines, 'overlays': overlays}],
}
(here / 'shots/ch1-v1.json').write_text(json.dumps(shot, ensure_ascii=False, indent=1))
print(f'{DURATION} s;', ', '.join(f'{a:.1f}' for a in S))
