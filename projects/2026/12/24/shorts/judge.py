"""12月23〜25日の追加 22 本の札と、公開 48 時間後の判定。目安は公開前に固定し、成績を見て変えない。"""

import json
import sys
from pathlib import Path
from voices import stories

# 札: 題材、問いの形、素材、関連動画にする長編
XMAS, ROUTE, STATION = "クリスマス", "道と線路", "駅"
JOIN, BORDER = "全部つなぐと", "境目と真ん中"
PAST, DRAWN = "公開済みの長編", "新しく描いた"
TAGS = {
    "fukuoka-snow": (XMAS, "どっち", PAST, "2026-12-23-white-christmas-odds"),
    "hokuriku-detour": (ROUTE, "どこ", DRAWN, None),
    "tokyo-1918": (XMAS, "何回", PAST, "2026-12-23-white-christmas-odds"),
    "loop-line": (ROUTE, "なぜ", DRAWN, None),
    "sekigahara": (ROUTE, "なぜ", DRAWN, None),
    "one-night": (XMAS, "できるか", PAST, "2026-12-24-santa-delivers-japan"),
    "pacific-leap": (XMAS, "なぜ", PAST, "2026-12-24-santa-delivers-japan"),
    "route12": (ROUTE, "本当か", DRAWN, None),
    "ogasawara": (STATION, "どこ", DRAWN, None),
    "three-dates": (XMAS, "いくつ", PAST, "2026-12-25-christmas-timezone"),
    "hours-49": (XMAS, "なぜ", PAST, "2026-12-25-christmas-timezone"),
    "total-594": (ROUTE, "何キロ", DRAWN, None),
    "reach-moon": (JOIN, "できるか", PAST, "2026-12-18-roads-to-the-moon"),
    "nagoya": (BORDER, "どっち", PAST, "2026-12-22-east-west-lines"),
    "tokyo-no-station": (STATION, "どこ", DRAWN, None),
    "bridges": (JOIN, "どっち", PAST, "2026-12-18-roads-to-the-moon"),
    "new-line": (ROUTE, "どこ", DRAWN, None),
    "highway-earth": (JOIN, "できるか", PAST, "2026-12-18-roads-to-the-moon"),
    "half-circle": (BORDER, "何キロ", PAST, "2026-12-16-centre-of-japan"),
    "okinawa-city": (STATION, "どこ", DRAWN, None),
    "straightest": (ROUTE, "どこ", DRAWN, None),
    "second-prefecture": (JOIN, "どこ", PAST, "2026-12-18-roads-to-the-moon"),
}
# 問い 1 に使う 5 本。後から足した作品は入れない (当たりを引く機会が増えて、目安が甘くなるため)。
QUESTION1 = ("hokuriku-detour", "loop-line", "sekigahara", "route12", "ogasawara")
# 全再生 1 回あたりの平均視聴秒。14 以上は当たり、10 未満は外れ。
HIT, MISS, MIN_VIEWS = 14.0, 10.0, 100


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


def main(root):
    sys.path.insert(0, str(Path("../../../../../packages/pipeline").resolve()))
    from audience.badm import load
    from audience.windows import analyze

    data = load(root)
    rows = {r["id"]: r for r in analyze(data)["rows"]}
    marks = {}
    for s, (title, _) in stories.items():
        k = s.split("/")[1]
        hit = [i for i, v in data.videos.items() if v["title"] == title]
        got = rows.get(hit[0], {}).get("windows", {}).get("48") if len(hit) == 1 else None
        v = (got or {}).get("values") or {}
        sec = per_view(v)
        marks[k] = mark(sec)
        print(json.dumps(dict(title=title, tags=TAGS[k][:3], per_view_s=sec and round(sec, 1),
                              views=v.get("views"), result=marks[k]), ensure_ascii=False))
    print("問い 1:", question1(marks))
    for theme in dict.fromkeys(t[0] for t in TAGS.values()):
        got = [marks[k] for k in TAGS if TAGS[k][0] == theme]
        print(theme, {m: got.count(m) for m in ("当たり", "中間", "外れ", "保留")})


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path("../../../../../tmp/.cache/badm").resolve())
