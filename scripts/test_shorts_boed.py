import numpy as np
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
