"""Synthesise the narration one sentence per file, to check the reading with a transcription before any video.

    python narration/narrate.py <out_dir> [--part opening|script|all] [narration/fixes.json]
    ONLY=001,005 python ...   # re-synthesise just those fragments

The opening's lines are the 語り「…」 of opening.md (the same words as trial/make_opening_shot.py), the script's are
the "> " lines of scripts/script.md (source tags like [W] dropped, the pause lines "> (間)" left out). Uses the hakone project's tools,
projects/2026/11/24/tokaido-hakone-video/cowrite/narration/ (make_fragments.py: 雀松朱司, VOICEVOX speaker 52;
compare_asr.py; build_mp3.py), at the opening's speed (1.0), as the 富士山 project did. The fixes file has the same
form as theirs. Then, on the GPU:

    speech asr haas-ja-v1.0 --format json <out_dir>/frag_*.wav > <out_dir>/asr.jsonl
    python <hakone>/compare_asr.py <out_dir>/fragments.json <out_dir>/asr.jsonl <out_dir>/compare.json
"""
import importlib.util
import re
import sys
from pathlib import Path

P = Path(__file__).resolve().parents[1]
TOOLS = P.parents[2] / '11/24/tokaido-hakone-video/cowrite/narration'
SPEED = 1.0


def load(name):
    spec = importlib.util.spec_from_file_location(name, TOOLS / f'{name}.py')
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def opening() -> str:
    lines = [m.group(1) for m in re.finditer(r'語り「(.+?)」$', (P / 'opening.md').read_text(encoding='utf-8'), re.M)]
    assert len(lines) == 8, lines
    return '## 0. 冒頭\n' + '\n'.join('> ' + s for s in lines) + '\n'


def main(argv):
    part = 'all'
    if '--part' in argv:
        i = argv.index('--part')
        part = argv[i + 1]
        argv = argv[:i] + argv[i + 2:]
    out = Path(argv[0])
    out.mkdir(parents=True, exist_ok=True)
    md = (opening() if part in ('opening', 'all') else '') + \
         ((P / 'scripts' / 'script.md').read_text(encoding='utf-8') if part in ('script', 'all') else '')
    md = re.sub(r'^> \(間\)\n', '', md, flags=re.M)  # a pause in the script, not words to read
    (out / 'narration.md').write_text(md, encoding='utf-8')
    mf = load('make_fragments')
    mf.SPEED = SPEED
    mf.main([str(out / 'narration.md'), str(out)] + argv[1:2])


if __name__ == '__main__':
    main(sys.argv[1:])
