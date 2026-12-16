"""Chapters 8 and 9 (the seven reasons again, the message, the anomaly's reason, the closing words) as one shot: shots/ch8-v1.json.

    python3 make_ch8_shot.py        # needs VOICEVOX at 127.0.0.1:50021 to time the lines (voice_times.py)

The opening runs backward and forward again:
- the seven reasons: one line each in a column under the corner's count, as the narration names them;
- 「1885年に開業」: the oldest photo of the station (the early 1920s, public domain), then a counter from 1885 to 2034;
- 「渋谷は、谷である」: the railways and roads fade and the buildings sink, leaving the Y-shaped valley alone;
- 「その谷に…詰め込んできた」: the buildings grow back from the valley floor and the lines draw in again;
- the closing words: the relief comes back to life size and to the aerial photo, the buildings to their own look,
  and the camera pulls back over the usual Shibuya.
Photos: research/photos.json (fetch_photos.py).
"""
import json
from pathlib import Path

import voice_times

here = Path(__file__).parent
STATION = [139.7016, 35.6582]

REASONS = ['銀座線は3階を走る', 'ホームは上下に重なる', '4社の路線と計画が積み重なる', '国道・鉄道・高速道路の3層',
           '坂と駅を結ぶ縦の通路', '雨水をためる地下の施設', 'いまも続く作り直し']
LINES = [  # (text, speech or None, extra pause before it)
    ('渋谷駅が複雑になった、7つの理由を、振り返ってみましょう。', '渋谷駅が複雑になった、七つの理由を、振り返ってみましょう。', 0),
    ('1つ目。銀座線は、台地からやって来たので、谷では3階を走ることになりました。', None, 0.6),
    ('2つ目。谷の底は狭いので、ホームは上下に重なりました。', None, 0.4),
    ('3つ目。4つの鉄道会社の路線と、変わり続けた計画が、1つの谷に積み重なりました。', None, 0.4),
    ('4つ目。谷の底では、国道と、鉄道と、高速道路が、3層に重なりました。', None, 0.4),
    ('5つ目。坂と駅を結ぶために、縦の通路が作られました。', None, 0.4),
    ('6つ目。谷には雨が集まるので、地下に、雨水をためる施設が作られました。', None, 0.4),
    ('7つ目。そして、いまも、作り直しが続いています。', None, 0.4),
    ('渋谷駅は、1885年に開業しました。', '渋谷駅は、千八百八十五年に開業しました。', 0.8),
    ('それから100年以上、渋谷の谷には、新しい路線や、道路や、ビルが、少しずつ足されてきました。',
     'それから百年以上、渋谷の谷には、新しい路線や、道路や、ビルが、少しずつ足されてきました。', 0.3),
    ('限られた谷の空間に、新しい施設を上へ、下へと重ねてきたのです。', None, 0.4),
    ('渋谷は、谷である。', None, 1.0),
    ('その谷に、100年以上かけて、鉄道と、道路と、ビルを、詰め込んできた。', 'その谷に、百年以上かけて、鉄道と、道路と、ビルを、詰め込んできた。', 0.8),
    ('だから、渋谷駅は、こんなに複雑になったのです。', None, 0.6),
    ('異変の理由は、谷でした。', None, 0.8),
    ('最後まで見ていただき、ありがとうございました。', None, 1.2),
    ('この動画が面白いと思ったら、チャンネル登録と、高評価を、よろしくお願いします。', None, 0.4),
    ('あなたの街の異変を、コメントで教えてください。', None, 0.4),
]
lines, t = [], 0.3
secs = voice_times.seconds([speech or text for text, speech, _ in LINES])
for (text, speech, gap), s in zip(LINES, secs):
    t += gap
    lines.append({'at': round(t, 2), 'text': text, **({'speech': speech} if speech else {})})
    t += s + 0.25
S = [ln['at'] for ln in lines]
E = [a + s for a, s in zip(S, secs)]
DURATION = round(E[-1] + 2.5, 2)


def at(sec):
    """The key's t that the inOut-eased shot reaches at sec (make_opening_shot.py)."""
    x = sec / DURATION
    return 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2


def win(a, b):
    return [round(max(a, 0) / DURATION, 4), round(min(b, DURATION) / DURATION, 4)]


CREDITS = {r['file']: r['credit'] for r in json.loads((here.parent / 'research/photos.json').read_text())}
SINK, GROW = S[11] - 0.3, S[12] + 0.3        # 「渋谷は、谷である」 / 「その谷に…詰め込んできた」
RAMP = (S[15], S[15] + 4.0)                  # the closing words: back to life size and the aerial photo

# the opening's railways and roads (shots/thumb-bg-crammed.json): on at first, gone with the buildings, back with them
crammed = json.loads((here / 'shots/thumb-bg-crammed.json').read_text())['shots'][0]['overlays']
overlays = [{**o, 'show': win(0, SINK + 1.5), 'fade': 0.02} for o in crammed]
overlays += [{**o, 'draw': win(GROW + 3.0, GROW + 6.0), 'show': win(GROW + 3.0, RAMP[0] + 1.5), 'fade': 0.02} for o in crammed]
overlays += [
    {'type': 'label', 'screen': [1700, 34], 'style': 'tag', 'color': '#ffffff', 'text': '理由 7/7  ●●●●●●●', 'show': win(0, S[15])},
    {'type': 'label', 'screen': [180, 34], 'style': 'tag', 'color': '#ffffff', 'text': '標高方向を3倍に強調', 'enter': 'none',
     'show': win(0, RAMP[1])},
    {'type': 'label', 'text': '渋谷駅', 'at': STATION, 'dot': True, 'show': win(0, S[15])},
]
for i, text in enumerate(REASONS):
    overlays.append({'type': 'label', 'screen': [1640, 100 + 58 * i], 'style': 'tag', 'color': '#ffffff',
                     'text': f'{i + 1}. {text}', 'show': win(S[1 + i] + 0.4, S[8])})
overlays += [
    {'type': 'panel', 'src': 'assets/photos/Shibuyastation-1920s-front.jpg', 'fullscreen': True,
     'caption': '大正のころの渋谷駅 (1920年代のはじめ)', 'credit': CREDITS['Shibuyastation-1920s-front.jpg'],
     'show': win(S[8], S[9] + 1.0)},
    {'type': 'counter', 'screen': [70, 130], 'caption': '渋谷駅の開業から、渋谷駅街区計画の完成の予定まで', 'value': 2034,
     'from': 1885, 'grouping': False, 'unit': '年', 'countUp': win(S[9] + 1.5, E[9]), 'show': win(S[9] + 1.0, S[10] + 1.0)},
]

WIDE = {'center': [139.7018, 35.6585], 'zoom': 16.0, 'pitch': 64, 'bearing': 10}
keys = [
    {'t': at(0), **WIDE, 'bearing': 0},
    {'t': at(S[8]), **WIDE, 'bearing': 14},
    {'t': at(SINK), **WIDE, 'zoom': 15.8, 'bearing': 20},
    {'t': at(GROW + 6.0), **WIDE, 'zoom': 16.0, 'bearing': 26},
    {'t': at(RAMP[0]), 'center': [139.7016, 35.6585], 'zoom': 16.7, 'pitch': 72, 'bearing': -20},
    {'t': at(DURATION), 'center': [139.7016, 35.6585], 'zoom': 15.9, 'pitch': 66, 'bearing': -32},
]
shot = {
    'width': 1920, 'height': 1080, 'fps': 30,
    'base': 'seamlessphoto', 'world': False, 'dem': 'gsi5a',
    'exaggeration': [[RAMP[0], 3], [RAMP[1], 1]], 'hillshade': 0.6,
    'colorRelief': {'stops': [[12, '#1b3a6b'], [20, '#2f7f9e'], [28, '#9fc7a0'], [36, '#e8d48a'], [44, '#c9773c']],
                    'opacity': [[RAMP[0], 1], [RAMP[1], 0]]},
    'plateauBuildings': {
        'manifest': 'out/plateau/manifest.json', 'heightOffset': -39, 'workers': 3,
        'opacity': [[RAMP[0], 0.3], [RAMP[1], 1]], 'outline': {'color': '#ffffff', 'opacity': 0.45},
        'grow': {'level': [[SINK, 80], [SINK + 2.5, 8], [GROW, 8], [GROW + 6.0, 45], [GROW + 6.5, 80]], 'width': 4},
    },
    'creditBar': True, 'subtitles': False,
    'credits': ['建物：国土交通省 PLATEAU (3D都市モデル) を加工', '鉄道と道路の線はOpenStreetMap'],
    'voices': {'n': {'speaker': voice_times.SPEAKER, 'name': voice_times.NAME, 'speed': voice_times.SPEED, 'color': '#ffffff'}},
    'tts': {'url': voice_times.URL, 'padStart': 0.3, 'pause': 0.25, 'padEnd': 0.4, 'wrap': 24},
    'shots': [{'duration': DURATION, 'keys': keys, 'lines': lines, 'overlays': overlays}],
}
(here / 'shots/ch8-v1.json').write_text(json.dumps(shot, ensure_ascii=False, indent=1))
print(f'{DURATION} s;', ', '.join(f'{a:.1f}' for a in S))
