"""Synthesise the opening's narration lines (the "> " lines of opening.md) with the hakone project's tool.

    python opening/narrate.py [speed]   # default 1.1; writes work/opening-narration/frag_NNN.wav and fragments.json

Uses projects/2026/11/24/tokaido-hakone-video/cowrite/narration/make_fragments.py (雀松朱司, VOICEVOX speaker 52)
with its speed replaced, so that the opening fits in 30 seconds.
"""
import importlib.util
import shutil
import sys
from pathlib import Path

P = Path(__file__).resolve().parent.parent
tool = P.parents[2] / '11/24/tokaido-hakone-video/cowrite/narration/make_fragments.py'
spec = importlib.util.spec_from_file_location('make_fragments', tool)
mf = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mf)
mf.SPEED = float(sys.argv[1]) if len(sys.argv) > 1 else 1.1
out = P / 'work/opening-narration'
shutil.rmtree(out, ignore_errors=True)
mf.main([str(P / 'opening.md'), str(out)])
