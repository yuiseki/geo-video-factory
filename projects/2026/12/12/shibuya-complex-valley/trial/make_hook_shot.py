"""The series hook before the opening: shots/hook-v1.json.

    python3 make_hook_shot.py        # needs VOICEVOX at 127.0.0.1:50021 to time the lines (voice_times.py)

The series 「地理異変探索室」 (docs/plans/monetization.md 18-23) opens every episode by showing one anomaly. Here it
is the Ginza line, a subway, running at the height of a third floor at Shibuya, shown on a real photo before the
opening's map. The reason (the valley) is kept for the closing words (make_ch8_shot.py).
"""
import json
from pathlib import Path

import voice_times

here = Path(__file__).parent
LINES = [  # (text, speech or None)
    ('渋谷駅に、異変があります。', None),
    ('地下鉄が、地上3階を走っています。', '地下鉄が、地上三階を走っています。'),
]
lines, t = [], 0.3
secs = voice_times.seconds([speech or text for text, speech in LINES])
for (text, speech), s in zip(LINES, secs):
    lines.append({'at': round(t, 2), 'text': text, **({'speech': speech} if speech else {})})
    t += s + 0.35
DURATION = round(t + 0.6, 2)

PHOTO = 'Under_the_Ginza_platform_in_Shibuya.jpg'
CREDITS = {r['file']: r['credit'] for r in json.loads((here.parent / 'research/photos.json').read_text())}
shot = {
    'width': 1920, 'height': 1080, 'fps': 30,
    'base': 'seamlessphoto', 'world': False,
    'creditBar': True, 'subtitles': False,
    'voices': {'n': {'speaker': voice_times.SPEAKER, 'name': voice_times.NAME, 'speed': voice_times.SPEED, 'color': '#ffffff'}},
    'tts': {'url': voice_times.URL, 'padStart': 0.3, 'pause': 0.25, 'padEnd': 0.4, 'wrap': 24},
    'shots': [{
        'duration': DURATION,
        'keys': [{'t': 0, 'center': [139.7016, 35.6585], 'zoom': 16.7, 'pitch': 72, 'bearing': -25},
                 {'t': 1, 'center': [139.7016, 35.6585], 'zoom': 16.7, 'pitch': 72, 'bearing': -25}],
        'lines': lines,
        'overlays': [
            {'type': 'panel', 'src': f'assets/photos/{PHOTO}', 'fullscreen': True,
             'caption': '道路の上を渡る、銀座線の渋谷駅のホーム', 'credit': CREDITS[PHOTO], 'show': [0, 1]},
        ],
    }],
}
(here / 'shots/hook-v1.json').write_text(json.dumps(shot, ensure_ascii=False, indent=1))
print(f'{DURATION} s;', ', '.join(str(ln['at']) for ln in lines))
