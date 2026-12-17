"""Chapter 7 (the station is still being rebuilt) as one shot with its narration: shots/ch7-v1.json.

    python3 make_ch7_shot.py        # needs VOICEVOX at 127.0.0.1:50021 to time the lines (voice_times.py)

The relief stays 3 times exaggerated. Each visual waits for the line about it:
- 「100年に一度」: the quote from 東急 ([N1]), then the photo of the works in 2024;
- 「駅をまるごと作り直しています」: the opening's motion again, the buildings sink and fill the valley back up;
- 2015, 2018-2023 (5 times), 2020-01: counters ([N2], [F3]); the new 銀座線 station from 渋谷ヒカリエ;
- 「通路や出口は、何度も切り替わって」: the temporary gate of 銀座線 (2016) and the east side under works (2023);
- 2027 -> 2034: the counter's year is rewritten ([N1]).
Photos: research/photos.json (fetch_photos.py).
"""
import json
from pathlib import Path

import voice_times

here = Path(__file__).parent
STATION = [139.7016, 35.6582]

LINES = [  # (text, speech or None, extra pause before it)
    ('7つ目の理由は、工事です。', None, 0),
    ('渋谷駅では、「100年に一度」といわれる、大規模な再開発が進んでいます。', '渋谷駅では、「百年に一度」といわれる、大規模な再開発が進んでいます。', 0.2),
    ('谷の底に、鉄道も、道路も、ビルも、詰め込んできた渋谷は、いま、駅をまるごと作り直しています。', None, 0.6),
    ('JR東日本は、2015年に、渋谷駅の改良工事に取りかかりました。', 'JR東日本は、二千十五年に、渋谷駅の改良工事に取りかかりました。', 0.8),
    ('2018年から2023年までには、線路を大きく切り換える工事を、5回行いました。',
     '二千十八年から二千二十三年までには、線路を大きく切り換える工事を、五回行いました。', 0.4),
    ('2020年1月には、銀座線のホームが、新しい場所へ移りました。', '二千二十年一月には、銀座線のホームが、新しい場所へ移りました。', 0.4),
    ('工事が進むたびに、通路や出口は、何度も切り替わってきました。', None, 0.6),
    ('渋谷駅とその周りを作り直す「渋谷駅街区計画」が、すべて完成するのは、当初は2027年度の予定でした。',
     '渋谷駅とその周りを作り直す「渋谷駅街区計画」が、すべて完成するのは、当初は二千二十七年度の予定でした。', 0.8),
    ('いまは、2034年度の予定です。', 'いまは、二千三十四年度の予定です。', 0.3),
    ('渋谷駅の迷路は、いまも形を変え続けているのです。', None, 0.8),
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


C = [70, 130]     # the counters' place, one at a time
overlays = [
    {'type': 'label', 'screen': [1700, 34], 'style': 'tag', 'color': '#ffffff', 'text': '理由 7/7  ●●●●●●●'},
    {'type': 'label', 'screen': [180, 34], 'style': 'tag', 'color': '#ffffff', 'text': '標高方向を3倍に強調', 'enter': 'none'},
    {'type': 'label', 'text': '渋谷駅', 'at': STATION, 'dot': True},
    {'type': 'quote', 'source': '東急 (2025-05-09)', 'screen': [70, 150], 'width': 760,
     'text': '100年に一度の大規模再開発', 'show': win(S[1] + 0.5, E[1] + 1.0)},
    photo('Shibuya_station_redevelopment_2024.jpg', '工事の続く渋谷駅 (2024年)', E[1] + 1.0, S[2] + 1.8),
    {'type': 'counter', 'screen': C, 'caption': 'JR東日本が渋谷駅の改良工事に着手', 'value': 2015, 'grouping': False, 'unit': '年',
     'show': win(S[3] + 1.0, S[4])},
    {'type': 'counter', 'screen': C, 'caption': '線路を大きく切り換えた工事 (2018〜2023年)', 'value': 5, 'unit': '回',
     'countUp': win(S[4] + 3.0, S[4] + 4.5), 'show': win(S[4] + 0.6, S[5])},
    photo("Shibuyas_Ginza_line_seen_from_Hikarie_2.jpg", '2020年1月に移った、銀座線の新しいホーム', S[5] + 0.4, E[5] + 0.6),
    {'type': 'counter', 'screen': C, 'caption': '銀座線のホームが新しい場所へ', 'value': '2020年1月', 'show': win(S[5] + 0.6, E[5] + 0.6)},
    photo('Tokyo_Metro_Giniza_Line_Shibuya_Station_Miyamasuzaka_District_Gate_(temporary_gate).jpeg',
          '工事中の仮の改札 (銀座線、2016年)', S[6], S[6] + 2.6),
    photo('Views_from_Shibuya_Stream_2.jpg', '工事の続く渋谷駅の東口 (2023年)', S[6] + 2.6, E[6] + 0.8),
    {'type': 'counter', 'screen': C, 'caption': '「渋谷駅街区計画」の全体の完成 (当初の予定)', 'value': 2027, 'grouping': False,
     'unit': '年度', 'show': win(S[7] + 3.5, S[8])},
    {'type': 'counter', 'screen': C, 'caption': '「渋谷駅街区計画」の全体の完成 (いまの予定)', 'value': 2034, 'from': 2027,
     'grouping': False, 'unit': '年度', 'countUp': win(S[8] + 0.4, S[8] + 2.0), 'show': win(S[8], DURATION)},
]

WIDE = {'center': [139.7018, 35.6585], 'zoom': 16.0, 'pitch': 64, 'bearing': 5}
keys = [
    {'t': at(0), **WIDE, 'zoom': 16.4, 'bearing': -10},
    {'t': at(S[2]), **WIDE, 'bearing': 0},
    {'t': at(E[2] + 2.0), **WIDE, 'bearing': 14},
    {'t': at(S[7]), 'center': [139.7018, 35.6584], 'zoom': 16.6, 'pitch': 66, 'bearing': 24},
    {'t': at(DURATION), 'center': [139.7017, 35.6583], 'zoom': 16.9, 'pitch': 64, 'bearing': 32},
]
G0 = S[2] + 2.0   # the buildings sink, then grow back from the valley floor up (the opening's levels, m)
shot = {
    'width': 1920, 'height': 1080, 'fps': 30,
    'base': 'seamlessphoto', 'world': False, 'dem': 'gsi5a', 'exaggeration': 3, 'hillshade': 0.6,
    'colorRelief': {'stops': [[12, '#17585c'], [20, '#2f7f9e'], [28, '#9fc7a0'], [36, '#e5e5dd'], [44, '#c9773c']],
                    'opacity': 1},
    'plateauBuildings': {
        'manifest': 'out/plateau/manifest.json', 'heightOffset': -39, 'workers': 3, 'opacity': 0.32,
        'outline': {'color': '#ffffff', 'opacity': 0.45},
        'grow': {'level': [[G0, 80], [G0 + 2.5, 8], [G0 + 3.0, 8], [G0 + 8.0, 45]], 'width': 4},
    },
    'creditBar': True, 'subtitles': False,
    'credits': ['建物：国土交通省 PLATEAU (3D都市モデル) を加工', '建物が沈んで生え直す動きは演出 (工事の順番ではない)'],
    'voices': {'n': {'speaker': voice_times.SPEAKER, 'name': voice_times.NAME, 'speed': voice_times.SPEED, 'color': '#ffffff'}},
    'tts': {'url': voice_times.URL, 'padStart': 0.3, 'pause': 0.25, 'padEnd': 0.4, 'wrap': 24},
    'shots': [{'duration': DURATION, 'keys': keys, 'lines': lines, 'overlays': overlays}],
}
(here / 'shots/ch7-v1.json').write_text(json.dumps(shot, ensure_ascii=False, indent=1))
print(f'{DURATION} s;', ', '.join(f'{a:.1f}' for a in S))
