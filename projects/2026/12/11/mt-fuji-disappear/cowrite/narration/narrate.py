"""Synthesise the whole narration for a radio-style listen: the opening's lines (opening.md) and then the script's.

    python cowrite/narration/narrate.py <script.md> <out_dir> [<fixes.json>] [--speed 1.1]
    ONLY=001,005 python ...   # re-synthesise just those fragments

Uses the hakone project's tool, projects/2026/11/24/tokaido-hakone-video/cowrite/narration/ (make_fragments.py:
雀松朱司, VOICEVOX speaker 52; compare_asr.py; build_mp3.py), with the speed of the opening (1.1). The "> " lines are
the narration; source tags like [AO] are dropped. The fixes file has the same form as the hakone project's.
"""
import importlib.util
import sys
from pathlib import Path

P = Path(__file__).resolve().parents[2]
TOOLS = P.parents[2] / '11/24/tokaido-hakone-video/cowrite/narration'


def load(name):
    spec = importlib.util.spec_from_file_location(name, TOOLS / f'{name}.py')
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def combined(script: Path) -> str:
    """opening.md's narration under a chapter of its own, then the script (whose chapter 0 has no "> " lines)."""
    op = [line for line in (P / 'opening.md').read_text(encoding='utf-8').splitlines() if line.startswith('> ')]
    return '## 0. 冒頭\n' + '\n'.join(op) + '\n' + script.read_text(encoding='utf-8')


def main(argv):
    speed = 1.1
    if '--speed' in argv:
        i = argv.index('--speed')
        speed = float(argv[i + 1])
        argv = argv[:i] + argv[i + 2:]
    script, out = Path(argv[0]), Path(argv[1])
    out.mkdir(parents=True, exist_ok=True)
    md = out / 'narration.md'
    md.write_text(combined(script), encoding='utf-8')
    mf = load('make_fragments')
    mf.SPEED = speed
    mf.main([str(md), str(out)] + argv[2:3])


if __name__ == '__main__':
    main(sys.argv[1:])
