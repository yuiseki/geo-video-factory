import json

import numpy as np
import pytest
import shorts_boed as b


def test_fit_finds_the_strong_tag():
    rng = np.random.default_rng(0)
    x = np.c_[np.ones(80), rng.integers(0, 2, (80, 3))].astype(float)
    y = 3 + x @ np.array([0, 1.0, 0, 0]) + rng.normal(0, 0.2, 80)
    beta, _ = b.fit(x, y, 800, 300)
    assert beta[:, 1].mean() > 0.6 and abs(beta[:, 2:].mean(0)).max() < 0.3


def test_ranks_are_probabilities():
    p = b.ranks(np.ones((2, 1)), np.full((5, 1), 3.5), np.full(5, 0.3))
    assert p.shape == (5, 2, 4) and np.allclose(p.sum(2), 1)


def test_a_known_answer_teaches_nothing_and_a_split_teaches():
    same = np.tile([[0.5, 0.5, 1e-12, 1e-12]], (400, 1))
    split = np.where(np.arange(400)[:, None] % 2, [[1, 1e-12, 1e-12, 1e-12]], [[1e-12, 1, 1e-12, 1e-12]])
    d = b.Design(np.stack([same, split], 1), worlds=100)
    g = d.gains()
    assert abs(g[0]) < 1e-6 and abs(g[1] - 1) < 1e-6  # 予測しにくいだけの回からは学べない
    d.add(1)
    assert abs(d.gains()[1]) < 1e-3  # 同じことを 2 回試しても、増えない


def test_at_least_one():
    p = np.zeros((1, 2, 4))
    p[..., 3] = 0.5
    assert b.at_least_one(p, [0, 1]) == 0.75


def test_rules():
    rules = dict(before=[["a/1", "b/1"]], needs=[], window={"c/1": ["2", "2"]})
    assert b.valid({"1": ["a/1"], "2": ["b/1", "c/1"]}, rules)
    assert not b.valid({"1": ["b/1"], "2": ["a/1"]}, rules)
    assert not b.valid({"1": ["c/1"]}, rules)
    assert not b.valid({"1": ["a/1", "a/2"]}, rules)
    for idea in ("line-shapes", "why-shapes", "why-routes", "trivia-january"):  # 題材がちがう回を集めた企画は、1 日に何本でもよい
        assert b.valid({"1": [f"{idea}/1", f"{idea}/2", "a/1"]}, rules)
        assert not b.valid({"1": [f"{idea}/1", f"{idea}/2", "a/1", "a/2"]}, rules)


def world(names, sr, n=400, seed=1):
    """SR の確率が sr の回を並べた、にせの予想。"""
    p = np.random.default_rng(seed).dirichlet(np.ones(3), (n, len(names)))
    sr = np.array(sr)[None, :, None]
    return np.concatenate([p * (1 - sr), np.broadcast_to(sr, (n, len(names), 1))], 2)


RULES = dict(per_day=2, sr_floor=0.5, rare=dict(tags=["道すじ", "新幹線"], per_day=1), skip=["skip/1"], before=[], needs=[], window={})


def roll(names, sr, days=("1", "2"), fixed=None, tags=None, **rules):
    return b.roll(world(names, sr), names, tags or {s: [] for s in names}, RULES | rules, list(days), fixed or {})


def test_decided_days_stay_and_skipped_videos_are_never_chosen():
    names = ["a/1", "b/1", "c/1", "d/1", "skip/1"]
    days = roll(names, [0.1] * 5, fixed={"1": ["a/1", "b/1"]}).days
    assert days["1"] == ["a/1", "b/1"] and set(days["2"]) == {"c/1", "d/1"}


def test_every_day_reaches_the_sr_floor_when_the_stock_allows():
    names = [f"{c}/1" for c in "abcdefgh"]
    got = roll(names, [0.7, 0.7] + [0.01] * 6)
    assert all(got.sr[d] >= 0.5 for d in ("1", "2"))
    assert not {"a/1", "b/1"} <= set(got.days["1"])  # 強い回を 1 日で使い切らない


def test_rare_strong_videos_are_spread_out():
    names = [f"{c}/1" for c in "abcd"]
    tags = {s: ["道すじ", "新幹線"] if s in ("a/1", "b/1") else [] for s in names}
    got = roll(names, [0.6, 0.6, 0.1, 0.1], tags=tags, sr_floor=0.99)
    assert [sum(s in ("a/1", "b/1") for s in got.days[d]) for d in ("1", "2")] == [1, 1]


def test_an_answer_never_comes_before_its_question_and_deadlines_hold():
    names = [f"{c}/1" for c in "abcdef"]
    got = roll(names, [0.1] * 6, before=[["a/1", "b/1"]], window={"f/1": ["1", "1"]})
    day = {s: d for d, v in got.days.items() for s in v}
    assert day["f/1"] == "1"
    assert "b/1" not in day or ("a/1" in day and day["a/1"] <= day["b/1"])


def test_learning_early_scores_higher_than_the_same_videos_late():
    assert b.early([1.0, 0.1]) > b.early([0.1, 1.0])  # 合計が同じでも、早く学べる並びの点が高い


def test_thompson_takes_the_strong_videos_and_keeps_the_rules():
    names = [f"{c}/1" for c in "abcdef"]
    tags = {s: ["道すじ", "新幹線"] if s in ("a/1", "b/1") else [] for s in names}
    views = np.tile([9.0, 8, 7, 6, 5, 4], (400, 1))
    got = b.roll(world(names, [0.1] * 6), names, tags, {k: v for k, v in RULES.items() if k != "sr_floor"}, ["1", "2"], {}, views=views)
    assert got.days == {"1": ["a/1", "c/1"], "2": ["b/1", "d/1"]}  # 当たりの型は 1 日 1 本の決まり


def test_thompson_tries_an_uncertain_video_as_often_as_it_may_be_the_best():
    names = ["a/1", "b/1"]
    views = np.c_[np.full(1000, 1.0), np.where(np.arange(1000) % 4 == 0, 2.0, 0.0)]  # b が上なのは 4 回に 1 回
    rules = RULES | {"per_day": 1}
    p = world(names, [0.1] * 2)
    first = [b.roll(p, names, {s: [] for s in names}, rules, ["1"], {}, seed=i, worlds=5, views=views).days["1"][0] for i in range(400)]
    assert 0.18 < first.count("b/1") / 400 < 0.32


def test_old_results_count_less():
    today = b.date(2026, 12, 31)
    assert np.allclose(b.trust(["2026-12-31", "2026-12-03"], today, 28), [1, 0.5])
    x = np.ones((80, 1))
    y = np.r_[np.full(40, 3.5), np.full(40, 4.5)] + np.random.default_rng(0).normal(0, 0.1, 80)
    even, late = b.fit(x, y, 800, 200)[0].mean(), b.fit(x, y, 800, 200, trust=np.r_[np.full(40, 0.1), np.ones(40)])[0].mean()
    assert late > even + 0.2


def test_an_early_count_is_raised_by_what_such_videos_still_gain():
    assert b.patch(4.5, 48) == 4.5
    assert abs(b.patch(3.9, 20) - 4.14) < 1e-9  # 20 時間で約 8,000 回なら、SR になる見込み
    assert b.patch(3.0, 20) < 3.1


def test_a_day_is_never_filled_with_one_kind():
    names = [f"{c}/1" for c in "abcd"]
    tags = {s: ["道すじ"] if s != "d/1" else [] for s in names}
    got = roll(names, [0.6, 0.6, 0.6, 0.1], days=("1",), tags=tags, per_day=3, caps=[dict(tags=["道すじ"], per_day=2)])
    assert "d/1" in got.days["1"]


def test_a_decided_day_with_two_from_one_project_stops_with_a_reason():
    with pytest.raises(ValueError, match="同じ企画"):
        roll(["a/1", "a/2"], [0.1, 0.1], days=("1",), fixed={"1": ["a/1", "a/2"]})


def test_every_short_with_a_window_has_features_or_is_already_scheduled():
    """要素の無い回は計算から見えないので、window に書いても黙って落ちる。"""
    rules = json.loads((b.HERE / "boed-rules.json").read_text())
    scheduled = (b.HERE / "schedule.tsv").read_text()
    known = b.tags()
    missing = [s for s in rules["window"] if s not in known and f"\t{s}\t" not in scheduled]
    assert missing == []
