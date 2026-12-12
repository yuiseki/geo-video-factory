"""Timeline of the opening from the measured narration (work/opening-narration, the eight lines of opening.md).

    python opening/timeline.py   # writes opening/timeline.json

Parts: the photo of the slope's sign (lines 1-2), eye level at the top of the slope (lines 3-5: Fuji, the buildings
sprout, they turn see-through), the map (lines 6-7), eye level again with the buildings in colour and the question
card (line 8). The pauses after each line are chosen here; the longest follows "ビルの壁" so the wall lands.
Times of eye_a and eye_b's events are in the shot's own seconds (from its start).
"""
import json
import subprocess
from pathlib import Path

P = Path(__file__).resolve().parent.parent
N = P / 'work/opening-narration'
START, PAUSES, TAIL = 0.2, [0.4, 0.6, 0.3, 0.7, 0.4, 0.3, 0.5], 1.2
X = 0.3  # crossfade between parts


def dur(p: Path) -> float:
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(p)],
                                capture_output=True, text=True, check=True).stdout)


frags = json.loads((N / 'fragments.json').read_text())
lines, t = [], START
for i, f in enumerate(frags):
    d = dur(N / f"frag_{f['id']}.wav")
    lines.append({'id': f['id'], 'text': f['text'], 'start': round(t, 3), 'end': round(t + d, 3)})
    t += d + (PAUSES[i] if i < len(PAUSES) else 0)
L = lines
end = round(L[-1]['end'] + TAIL, 3)
r = lambda v: round(v, 3)  # noqa: E731

a0 = r(L[2]['start'] - 0.2)          # eye-a starts (crossfade from the photo ends here)
a1 = r(L[5]['start'] - 0.2)          # the map starts
b0 = r(L[7]['start'] - 0.3)          # eye-b starts
timeline = {
    'lines': lines,
    'duration': end,
    'crossfade': X,
    # the sign: the first quote on line 1, the pasted note on line 2
    'photo': {'end': r(a0 + X), 'push': r(L[0]['start'] + 2.2), 'straighten': 0.9, 'zoom': 0.8,
              'zoom_text': r(L[0]['start'] + 3.2), 'quote1': r(L[0]['start'] + 3.9),
              'zoom_note': r(L[1]['start']), 'quote2': r(L[1]['start'] + 0.8)},
    # eye-a: Fuji in view (the hiding buildings sunk), they sprout during line 4, turn see-through during line 5
    'eye_a': {
        'start': r(a0 - X),
        'duration': r(a1 + X - (a0 - X)),
        'rise': [r(L[3]['start'] - 0.1 - (a0 - X)), r(L[3]['end'] + 0.3 - (a0 - X))],
        'through': [r(L[4]['start'] - 0.2 - (a0 - X)), r(L[4]['start'] + 1.3 - (a0 - X))],
        'through_opacity': 0.12,
    },
    # the map: without buildings on line 6, with buildings from just before line 7
    'map': {'start': a1, 'end': r(b0 + X), 'spread': [r(L[5]['start'] + 0.2), r(L[5]['start'] + 2.6)],
            'with': [r(L[6]['start'] - 0.4), r(L[6]['start'] + 2.0)]},
    # eye-b: the hiding buildings in colour, then the question card
    'eye_b': {'start': b0, 'duration': r(end - b0), 'card': r(L[7]['end'] + 0.1)},
}
(P / 'opening/timeline.json').write_text(json.dumps(timeline, ensure_ascii=False, indent=1))
print(json.dumps({k: v for k, v in timeline.items() if k != 'lines'}, ensure_ascii=False))
