"""The opening's 30 seconds as one shot, motion only (no voice yet): shots/opening-v1.json.

    python3 make_opening_shot.py   # reads shots/thumb-bg-crammed.json for the railway and road lines

0-4 s the familiar Shibuya; 4-7 the buildings turn faint; 7-11 they wither into the ground, uplands first, as the
ground turns from the aerial photo to the elevation tint; 11-16 the terrain rises 3 times and the Y-shaped valley
appears; 16-23 buildings grow back from the valley floor up; 23-30 the railways and roads draw into its bottom.
"""
import json
from pathlib import Path

here = Path(__file__).parent
DURATION = 30
lines = json.loads((here / 'shots/thumb-bg-crammed.json').read_text())['shots'][0]['overlays']
for o in lines:
    o['draw'] = [23 / DURATION, 28 / DURATION]
    o['show'] = [23 / DURATION, 1]
    o['fade'] = 0.01

# Place names, pinned to the ground so they ride up with the terrain. The station from the start (the familiar
# place); the two slopes and the two valleys of the Y once the terrain has risen and the valley shows.
PLACES = [
    ('渋谷駅', [139.7016, 35.6582], 0.5, True),
    ('道玄坂', [139.6972, 35.6576], 14.0, False),
    ('宮益坂', [139.7048, 35.6600], 14.4, False),
    ('宇田川の谷', [139.6985, 35.6614], 15.0, False),
    ('渋谷川の谷', [139.7032, 35.6628], 15.4, False),
]
labels = [
    {'type': 'label', 'text': text, 'at': at, 'dot': dot, 'show': [start / DURATION, 1], 'fade': 0.01}
    for text, at, start, dot in PLACES
]
shot = {
    'width': 1920, 'height': 1080, 'fps': 30,
    'base': 'seamlessphoto', 'world': False, 'dem': 'gsi5a',
    'exaggeration': [[11, 1], [16, 3]],
    'hillshade': 0.6,
    'colorRelief': {
        'stops': [[12, '#1b3a6b'], [20, '#2f7f9e'], [28, '#9fc7a0'], [36, '#e8d48a'], [44, '#c9773c']],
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
    'shots': [{
        'duration': DURATION,
        'keys': [
            {'t': 0, 'center': [139.7016, 35.6585], 'zoom': 16.7, 'pitch': 72, 'bearing': -25},
            {'t': 11 / DURATION, 'center': [139.7018, 35.6586], 'zoom': 16.5, 'pitch': 70, 'bearing': -10},
            {'t': 16 / DURATION, 'center': [139.7020, 35.6585], 'zoom': 16.0, 'pitch': 64, 'bearing': 5},
            {'t': 1, 'center': [139.7020, 35.6585], 'zoom': 16.2, 'pitch': 64, 'bearing': 20},
        ],
        'overlays': lines + labels,
    }],
}
(here / 'shots/opening-v1.json').write_text(json.dumps(shot, ensure_ascii=False, indent=1))
print(len(lines), 'lines,', len(labels), 'labels')
