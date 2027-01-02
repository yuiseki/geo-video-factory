import re
from voices import every, ideas, later, schedule, stock, stories


def test_stories():
    from judge import HELD

    assert len(stories) == 29 and "reach-moon" in HELD
    assert all(r[2] == "-" for _, rows in every.values() for r in rows)  # 日時は schedule.tsv だけに書く
    assert set(schedule) & set(stock) <= set(ideas)  # 在庫から出す回にも、題材と仮説を書く
    for title, rows in every.values():
        assert title.endswith("？") and len(title) <= 40
        assert len(rows) == 6 and all(len(r) == 3 for r in rows), title
        assert all(r[1].count("|") == 1 for r in rows), title
        assert max(len(x) for r in rows for x in r[1].split("|")) <= 13, title


def test_judge():
    from judge import QUESTION1, TAGS, mark, per_view, question1

    assert set(TAGS) == {s.split("/")[1] for s in stories}
    assert per_view(dict(avg_view_s=30, engaged_views=50, views=100)) == 15
    assert per_view(dict(avg_view_s=90, engaged_views=14, views=43)) is None
    assert per_view(dict(avg_view_s=30, views=1000)) is None
    assert [mark(x) for x in (14, 13.9, 9.9, None)] == ["当たり", "中間", "外れ", "保留"]
    low = {k: "外れ" for k in TAGS}
    one = QUESTION1[0]
    assert "東海道という題材" in question1(low)
    assert "限らない" in question1(low | {one: "当たり"})
    assert question1(low | {one: "保留"}) == "保留"


def test_schedule():
    from plan import DAYS, LONG_AT, NEXT, NIGHT, TRIAL, items
    from judge import TAGS

    count = {}
    for day in DAYS:
        rows = items(day)
        if day == TRIAL:
            assert len(rows) == 8 and {r["time"] for r in rows} == {"未定"}
            continue
        at = [r["at"] for r in rows]
        assert at == sorted(set(at))
        assert LONG_AT.get(day) not in [r["time"] for r in rows]
        for r in rows:
            count[r["at"].day] = count.get(r["at"].day, 0) + 1
            tag = TAGS.get(r["slug"].split("/")[1])
            if tag and tag[3] and tag[3].startswith(day[:10]):
                assert r["time"] > LONG_AT[day], r["title"]
    assert sum(count.values()) == len(schedule)  # 予定の表の回は、どれかの計画書に 1 回ずつ載る
    assert count.pop(22) == 1 and max(count.values()) <= 10
    assert [len(items(d)) for d in (NIGHT, "2026-12-24", "2026-12-25", NEXT, "2026-12-27", "2026-12-28", "2026-12-29", "2026-12-30", "2026-12-31", "2027-01-01", "2027-01-02", "2027-01-03")] == [2] + [10] * 11


def test_ideas():
    """企画の在庫から出す回は、題材と仮説を予定の表に書く。台本のある回の題材は judge.py の札を使う。"""
    from judge import LATER, TAGS
    from plan import ALL, principles

    assert ideas and not {s.split("/")[1] for s in ideas} & set(TAGS | LATER)
    for s, r in schedule.items():
        assert bool(r["題材"]) == bool(r["仮説"]) == (s in ideas), s
        title, theme = r["題"], ALL[s.split("/")[1]][0]
        assert title and theme and principles(title, theme), s
    themes = [r["題材"] for r in schedule.values() if r["題材"]]
    assert len(set(themes)) == len(themes)  # 新しい題材は 1 本ずつ


def test_documents():
    """計画書、札、台帳が、予定の表と食い違っていないこと。"""
    import json
    from pathlib import Path
    from judge import compared
    from plan import DAYS, TRIAL, base, items

    dated = {}
    for day in DAYS:
        rows = items(day)
        got = json.loads((base / f"design-{day}.json").read_text())
        assert [(g["slug"], g["time"]) for g in got] == [(r["slug"], r["time"]) for r in rows], day
        text = (base / f"plan-{day}.md").read_text()
        assert [m for m in re.findall(r"\]\(([^)]+)/video\.mp4\)", text)] == [r["slug"] for r in rows], day
        assert text.endswith(Path(f"notes-{day[5:]}.md").read_text()) or day == TRIAL
        dated |= {} if day == TRIAL else {r["slug"]: r for r in rows}
    assert set(dated) == set(schedule)
    stock_md = (base / "STOCK.md").read_text().split("\n## ")
    ready = next(x for x in stock_md if x.startswith("完成、公開日なし"))
    assert not [s for s in schedule if f"({s}/video.mp4)" in ready]
    reading = (base / "reading.md").read_text()
    for name, n in compared().items():
        assert f"{name} {n} 本" in reading, (name, n)


def test_over_goal():
    from types import SimpleNamespace as N
    from judge import over_goal

    video = lambda day, f: dict(format=f, published_at=f"{day}T10:00:00+09:00")  # noqa: E731
    data = N(videos=dict(a=video("2026-12-23", "short"), b=video("2026-12-23", "short"), c=video("2026-12-24", "long")),
             snapshots=[N(videos=dict(a=dict(views=9000), c=dict(views=20000))), N(videos=dict(a=dict(views=10000), b={}))])
    assert over_goal(data) == {"2026-12-23": 1}


def test_principles():
    from judge import PAIRS, TAGS, pairs, principles

    got = {s.split("/")[1]: principles(t, TAGS[s.split("/")[1]][0]) for s, (t, _) in stories.items()}
    assert all(got.values()), got
    for p in ("なぜ", "もしも", "数量の問い", "新幹線"):
        assert sum(p in g for g in got.values()) >= 3, p
    assert sum({"数量の問い", "新幹線"} <= set(g) for g in got.values()) >= 3
    for a, b in PAIRS:
        assert "数量の問い" in got[a] and "数量の問い" not in got[b]
        assert ("新幹線" in got[a]) == ("新幹線" in got[b])
    times = {k: 1.0 for k in TAGS} | {a: 2.0 for a, _ in PAIRS}
    assert pairs(times)["読み"] == "数量の問いが上"
    assert pairs(times | {PAIRS[0][0]: 0.5, PAIRS[1][0]: 0.5})["読み"] == "差は見えない"
    assert pairs(times | {PAIRS[0][0]: None, PAIRS[1][0]: None})["読み"] == "保留"


def test_hypotheses():
    from judge import TAGS, compare, hypotheses, principles

    assert compare([3, 3, 3], [2, 2, 2]) == "上"
    assert compare([2, 2, 2], [3, 3, 3]) == "下"
    assert compare([2.9, 2.9, 2.9], [2, 2, 2]) == "差は見えない"
    assert compare([3, 3, None], [2, 2, 2]) == "保留"
    names = {s.split("/")[1]: principles(t, TAGS[s.split("/")[1]][0]) for s, (t, _) in stories.items()}
    got = hypotheses(names, {k: 5.0 if "新幹線" in p else 1.0 for k, p in names.items()})
    assert len(got) == 7 and "保留" not in got.values(), got
    assert [w for n, w in got.items() if n.startswith("新幹線")] == ["上"]
    assert all(w == "差は見えない" for n, w in got.items() if "新幹線の外" in n), got


def test_capped():
    from judge import capped, question1

    v = {f"a{i}": dict(format="short", published_at=f"2026-12-22T{10 + i}:01:00+09:00") for i in range(10)}  # 10:01〜19:01
    v |= dict(b=dict(format="short", published_at="2026-12-22T22:02:00+09:00"),
              c=dict(format="short", published_at="2026-12-23T00:11:00+09:00"),
              d=dict(format="short", published_at="2026-12-23T10:00:00+09:00"),
              e=dict(format="long", published_at="2026-12-22T09:30:00+09:00"))
    assert capped(v) == {"b", "c"}
    marks = {"hokuriku-detour": "外れ", "loop-line": "保留", "sekigahara": "保留", "route12": "外れ", "ogasawara": "外れ"}
    marks |= {"snow-tunnel": "保留", "turn-north": "外れ"}
    stopped = ["loop-line", "sekigahara"]  # 作り直した 2 本を、代わりに読む
    assert question1(marks) == question1(marks, stopped) == "保留"
    assert "東海道という題材" in question1(marks | {"snow-tunnel": "外れ"}, stopped)
    assert "限らない" in question1(marks | {"snow-tunnel": "当たり"}, stopped)


def test_terrain():
    """地形の下絵を呼ぶ回と、配色の札が合う。"""
    import re
    from judge import LATER, TAGS, TERRAIN
    import history as h
    import railways as r
    import shinkansen as s
    import again as g
    from voices import stories as all_

    fn = {"kanmon": s.kanmon, "longest-gap": s.longest, "shortest-gap": s.shortest, "tokaido-gap": s.tokaido,
          "tokyo-nagoya": s.tokyo_nagoya, "hokuriku-detour": r.hokuriku, "loop-line": r.loop_line,
          "sekigahara": r.sekigahara, "route12": r.route12, "ogasawara": r.ogasawara, "total-594": r.total,
          "tokyo-no-station": r.no_station, "new-line": r.new_line, "straightest": r.straightest, "okinawa-city": r.okinawa,
          "snow-tunnel": g.snow_tunnel, "turn-north": g.turn_north,
          "sagami-bridge": h.sagami, "left-fuji": h.left_fuji, "hamana-lake": h.hamana, "pond-line": h.pond_line,
          "akabane-two": h.akabane, "airport-station": h.airport, "border-stone": h.border, "sapporo-grid": h.sapporo}
    import inspect
    from pathlib import Path

    # まだ日を決めていない回の題材と仮説は、probes.tsv に置いてある
    probes = [x.split("\t")[0] for x in Path("../../../../_release/_shorts/probes.tsv").read_text().splitlines()[1:]]
    for k, f in fn.items():
        src = inspect.getsource(f) + (inspect.getsource(s.strait_map) if k == "kanmon" else "")
        used = {n for n in re.findall(r'shot\("([^"]+)"', src) if isinstance(r.SPEC[n][5], int)}
        if k in ("ogasawara", "tokyo-no-station"):  # 左上の小さな枠の沖縄だけなので、地形なしと数える
            used -= {"okinawa"}
        if k == "border-stone":  # 海岸線で切り抜くためだけに使い、画には出さない
            used -= {"h-kokura"}
        assert bool(used) == (k in TERRAIN), (k, used)
        if TERRAIN.get(k) == "緑と茶":
            assert used <= set(r.TINTED), (k, used)
    assert set(TERRAIN) <= set(TAGS | LATER) | {s.split("/")[1] for s in [*ideas, *probes]} and len(all_) == len(TAGS)


def test_quantity():
    from judge import quantity, summary

    assert quantity("もしも全国の新幹線がまっすぐだったら、何キロ短くなる？") == dict(answer="数", number_in_title=False)
    assert quantity("米原と京都の間には、なぜ68キロも新幹線の駅がない？") == dict(answer="理由", number_in_title=True)
    assert quantity("もしも日本の道を全部つないだら、月まで届く？")["answer"] == "はい・いいえ"
    assert summary(["当たり"] * 2, [2.0, 3.0])["倍率の中央値"] == "保留"
    assert summary(["当たり"] * 3, [1.0, 3.0, 2.0])["倍率の中央値"] == 2.0


def test_check_sheet(tmp_path):
    from openpyxl import load_workbook

    import plan

    day = "2026-12-25"
    plan.book(day, plan.items(day)).save(p := tmp_path / "a.xlsx")
    assert not plan.filled(p)
    wb = load_workbook(p)
    b = wb["観測"]
    head = [c.value for c in b[1]]
    assert sorted({r[2].value for r in b.iter_rows(min_row=2)}) == [1, 3, 6, 24, 48]
    assert all(("<=30.0001" if r[2].value == 3 else "<=15.0001") in r[14].value for r in b.iter_rows(min_row=2))
    b.cell(2, head.index("最後まで見た割合") + 1).value = 0.49
    wb.save(p)
    assert plan.filled(p)
