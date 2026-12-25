"""ショートと題材のランク (SR、R、HN、N) を、公開ページの再生回数から付ける。

使い方: python3 scripts/shorts_rank.py
題材の分け方は projects/_release/_shorts/themes.tsv (動画の id、題材)。
"""
import csv
import glob
import json
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "tmp/.cache/badm"
THEMES = ROOT / "projects/_release/_shorts/themes.tsv"
BORDERS = [("SR", 10000), ("R", 5000), ("HN", 2000), ("N", 0)]
HOURS, TOLERANCE = 48, 2
NOT_DELIVERED = 100  # 48 時間でこれ未満なら、配信そのものが止まったと見て外す


def rank(views):
    return next(name for name, low in BORDERS if views >= low)


def settled(readings):
    """公開 48 時間後に最も近い値。前後 2 時間に記録が無ければ None。"""
    near = [x for x in readings if abs(x[0] - HOURS) <= TOLERANCE]
    return min(near, key=lambda x: abs(x[0] - HOURS))[1] if near else None


def delivered(views):
    return views >= NOT_DELIVERED


def theme_rank(values):
    """題材の半分以上の回が届いた、いちばん高いランク。3 本未満は未定。"""
    if len(values) < 3:
        return "未定"
    return next(name for name, low in BORDERS if 2 * sum(v >= low for v in values) >= len(values))


def main():
    videos = {v["id"]: v for v in json.loads((CACHE / "videos.json").read_text()) if v["format"] == "short"}
    readings = {i: [] for i in videos}
    for path in sorted(glob.glob(str(CACHE / "public/*.json"))):
        shot = json.loads(Path(path).read_text())
        now = datetime.fromisoformat(shot["taken_at"])
        for i, x in shot["videos"].items():
            if i in videos and x.get("views") is not None:
                hours = (now - datetime.fromisoformat(videos[i]["published_at"])).total_seconds() / 3600
                readings[i].append((hours, x["views"]))
    with THEMES.open() as f:
        theme = {row["id"]: row["theme"] for row in csv.DictReader(f, delimiter="\t")}
    done, waiting = {}, []
    for i, v in videos.items():
        n = settled(readings[i])
        if n is None:
            waiting.append((readings[i][-1][1] if readings[i] else 0, theme.get(i, "未分類"), v["title"]))
        elif delivered(n):
            done.setdefault(theme.get(i, "未分類"), []).append((n, v["title"]))
    values = [n for rows in done.values() for n, _ in rows]
    print(f"48 時間の値がある回 {len(values)} 本")
    for name, _ in BORDERS:
        k = sum(rank(n) == name for n in values)
        print(f"  {name:2} {k:2} 本 {k / len(values):.0%}")
    for name, rows in sorted(done.items(), key=lambda x: -sorted(n for n, _ in x[1])[len(x[1]) // 2]):
        print(f"\n{name}: {theme_rank([n for n, _ in rows])} ({len(rows)} 本)")
        for n, title in sorted(rows, reverse=True):
            print(f"  {rank(n):2} {n:6} {title}")
    print("\n48 時間の値がまだ無い回 (いまの再生回数)")
    for n, name, title in sorted(waiting, reverse=True):
        print(f"     {n:6} [{name}] {title}")


if __name__ == "__main__":
    main()
