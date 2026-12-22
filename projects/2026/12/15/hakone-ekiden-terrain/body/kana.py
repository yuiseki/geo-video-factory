"""全行の読み (audio_query の kana) だけを先に並べる。合成の前に目で読んで、誤読を narration.py の RESPELL で直す。"""
import json
import sys

import narration as N

for n, lines in N.chapters().items():
    if len(sys.argv) > 1 and str(n) not in sys.argv[1:]:
        continue
    for i, s in enumerate(lines):
        q = json.loads(N.post("audio_query", {"text": N.spoken(s), "speaker": N.SPEAKER}))
        print(f"{n}-{i} {s}\n    {q['kana'].replace('_', '')}", flush=True)
