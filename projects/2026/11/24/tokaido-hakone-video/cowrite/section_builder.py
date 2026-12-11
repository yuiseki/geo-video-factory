"""Build one shot file and its narration track for a section of the video.

A section is a list of cuts. Each cut names the narration fragments it plays
(ids from out/narration-v0.7/fragments.json). The cut lasts as long as its
fragments plus the same gaps the full mp3 uses (0.5 s after each fragment,
1.5 s before the first fragment of a new chapter), so the picture and the
voice stay in step without hand timing.

    build(name, cuts, base)  ->  shots/<name>.json and out/<name>_voice.wav
"""
import json
import subprocess
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NARR = ROOT / 'out' / 'narration-v0.7'
GAP_SHORT = 0.5
GAP_LONG = 1.5


def frag_seconds(fid: str) -> float:
    with wave.open(str(NARR / f'frag_{fid}.wav')) as w:
        return w.getnframes() / w.getframerate()


def cut_seconds(cut: dict) -> float:
    lead = GAP_LONG if cut.get('chapter_start') else 0.0
    return round(lead + sum(frag_seconds(f) + GAP_SHORT for f in cut['frags']), 3)


def audio_parts(cut: dict) -> list:
    parts = [NARR / 'gap_long.wav'] if cut.get('chapter_start') else []
    for f in cut['frags']:
        parts += [NARR / f'frag_{f}.wav', NARR / 'gap_short.wav']
    return parts


def build(name: str, cuts: list, base: dict) -> tuple:
    shots = []
    for c in cuts:
        s = {'duration': cut_seconds(c), 'from': c['from'], 'to': c.get('to', c['from']),
             'overlays': c['overlays']}
        for k in ('tint', 'vfxIn'):
            if k in c:
                s[k] = c[k]
        shots.append(s)
    spec = dict(base, shots=shots)
    shot_path = ROOT / 'shots' / f'{name}.json'
    shot_path.write_text(json.dumps(spec, ensure_ascii=False, indent=1))
    out_dir = ROOT / 'out' / name
    out_dir.mkdir(parents=True, exist_ok=True)
    lst = out_dir / 'voice_concat.txt'
    lst.write_text(''.join(f"file '{p}'\n" for c in cuts for p in audio_parts(c)))
    wav = out_dir / f'{name}_voice.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(lst),
                    '-c', 'copy', str(wav)], check=True)
    return shot_path, wav, sum(s['duration'] for s in shots)
