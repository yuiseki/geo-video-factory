"""書き出した作品の一覧 (projects/_release/_shorts/ideas-index.tsv) を作る。公開順を決める人と、仮説ごとの集計に使う。

列: 動画、仮説 (依頼書の A1 など)、題、答え (2 行目の台詞)、注意。1 作品 1 行。
stock-notes.tsv には、注意のある作品だけを足す。すでにある行は変えない。
"""

import csv
from pathlib import Path
from engine import BASE, load

NOTES = BASE / "stock-notes.tsv"


def rows():
    works = load([f.stem.replace("_", "-") for f in sorted(Path("works").glob("*.py"))])
    return [dict(動画=s, 仮説=w.get("probe", ""), 題=w["title"], 答え=w["lines"][1][0], 注意=" ".join(w.get("note", "").split()))
            for s, (_, w) in works.items() if (BASE / s / "video.mp4").exists()]


def save(path, items):
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, list(items[0]), delimiter="\t", lineterminator="\n", quoting=csv.QUOTE_NONE, escapechar=None)
        w.writeheader()
        w.writerows(items)


if __name__ == "__main__":
    got = rows()
    save(BASE / "ideas-index.tsv", got)
    with NOTES.open(encoding="utf-8", newline="") as f:
        notes = list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))
    have = {r["動画"] for r in notes}
    for r in got:
        if r["動画"] not in have and (r["注意"] or r["仮説"]):
            notes.append({"動画": r["動画"], "扱い": "", "覚え": "。".join(x for x in (f"仮説 {r['仮説']}" if r["仮説"] else "", r["注意"]) if x)})
    save(NOTES, notes)
    print(len(got), "本")
