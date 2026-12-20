import sys
from scipy.io import wavfile
import os
from pathlib import Path
import sound as m
import numpy as np
import requests
from io import BytesIO

stories = {}
for section in (
    (
        "\n\n".join(
            p.read_text().strip()
            for p in sorted(Path("..").glob("tokyo-*/shorts/stories.txt"))
        )
    )
    .strip()
    .split("\n\n")
):
    header, *rows = section.splitlines()
    slug, title = header.split(" ", 1)
    stories[slug] = (title, [r.split() for r in rows])
if __name__ == "__main__":
    for slug, (_, rows) in stories.items():
        if len(sys.argv) > 1 and slug not in sys.argv[1:]:
            continue
        p = Path("out") / slug
        p.mkdir(parents=True, exist_ok=True)
        mix = np.zeros(30 * m.rate)
        for i, (s, _, _) in enumerate(rows):
            f = p / f"{i}.mp3"
            api = os.getenv("VOICEVOX_URL", "http://localhost:50021")
            q = requests.post(
                api + "/audio_query",
                params=dict(speaker=52, text=s),
                timeout=45,
            ).json()
            print(q["kana"], flush=True)
            q.update(speedScale=1.06, prePhonemeLength=0.08, postPhonemeLength=0.08)
            for _ in range(4):
                r = requests.post(
                    api + "/synthesis", params=dict(speaker=52), json=q, timeout=90
                )
                r.raise_for_status()
                sr, y = wavfile.read(BytesIO(r.content))
                assert sr == m.rate
                if len(y) < 4.88 * sr:
                    break
                q["speedScale"] *= len(y) / (4.8 * sr)
            assert len(y) < 4.88 * sr
            m.mp3(f, y)
            start = i * sr * 5
            mix[start : start + len(y)] = y / 32768
            print(slug, i, round(len(y) / sr, 2), flush=True)
        x = np.arange(sr * 2) / sr
        for i, key in enumerate([0, 7, 5, 9, 7, 12]):
            a = i * sr * 5
            mix[a : a + len(x)] += (
                0.022
                * np.sin(
                    2
                    * np.pi
                    * (196 + list(stories).index(slug) * 11)
                    * 2 ** (key / 12)
                    * x
                )
                * np.exp(-3 * x)
                * np.minimum(1, x * 80)
            )
        m.mp3(p / "mix.mp3", mix * 29000 / max(abs(mix)), normalize=True)
