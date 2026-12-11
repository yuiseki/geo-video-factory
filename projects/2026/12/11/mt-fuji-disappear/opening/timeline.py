"""Timeline of the opening from the measured narration (work/opening-narration, opening.md's six lines).

    python opening/timeline.py   # writes opening/timeline.json

Pauses after each line are chosen here: a long one after "ビルの壁です" so the wall lands, and after the map lines
so the colours can change. Everything else (cuts, rises, see-through) is placed against the line times.
"""
import json
import subprocess
from pathlib import Path

P = Path(__file__).resolve().parent.parent
N = P / 'work/opening-narration'
START, PAUSES, TAIL = 0.3, [0.6, 1.2, 0.6, 0.8, 1.0], 1.8


def dur(p: Path) -> float:
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(p)],
                                capture_output=True, text=True, check=True).stdout)


frags = json.loads((N / 'fragments.json').read_text())
lines, t = [], START
for i, f in enumerate(frags):
    d = dur(N / f"frag_{f['id']}.wav")
    lines.append({'id': f['id'], 'text': f['text'], 'start': round(t, 3), 'end': round(t + d, 3)})
    t += d + (PAUSES[i] if i < len(PAUSES) else 0)
end = round(lines[-1]['end'] + TAIL, 3)
L = lines
x = 0.3  # crossfade length between the eye-level shots and the map
timeline = {
    'lines': lines,
    'duration': end,
    # eye-a: cuts 1-3. The hiding buildings sprout during line 2 (in waves, the 5 red ones last, so the wall is
    # whole on "壁です"), and turn see-through during line 3.
    'eye_a': {
        'duration': round(L[3]['start'] - 0.2 + x, 3),
        'rise': [round(L[1]['start'] + 0.1, 3), round(L[1]['end'] - 0.4, 3)],
        'through': [round(L[2]['start'] + 0.3, 3), round(L[2]['end'] - 0.3, 3)],
        'through_opacity': 0.12,
    },
    # the map, cuts 4-5: without buildings during line 4, with buildings from the middle of the pause after it
    'map': {'start': round(L[3]['start'] - 0.2, 3), 'end': round(L[5]['start'] - 0.3 + x, 3),
            'with': [round(L[4]['start'] - 0.5, 3), round(L[4]['start'] + 0.7, 3)]},
    # eye-b: cut 6, the hiding buildings in colour, then the question card
    'eye_b': {'start': round(L[5]['start'] - 0.3, 3), 'duration': round(end - (L[5]['start'] - 0.3), 3),
              'card': round(L[5]['end'] + 0.1, 3)},
    'crossfade': x,
}
(P / 'opening/timeline.json').write_text(json.dumps(timeline, ensure_ascii=False, indent=1))
print(json.dumps(timeline, ensure_ascii=False))
