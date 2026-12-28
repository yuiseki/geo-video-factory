"""Shorts の札と、公開 48 時間後の判定。目安は公開前に固定し、成績を見て変えない。

4 つの原則の比べに入れるのは TAGS の回だけ。LATER の 8 本と、企画の在庫から出す回 (予定の表に題材のある回) は、
題材ごとに数字を並べるだけにする。公開の日時は projects/_release/_shorts/schedule.tsv から読む。
"""

import json
import re
import sys
from datetime import datetime, timedelta
from statistics import median
from pathlib import Path
from voices import ideas, later, schedule, stories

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
    "ogasawara": (STATION, "数量", DRAWN, None),
    "three-dates": (XMAS, "数量", PAST, "2026-12-25-christmas-timezone"),
    "hours-49": (XMAS, "なぜ", PAST, "2026-12-25-christmas-timezone"),
    "total-594": (SHINKANSEN, "もしも", DRAWN, None),
    "reach-moon": (ROAD, "もしも", PAST, "2026-12-18-roads-to-the-moon"),
    "nagoya": (PREF, "なぜ", PAST, "2026-12-22-east-west-lines"),
    "tokyo-no-station": (STATION, "数量", DRAWN, None),
    "bridges": (ROAD, "もしも", PAST, "2026-12-18-roads-to-the-moon"),
    "new-line": (LOCAL, "なぜ", DRAWN, None),
    "highway-earth": (ROAD, "数量", PAST, "2026-12-18-roads-to-the-moon"),
    "half-circle": (PREF, "もしも", PAST, "2026-12-16-centre-of-japan"),
    "okinawa-city": (STATION, "なぜ", DRAWN, None),
    "straightest": (SHINKANSEN, "なぜ", DRAWN, None),
    "second-prefecture": (ROAD, "なぜ", PAST, "2026-12-18-roads-to-the-moon"),
    "kanmon": (SHINKANSEN, "なぜ", DRAWN, None),
    "longest-gap": (SHINKANSEN, "数量", DRAWN, None),
    "shortest-gap": (SHINKANSEN, "なぜ", DRAWN, None),
    "tokaido-gap": (SHINKANSEN, "なぜ", DRAWN, None),
    "tokyo-nagoya": (SHINKANSEN, "数量", DRAWN, None),
    "snow-tunnel": (LOCAL, "なぜ", DRAWN, None),
    "turn-north": (SHINKANSEN, "なぜ", DRAWN, None),
}
# 昔の道、鉄道、街の成り立ちの 8 本。問いは「なぜ」にそろえた
ROADS, TRAINS, BORDERS = "昔の道と線路", "今の新幹線と鉄道", "境目と街の成り立ち"
LATER = {
    "sagami-bridge": (ROADS, "なぜ", DRAWN, None),
    "left-fuji": (ROADS, "なぜ", DRAWN, None),
    "hamana-lake": (ROADS, "なぜ", DRAWN, None),
    "pond-line": (TRAINS, "なぜ", DRAWN, None),
    "akabane-two": (TRAINS, "なぜ", DRAWN, None),
    "airport-station": (TRAINS, "なぜ", DRAWN, None),
    "border-stone": (BORDERS, "なぜ", DRAWN, None),
    "sapporo-grid": (BORDERS, "なぜ", DRAWN, None),
}
HELD = [s.split("/")[1] for s in stories if s not in schedule]  # 出すのをやめた回と、公開日が決まっていない回
# 問い 1 に使う 5 本。後から足した作品は入れない (当たりを引く機会が増えて、目安が甘くなるため)。
QUESTION1 = ("hokuriku-detour", "loop-line", "sekigahara", "route12", "ogasawara")
# 全再生 1 回あたりの平均視聴秒。14 以上は当たり、10 未満は外れ。
HIT, MISS, MIN_VIEWS = 14.0, 10.0, 100
# 11 本目以降で配信が止まった 2 本 -> 題と画を作り直して、もう一度出す回。問い 1 は、代わりにこちらを読む
REDO = {"loop-line": "snow-tunnel", "sekigahara": "turn-north"}
GOAL = 10_000
START = "2026-12-22T22:00"  # この計画の最初の公開


def quantity(title):
    """題の札: 答えの種類 (数、はい・いいえ、理由) と、題に数が入るか。"""
    answer = "理由" if "なぜ" in title else "数" if re.search("何|いくつ|いくら", title) else "はい・いいえ"
    return dict(answer=answer, number_in_title=bool(re.search(r"\d", title)))


# 地形の下絵の配色。ここに無い回は、地形を使わない
TERRAIN = dict.fromkeys(("sekigahara", "loop-line", "straightest", "hokuriku-detour"), "灰色") | dict.fromkeys(
    ("new-line", "okinawa-city", "kanmon", "longest-gap", "route12", "shortest-gap", "tokaido-gap", "tokyo-nagoya",
     "snow-tunnel", "turn-north",
     "sagami-bridge", "left-fuji", "hamana-lake", "pond-line", "akabane-two", "airport-station",
     "gifu-hashima", "ibaraki-pass", "ofunato", "hakodate",
     "tomei", "tatsuno", "hakone", "gotemba", "iida", "iroha", "tsuruga", "iiyama"),
    "緑と茶")

# 題材の似た 2 本の組。左が数量の問い、右が「なぜ」か「もしも」
PAIRS = (("longest-gap", "tokaido-gap"), ("tokyo-nagoya", "kanmon"), ("tokyo-no-station", "okinawa-city"),
         ("ogasawara", "route12"), ("highway-earth", "bridges"), ("three-dates", "hours-49"))


def principles(title, theme):
    """題の 4 つの原則のうち、当てはまるもの。1 つの作品に 2 つ以上付くことがある。"""
    return [n for n, hit in (("なぜ", "なぜ" in title), ("もしも", title.startswith("もしも")),
                             ("数量の問い", quantity(title)["answer"] == "数"), ("新幹線", theme == SHINKANSEN or "新幹線" in title)) if hit]


def compared():
    """予定のある回のうち、4 つの原則の比べに入る本数。11 本目以降で配信が止まった 2 本は入れない。"""
    got = [principles(t, TAGS[k][0]) for s, (t, _) in stories.items() if (k := s.split("/")[1]) not in [*HELD, *REDO]]
    return {"比べる回": len(got)} | {f"「{p}」": sum(p in g for g in got) for p in ("なぜ", "もしも", "数量の問い", "新幹線")}


def pairs(times):
    """組ごとに、数量の問いの再生が多かったかを数える。6 組のうち 5 組以上が同じ向きなら、もう一度試す。"""
    got = [times[a] > times[b] for a, b in PAIRS if times[a] is not None and times[b] is not None and times[a] != times[b]]
    up, down = got.count(True), got.count(False)
    word = "数量の問いが上" if up >= 5 else "数量の問いが下" if down >= 5 else "差は見えない" if up + down == len(PAIRS) else "保留"
    return dict(数量が上=up, 数量が下=down, 読み=word)


def compare(inside, outside):
    """原則の付いた回と付かない回の、倍率の中央値の比べ。1.5 倍以上の開きがあれば、差があると読む。"""
    a, b = ([t for t in g if t is not None] for g in (inside, outside))
    if min(len(a), len(b)) < 3:
        return "保留"
    a, b = median(a), median(b)
    return "上" if a >= 1.5 * b else "下" if b >= 1.5 * a else "差は見えない"


def hypotheses(names, times):
    """4 つの原則の仮説。新幹線の力と混ざらないように、ほかの 3 つは新幹線の外だけでも比べる。
    names は 作品 -> 原則の並び。"""
    out = {}
    for p in ("なぜ", "もしも", "数量の問い", "新幹線"):
        for where, ks in (("全体", list(names)), ("新幹線の外", [k for k in names if "新幹線" not in names[k]])):
            if p == "新幹線" and where != "全体":
                continue
            a, b = [k for k in ks if p in names[k]], [k for k in ks if p not in names[k]]
            out[f"{p} ({where}、{len(a)} 本と {len(b)} 本)"] = compare([times[k] for k in a], [times[k] for k in b])
    return out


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


def question1(marks, stopped=()):
    """当たった型は、東海道の外でも当たるか。"""
    m = [marks[REDO.get(k, k) if k in stopped else k] for k in QUESTION1]
    if "当たり" in m:
        return "型は東海道に限らない、と読む"
    if m and all(x == "外れ" for x in m):
        return "当たったのは東海道という題材だった、と読む"
    return "保留"


def capped(videos):
    """1 日の 11 本目以降の Shorts。配信がほぼ止まるので、比べに入れない。
    1 日は 9 時 (日本時間) で区切る。12 月 20〜23 日朝の公開は、1〜10 時のどこで区切っても同じ結果になる。"""
    count, out = {}, set()
    for i, v in sorted(videos.items(), key=lambda x: x[1]["published_at"]):
        if v["format"] == "short":
            day = (datetime.fromisoformat(v["published_at"]) - timedelta(hours=9)).date()
            count[day] = count.get(day, 0) + 1
            if count[day] > 10:
                out.add(i)
    return out


def by_theme(videos, rows, out):
    """比べに入れない回を、題材ごとに並べる。48 時間後の再生数、継続した割合、全再生 1 回あたりの秒。結論は出さない。"""
    got = {}
    shown = {s: (t, LATER[s.split("/")[1]][0]) for s, (t, _) in later.items() if s in schedule}
    shown |= {s: (r["題"], r["題材"]) for s, r in ideas.items()}
    for s, (title, theme) in shown.items():
        hit = [i for i, v in videos.items() if v["title"] == title]
        v = {}
        if len(hit) == 1 and hit[0] not in out:
            v = ((rows.get(hit[0], {}).get("windows", {}).get("48") or {}).get("values")) or {}
        sec = per_view(v)
        got.setdefault(theme, []).append(
            dict(題=title, 再生=v.get("views"), 継続=v.get("stayed_rate"), 秒=sec and round(sec, 1)))
    return got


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
    out = capped(data.videos)
    views48 = {i: ((r.get("windows", {}).get("48") or {}).get("values") or {}).get("views") for i, r in rows.items()}
    past = [views48[i] for i, v in data.videos.items()
            if v["format"] == "short" and v["published_at"] < START and views48.get(i) and i not in out]
    usual = median(past) if past else None  # ふだんの 1 本 (この計画より前の Shorts の、48 時間後の再生数の中央値)
    marks, times, big, stopped = {}, {}, {}, []
    for s, (title, _) in stories.items():
        k = s.split("/")[1]
        hit = [i for i, v in data.videos.items() if v["title"] == title]
        got = rows.get(hit[0], {}).get("windows", {}).get("48") if len(hit) == 1 and hit[0] not in out else None
        v = (got or {}).get("values") or {}
        sec = per_view(v)
        marks[k] = mark(sec)
        big[k] = v.get("views")
        times[k] = v["views"] / usual if v.get("views") is not None and usual else None
        print(json.dumps(dict(title=title, tags=TAGS[k][:3], **quantity(title), per_view_s=sec and round(sec, 1),
                              views=v.get("views"), times=times[k] and round(times[k], 2), result=marks[k],
                              capped=bool(set(hit) & out)), ensure_ascii=False))
        if set(hit) & out:
            stopped.append(k)
    print("1 日の 11 本目以降なので比べに入れない:", stopped)
    print("出すのをやめた回と、公開日が決まっていない回:", HELD)
    print("問い 1:", question1(marks, stopped))
    print("公開した日ごとの、1 万回を超えた本数:", over_goal(data))
    print("ふだんの 1 本を数えた本数:", len(past))
    names = {s.split("/")[1]: principles(t, TAGS[s.split("/")[1]][0]) for s, (t, _) in stories.items()
             if s.split("/")[1] not in stopped + HELD}
    tags = {s.split("/")[1]: quantity(t) for s, (t, _) in stories.items()}
    groups = {}
    for k in names:
        q = tags[k]
        two = principles(next(t for s, (t, _) in stories.items() if s.endswith("/" + k)), TAGS[k][0])
        for g in (*("原則: " + p for p in two), "題材: " + TAGS[k][0], "答え: " + q["answer"],
                  "新幹線の外" if "新幹線" not in two else None,
                  "新幹線 x " + ("数量の問い" if "数量の問い" in two else "なぜ") if "新幹線" in two else None,
                  "数量の問い x 新幹線の外" if "数量の問い" in two and "新幹線" not in two else None,
                  "地形: " + TERRAIN.get(k, "なし"),
                  "題に数が入る" if q["number_in_title"] else None):
            if g:
                groups.setdefault(g, []).append(k)
    for name, word in hypotheses(names, times).items():
        print("仮説", name, word)
    for p in ("なぜ", "もしも", "数量の問い", "新幹線"):
        seen = [big[k] for k in names if p in names[k] and big[k] is not None]
        print(f"{p}: 48 時間で 1 万回を超えたのは {sum(v > GOAL for v in seen)} 本 (数字のある {len(seen)} 本のうち)")
    print("6 組の比べ:", pairs(times))
    for g, ks in sorted(groups.items()):
        print(f"{g} ({len(ks)} 本)", summary([marks[k] for k in ks], [times[k] for k in ks]))
    for theme, got in by_theme(data.videos, rows, out).items():
        print("題材", theme, got)


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path("../../../../../tmp/.cache/badm").resolve())
