from voices import stories


def test_stories():
    assert len(stories) == 27
    times = [rows[0][2] for _, rows in stories.values()]
    assert len(set(times)) == 27
    for title, rows in stories.values():
        assert title.endswith("？") and len(title) <= 40
        assert "なぜ" in title or title.startswith("もしも"), title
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
    from plan import DAYS, LONG_AT, NIGHT, TRIAL, items
    from judge import TAGS

    count = {}
    for day in DAYS:
        rows = items(day)
        at = [r["at"] for r in rows]
        assert at == sorted(set(at))
        assert LONG_AT.get(day) not in [r["time"] for r in rows]
        for r in rows:
            count[r["at"].day] = count.get(r["at"].day, 0) + 1
            tag = TAGS.get(r["slug"].split("/")[1])
            if tag and tag[3] and tag[3].startswith(day[:10]):
                assert r["time"] > LONG_AT[day], r["title"]
    assert sum(count.values()) == len(stories) + 8
    assert count.pop(22) == 1 and max(count.values()) <= 10
    assert [len(items(d)) for d in (NIGHT, TRIAL)] == [2, 8]


def test_over_goal():
    from types import SimpleNamespace as N
    from judge import over_goal

    video = lambda day, f: dict(format=f, published_at=f"{day}T10:00:00+09:00")  # noqa: E731
    data = N(videos=dict(a=video("2026-12-23", "short"), b=video("2026-12-23", "short"), c=video("2026-12-24", "long")),
             snapshots=[N(videos=dict(a=dict(views=9000), c=dict(views=20000))), N(videos=dict(a=dict(views=10000), b={}))])
    assert over_goal(data) == {"2026-12-23": 1}


def test_quantity():
    from judge import quantity, summary

    assert quantity("もしも全国の新幹線がまっすぐだったら、何キロ短くなる？") == dict(answer="数", number_in_title=False)
    assert quantity("米原と京都の間には、なぜ68キロも新幹線の駅がない？") == dict(answer="理由", number_in_title=True)
    assert quantity("もしも日本の道を全部つないだら、月まで届く？")["answer"] == "はい・いいえ"
    assert summary(["当たり"] * 2, [2.0, 3.0])["倍率の中央値"] == "保留"
    assert summary(["当たり"] * 3, [1.0, 3.0, 2.0])["倍率の中央値"] == 2.0
