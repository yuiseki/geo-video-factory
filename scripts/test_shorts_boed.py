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
    for idea in ("line-shapes", "why-shapes", "why-routes", "rail-atlas", "trivia-january"):  # 題材がちがう回を集めた企画は、1 日に何本でもよい
        assert b.valid({"1": [f"{idea}/1", f"{idea}/2", "a/1"]}, rules)
        assert not b.valid({"1": [f"{idea}/1", f"{idea}/2", "a/1", "a/2"]}, rules)


def test_decided_days_stay_and_later_days_are_chosen():
    rng = np.random.default_rng(1)
    names = ["a/1", "b/1", "c/1", "d/1", "e/1", "f/1", "g/1"]
    p = rng.dirichlet(np.ones(4), (400, len(names)))
    rules = dict(days=["1", "2"], fixed_until="1", per_day=3, safe_per_day=1, stay=0, keep_bits=0, safe=["a/1", "d/1"], skip=["g/1"],
                 safe_start={"2": ["d/1"]}, before=[], needs=[], window={"d/1": ["2", "2"]})
    was = {"a/1": "1", "b/1": "1", "c/1": "1"}
    days, log, _ = b.learn_days(p, names, rules, was, b.start(p, names, rules, was))
    assert days["1"] == ["a/1", "b/1", "c/1"]  # 決まった日は、本数も中身も変えない
    assert days["2"][0] == "d/1" and set(days["2"]) == {"d/1", "e/1", "f/1"}  # 出さない回は選ばない
    assert set(log) == set(names) - {"g/1"}
