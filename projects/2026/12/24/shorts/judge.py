"""12月22〜25日の追加 27 本の札と、公開 48 時間後の判定。目安は公開前に固定し、成績を見て変えない。"""

import json
import re
import sys
from statistics import median
from pathlib import Path
from voices import stories

# 札: 題材、問いの形、素材、関連動画にする長編
XMAS = "クリスマス"
SHINKANSEN = "新幹線"
LOCAL = "在来線"
STATION = "駅"
ROAD = "道"
PREF = "県と市"
PAST, DRAWN = "公開済みの長編", "新しく描いた"
TAGS = {
    "fukuoka-snow": (XMAS, "なぜ", PAST, "2026-12-23-white-christmas-odds"),
    "hokuriku-detour": (SHINKANSEN, "なぜ", DRAWN, None),
    "tokyo-1918": (XMAS, "なぜ", PAST, "2026-12-23-white-christmas-odds"),
    "loop-line": (LOCAL, "なぜ", DRAWN, None),
    "sekigahara": (SHINKANSEN, "なぜ", DRAWN, None),
    "one-night": (XMAS, "もしも", PAST, "2026-12-24-santa-delivers-japan"),
    "pacific-leap": (XMAS, "なぜ", PAST, "2026-12-24-santa-delivers-japan"),
    "route12": (ROAD, "なぜ", DRAWN, None),
    "ogasawara": (STATION, "なぜ", DRAWN, None),
    "three-dates": (XMAS, "なぜ", PAST, "2026-12-25-christmas-timezone"),
    "hours-49": (XMAS, "なぜ", PAST, "2026-12-25-christmas-timezone"),
    "total-594": (SHINKANSEN, "もしも", DRAWN, None),
    "reach-moon": (ROAD, "もしも", PAST, "2026-12-18-roads-to-the-moon"),
    "nagoya": (PREF, "なぜ", PAST, "2026-12-22-east-west-lines"),
    "tokyo-no-station": (STATION, "なぜ", DRAWN, None),
    "bridges": (ROAD, "もしも", PAST, "2026-12-18-roads-to-the-moon"),
    "new-line": (LOCAL, "なぜ", DRAWN, None),
    "highway-earth": (ROAD, "もしも", PAST, "2026-12-18-roads-to-the-moon"),
    "half-circle": (PREF, "もしも", PAST, "2026-12-16-centre-of-japan"),
    "okinawa-city": (STATION, "なぜ", DRAWN, None),
    "straightest": (SHINKANSEN, "なぜ", DRAWN, None),
    "second-prefecture": (ROAD, "なぜ", PAST, "2026-12-18-roads-to-the-moon"),
    "kanmon": (SHINKANSEN, "なぜ", DRAWN, None),
    "longest-gap": (SHINKANSEN, "なぜ", DRAWN, None),
    "shortest-gap": (SHINKANSEN, "なぜ", DRAWN, None),
    "tokaido-gap": (SHINKANSEN, "なぜ", DRAWN, None),
    "tokyo-nagoya": (SHINKANSEN, "なぜ", DRAWN, None),
}
# 問い 1 に使う 5 本。後から足した作品は入れない (当たりを引く機会が増えて、目安が甘くなるため)。
QUESTION1 = ("hokuriku-detour", "loop-line", "sekigahara", "route12", "ogasawara")
# 全再生 1 回あたりの平均視聴秒。14 以上は当たり、10 未満は外れ。
HIT, MISS, MIN_VIEWS = 14.0, 10.0, 100
GOAL = 10_000
START = "2026-12-22T22:00"  # この計画の最初の公開


def quantity(title):
    """題の札: 答えの種類 (数、はい・いいえ、理由) と、題に数が入るか。"""
    answer = "理由" if "なぜ" in title else "数" if re.search("何|いくつ|いくら", title) else "はい・いいえ"
    return dict(answer=answer, number_in_title=bool(re.search(r"\d", title)))


def summary(marks, times):
    """札 1 つ分の集計。times は、ふだんの 1 本の何倍か。3 本未満なら結論を出さない。"""
    known = [t for t in times if t is not None]
    return {m: marks.count(m) for m in ("当たり", "中間", "外れ", "保留")} | dict(
        倍率の中央値=round(median(known), 2) if len(known) >= 3 else "保留")


def per_view(v):
    """観測者の avg_view_s は見始めた人 1 人あたりなので、全再生 1 回あたりに直す。"""
    if any(v.get(k) is None for k in ("avg_view_s", "engaged_views", "views")):
        return None
    if v["views"] < MIN_VIEWS:
        return None
    return v["avg_view_s"] * v["engaged_views"] / v["views"]


def mark(sec):
    if sec is None:
        return "保留"
    return "当たり" if sec >= HIT else "外れ" if sec < MISS else "中間"


def question1(marks):
    """当たった型は、東海道の外でも当たるか。"""
    m = [marks[k] for k in QUESTION1]
    if "当たり" in m:
        return "型は東海道に限らない、と読む"
    if all(x == "外れ" for x in m):
        return "当たったのは東海道という題材だった、と読む"
    return "保留"


def over_goal(data):
    """公開した日ごとの、これまでに 1 万回を超えたショート動画の本数。目標は、毎日 1 本以上。"""
    best = {}
    for snap in data.snapshots:
        for i, v in snap.videos.items():
            best[i] = max(best.get(i, 0), v.get("views") or 0)
    out = {}
    for i, v in data.videos.items():
        if v["format"] == "short":
            day = v["published_at"][:10]
            out[day] = out.get(day, 0) + (best.get(i, 0) >= GOAL)
    return dict(sorted(out.items()))


def main(root):
    sys.path.insert(0, str(Path("../../../../../packages/pipeline").resolve()))
    from audience.badm import load
    from audience.windows import analyze

    data = load(root)
    rows = {r["id"]: r for r in analyze(data)["rows"]}
    views48 = {i: ((r.get("windows", {}).get("48") or {}).get("values") or {}).get("views") for i, r in rows.items()}
    past = [views48[i] for i, v in data.videos.items()
            if v["format"] == "short" and v["published_at"] < START and views48.get(i)]
    usual = median(past) if past else None  # ふだんの 1 本 (この計画より前の Shorts の、48 時間後の再生数の中央値)
    marks, times = {}, {}
    for s, (title, _) in stories.items():
        k = s.split("/")[1]
        hit = [i for i, v in data.videos.items() if v["title"] == title]
        got = rows.get(hit[0], {}).get("windows", {}).get("48") if len(hit) == 1 else None
        v = (got or {}).get("values") or {}
        sec = per_view(v)
        marks[k] = mark(sec)
        times[k] = v["views"] / usual if v.get("views") is not None and usual else None
        print(json.dumps(dict(title=title, tags=TAGS[k][:3], **quantity(title), per_view_s=sec and round(sec, 1),
                              views=v.get("views"), times=times[k] and round(times[k], 2), result=marks[k]), ensure_ascii=False))
    print("問い 1:", question1(marks))
    print("公開した日ごとの、1 万回を超えた本数:", over_goal(data))
    print("ふだんの 1 本を数えた本数:", len(past))
    tags = {s.split("/")[1]: quantity(t) for s, (t, _) in stories.items()}
    groups = {}
    for k in TAGS:
        q = tags[k]
        for g in (TAGS[k][0], "新幹線の外" if TAGS[k][0] != SHINKANSEN else None, "答え: " + q["answer"],
                  "新幹線 x 数" if TAGS[k][0] == SHINKANSEN and q["answer"] == "数" else None,
                  "題に数が入る" if q["number_in_title"] else "題に数が入らない"):
            if g:
                groups.setdefault(g, []).append(k)
    for g, ks in groups.items():
        print(f"{g} ({len(ks)} 本)", summary([marks[k] for k in ks], [times[k] for k in ks]))


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path("../../../../../tmp/.cache/badm").resolve())
