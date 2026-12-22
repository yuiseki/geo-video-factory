from trial import order, cell, pairs, effect, verdict


def test_allocation():
    assert len(order) == 8
    assert sorted(map(cell, order)) == sorted(["00", "01", "10", "11"] * 2)
    for two in pairs().values():
        assert len(two) == 2
        assert all(a != b for a, b in zip(*map(cell, two)))
    for i in (0, 1):  # 公開順の合計が有無で等しい
        assert sum(n for n, s in enumerate(order, 1) if cell(s)[i] == "1") == 18
    assert all(a.split("/")[0] != b.split("/")[0] for a, b in zip(order, order[1:]))


def test_effects_separate():
    for i in (0, 1):
        v = {s: 15 + 10 * (cell(s)[i] == "1") for s in order}
        assert effect(v, i)["mean"] == 10
        assert effect(v, 1 - i)["mean"] == 0
        assert verdict(effect(v, i), "avg_view_s") == "上がる方向の候補"
        assert verdict(effect(v, 1 - i), "avg_view_s") == "保留"


def test_missing_is_hold():
    v = dict.fromkeys(order, 20)
    v[order[0]] = None
    assert effect(v, 0) is None and verdict(None, "stayed_rate") == "保留"


def test_story_rows_have_three_columns():
    from voices import stories

    for title, rows in stories.values():
        assert len(rows) == 6 and all(len(r) == 3 for r in rows), title
        assert all(r[1].count("|") == 1 for r in rows), title
