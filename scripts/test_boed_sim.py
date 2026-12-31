import boed_sim as s
import numpy as np
from audience import next_step as core


def test_the_fast_sampler_agrees_with_the_one_in_use():
    rng = np.random.default_rng(0)
    x = np.c_[np.ones(120), rng.random((120, 5)) < 0.3].astype(float)
    y = x @ np.array([3.1, 0.7, 0, -0.2, 0.3, 0]) + rng.normal(0, 0.4, 120)
    ours = s.Learner(1, 5, seed=1).fit(x[None], y[None], np.ones((1, 120)), steps=6000, burn=500, thin=2)
    real = core.fit_groups(x, y, core.one_format_prior(5), np.zeros(120, int), core.EDGES[0], 6000, 500)
    assert np.allclose(ours[0][0].mean(0), real.beta.mean(0), atol=0.03)
    assert np.allclose(ours[0][0].std(0), real.beta.std(0), atol=0.03)
    assert abs(ours[1][0].mean() - real.sigma.mean()) < 0.03


def test_a_row_with_no_weight_is_the_same_as_no_row():
    rng = np.random.default_rng(1)
    x = np.c_[np.ones(60), rng.random((60, 3)) < 0.4].astype(float)
    y = x @ np.array([3.4, 0.5, 0, 0]) + rng.normal(0, 0.3, 60)
    w = np.r_[np.ones(40), np.zeros(20)]
    y2 = np.where(w > 0, y, 9.0)
    a = s.Learner(1, 3, 1).fit(x[None], y2[None], w[None], steps=5000, burn=500)[0][0].mean(0)
    b = s.Learner(1, 3, 2).fit(x[None, :40], y[None, :40], w[None, :40], steps=5000, burn=500)[0][0].mean(0)
    assert np.allclose(a, b, atol=0.05)


def test_intervals_hold_the_truth_as_often_as_they_say_when_the_model_is_right():
    worlds = [s.World(s.SCENARIOS["基準"], i) for i in range(60)]
    x = np.array([w.x[: w.past] for w in worlds])
    y = np.array([w.final[: w.past] for w in worlds])
    beta, _ = s.Learner(60, x.shape[2] - 1, 3).fit(x, y, np.ones(y.shape), steps=1500, burn=300)
    lo, hi = np.quantile(beta, [0.1, 0.9], axis=1)
    truth = np.array([w.beta[0] for w in worlds])
    assert 0.74 < ((lo < truth) & (truth < hi)).mean() < 0.88


def test_results_arrive_late_and_strong_videos_look_weaker_at_first():
    w = s.World(s.SCENARIOS["基準"], 0)
    for d in range(3):
        w.publish(d, w.stock(d)[:10])
    seen = {d: w.seen(3, d) for d in range(3)}  # 4 日目の並びを決める、3 日目の夜
    assert np.isfinite(seen[1]).any() and np.isfinite(seen[2]).any()
    assert np.isnan(w.seen(2, 2)).all()  # 当日の回は、まだ見えない
    old = np.isfinite(seen[1])
    assert np.allclose(seen[1][old], w.final[w.days[1]][old])
    new = np.isfinite(seen[2])
    assert (seen[2][new] <= w.final[w.days[2]][new]).all()
    assert s.deficit(24, 4.3) > 3 * s.deficit(24, 3.0) and s.deficit(48, 4.3) == 0


def test_every_policy_meets_the_same_world():
    a, b = (s.World(s.SCENARIOS["全部のせ"], 5) for _ in range(2))
    assert np.array_equal(a.x, b.x) and np.array_equal(a.noise, b.noise)
    assert a.stock(4) == b.stock(4)


def test_repeating_the_same_kind_costs_views_only_when_the_scenario_says_so():
    for name, change in (("基準", False), ("食い合い", True)):
        w = s.World(s.SCENARIOS[name], 2)
        same = [i for i in w.stock(0) if w.hit[i]][:4]
        w.publish(0, same)
        alone = s.World(s.SCENARIOS[name], 2)
        alone.publish(0, same[-1:])
        assert (w.final[same[-1]] < alone.final[same[-1]] - 0.01) == change


def test_every_policy_picks_ten_different_videos_within_the_limit():
    for name in s.POLICIES:
        out = s.run("基準", name, [0, 1], days=2, steps=60, burn=20)
        for world in out:
            assert all(len(set(v)) == 10 for v in world["picks"]), name
            assert all(n <= 4 for n in world["hits_per_day"]), name


def test_knowing_the_truth_beats_choosing_at_random():
    good = s.run("基準", "正解を知っている", range(6), days=8, steps=30, burn=10)
    bad = s.run("基準", "でたらめ", range(6), days=8, steps=30, burn=10)
    assert sum(w["views"] for w in good) > 1.3 * sum(w["views"] for w in bad)
