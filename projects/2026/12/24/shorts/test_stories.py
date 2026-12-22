from voices import stories


def test_stories():
    assert len(stories) == 22
    times = [rows[0][2] for _, rows in stories.values()]
    assert len(set(times)) == 22
    for title, rows in stories.values():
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
    from plan import DAYS, LONG_AT, items
    from judge import TAGS

    for day in DAYS:
        rows = items(day)
        times = [r["time"] for r in rows]
        assert len(rows) == 10 and times == sorted(set(times))
        assert LONG_AT[day] not in times
    for day in DAYS:
        for r in items(day):
            tag = TAGS.get(r["slug"].split("/")[1])
            if tag and tag[3] and tag[3].startswith(day):
                assert r["time"] > LONG_AT[day], r["title"]
