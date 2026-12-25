import csv
import sys
from scipy.io import wavfile
import os
from pathlib import Path
import sound as m
import numpy as np
import requests
from io import BytesIO



def load(name):
    """作品 -> (題, [台詞, 字幕, "-"] の 6 行)。公開の日時は schedule.tsv に書く。"""
    out = {}
    for section in Path(name).read_text().strip().split("\n\n"):
        header, *rows = section.splitlines()
        slug, title = header.split(" ", 1)
        out[slug] = (title, [r.split(" ") for r in rows])
    return out


BASE = Path("../../../../_release/_shorts")


def read_schedule():
    """公開の予定。作品 -> 予定、題材、仮説、題。日時を書く場所は、この表だけ。"""
    with (BASE / "schedule.tsv").open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))
    out = {r["動画"]: r | {"題": (BASE / r["動画"] / "title.md").read_text().strip()} for r in rows}
    assert len(out) == len(rows) == len({r["予定"] for r in rows}), "作品か時刻が重なっている"
    return out


stories = load("stories.txt")  # 12月22日の計画から作った 29 本。4 つの原則を比べる
later = load("stories-26.txt")  # 昔の道、鉄道、街の成り立ちの 8 本。比べには入れない
stock = load("stories-stock.txt")  # 新幹線の在庫 4 本
every = stories | later | stock
schedule = read_schedule()
ideas = {s: r for s, r in schedule.items() if s not in stories | later}  # ../shorts-ideas と stories-stock.txt の回。題材と仮説は予定の表に書く

if __name__ == "__main__":
    for slug, (_, rows) in every.items():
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
                * np.sin(2 * np.pi * (220) * 2 ** (key / 12) * x)
                * np.exp(-3 * x)
                * np.minimum(1, x * 80)
            )
        m.mp3(p / "mix.mp3", mix * 29000 / max(abs(mix)), normalize=True)
