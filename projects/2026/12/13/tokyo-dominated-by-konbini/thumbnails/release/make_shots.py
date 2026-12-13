"""Thumbnail backgrounds for the release (titles 1, 2 and 4 of _release/.../titles.md).

Each picks one shot of the finished video, drops the narration, the subtitles, the credit bar and the small text
(notes, counters, chain tags), and writes a one-shot JSON to work/thumbs/. render.sh renders its last frame.
Run from the project directory: python thumbnails/release/make_shots.py
"""
import json
from pathlib import Path

P = Path(__file__).resolve().parents[2]
OUT = P / 'work' / 'thumbs'

# name: (source JSON, shot index, overlay types kept)
PICKS = {
    '1-tokyo-peaks': ('trial/shots/opening.json', 7, {'choropleth'}),
    '2-walk-5-minutes': ('chapters/ch01.json', 5, {'polygon'}),
    '3-chain-map': ('chapters/ch04.json', 0, {'polygon'}),
}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for name, (src, i, keep) in PICKS.items():
        doc = json.load(open(P / src, encoding='utf-8'))
        shot = dict(doc['shots'][i])
        for k in ('lines', 'vfxIn'):
            shot.pop(k, None)
        shot['overlays'] = [o for o in shot['overlays'] if o['type'] in keep]
        for k in ('credits', 'voices', 'tts'):
            doc.pop(k, None)
        doc.update(creditBar=False, subtitles=False, shots=[shot])
        json.dump(doc, open(OUT / f'{name}.json', 'w', encoding='utf-8'), ensure_ascii=False)
        print(name, shot['duration'], len(shot['overlays']))


if __name__ == '__main__':
    main()
