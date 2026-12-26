import csv
import sys
from pathlib import Path
import narrator
import sound as m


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
        p = Path("out") / slug
        # 作品を指定しないときは、音声の無い回だけを作る。完成した回の声は替えない
        if slug not in sys.argv[1:] if len(sys.argv) > 1 else (p / "mix.mp3").exists():
            continue
        says = [r[0] for r in rows]
        clips = narrator.speak_all(says)
        p.mkdir(parents=True, exist_ok=True)
        for i, y in enumerate(clips):
            m.mp3(p / f"{i}.mp3", y)
        m.mp3(p / "mix.mp3", narrator.mix(clips), normalize=True)
        narrator.record(p, says)
        print(slug, *(round(len(y) / narrator.RATE, 2) for y in clips), flush=True)
