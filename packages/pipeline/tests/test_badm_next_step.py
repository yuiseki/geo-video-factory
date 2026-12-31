import numpy as np
import pytest

from audience import next_step as d


def test_what_shorts_teach_carries_over_to_long_videos():
    rng = np.random.default_rng(0)
    t = rng.integers(0, 2, (90, 2)).astype(float)  # 要素 0 だけが強い
    fmt = np.r_[np.zeros(80), np.ones(10)].astype(bool)  # 長編は 10 本だけ
    y = np.where(fmt, 1.6, 3.3) + t @ np.array([0.8, 0.0]) + rng.normal(0, 0.2, 90)
    x = d.two_format_matrix(t, fmt)
    m = d.fit_groups(x, y, d.two_format_prior(2), noise=fmt.astype(int), low=np.where(fmt, 1.0, np.log10(2000)), draws=800, burn=300)
    new = d.two_format_matrix(np.array([[1.0, 0.0], [0.0, 1.0]]), np.array([True, True]))
    strong, weak = (m.beta @ new.T).mean(0)
    assert strong - weak > 0.4
    assert m.sigma.shape == (800, 2)


def test_a_drop_in_delivery_is_not_blamed_on_the_ideas():
    rng = np.random.default_rng(1)
    t = np.r_[np.ones(6), np.zeros(6), rng.integers(0, 2, 60)][:, None].astype(float)
    fmt, late = np.r_[np.ones(12), np.zeros(60)].astype(bool), np.r_[np.zeros(6), np.ones(6), np.zeros(60)].astype(bool)
    y = np.where(fmt, 2.2, 3.3) - 1.2 * late + rng.normal(0, 0.15, 72)  # 要素に力は無く、後の長編だけ届かない
    m = d.fit_groups(d.two_format_matrix(t, fmt, late), y, d.two_format_prior(1), fmt.astype(int), np.where(fmt, 1.0, 3.3), 800, 300)
    now = m.beta @ d.two_format_matrix(np.zeros((1, 1)), np.array([True]), np.array([True])).T
    assert now.mean() < 1.5


def test_expected_views_are_capped():
    mean, sigma = np.array([[3.0]]), np.array([[0.5]])
    free = d.expected_views(mean, sigma, cap=1e12)[0, 0]
    assert free == pytest.approx(1000 * np.exp((0.5 * np.log(10)) ** 2 / 2), rel=1e-6)
    assert d.expected_views(mean, sigma, cap=2000)[0, 0] < min(free, 2000)


def world(n=400, seed=0):
    """2 つの仮説。行動 0 と 1 は、どちらの仮説が正しいかで良し悪しが入れ替わる。行動 2 はいつも同じ。"""
    first = np.random.default_rng(seed).random(n) < 0.5
    reward = np.c_[np.where(first, 2.0, 0.0), np.where(first, 0.0, 2.0), np.full(n, 0.9)]
    clear = np.where(first[:, None], [[1.0, 0.0]], [[0.0, 1.0]])
    p = np.stack([clear, clear[:, ::-1], np.full((n, 2), 0.5)], 1)
    return reward, np.clip(p, 1e-12, 1)


def test_learning_is_worth_what_it_improves_in_later_choices():
    reward, p = world()
    future = lambda m: 10 * m.max(-1)  # noqa: E731  # 残り 10 枠を、いちばん良い行動で埋める
    v = d.information_value(reward, p, future)
    assert v[0] == pytest.approx(v[1])
    assert 9 < v[0] < 11  # 平均 1 の賭けが、確実な 2 に変わる
    assert v[2] == pytest.approx(0, abs=1e-9)  # 何も学べない


def test_information_that_cannot_change_a_later_choice_is_worth_nothing():
    reward, p = world()
    reward[:, 2] = 5.0  # どちらの仮説でも行動 2 が最良
    assert d.information_value(reward, p, lambda m: 10 * m.max(-1)) == pytest.approx([0, 0, 0], abs=1e-9)
    assert (d.information_value(*world(), lambda m: 0 * m.max(-1)) == 0).all()  # 残りの枠が無い


def test_results_on_their_way_shrink_what_is_left_to_learn():
    rng = np.random.default_rng(3)
    beta = rng.normal([1.0, 2.0], [0.5, 0.5], (4000, 2))
    worlds = list(d.after_pending(beta, np.tile([[1.0, 0.0]], (20, 1)), np.full(20, 0.4), worlds=200, seed=1))
    left = np.mean([w.std(0) for w in worlds], 0)
    assert left[0] == pytest.approx(1 / np.sqrt(1 / 0.25 + 20 / 0.16), rel=0.1)
    assert left[1] == pytest.approx(0.5, rel=0.05)  # 試していない要素は、分からないまま
    assert np.concatenate(worlds).std(0) == pytest.approx([0.5, 0.5], rel=0.1)  # 結果を見る前の幅は変わらない
    assert np.allclose(next(d.after_pending(beta, np.zeros((0, 2)), np.zeros(0), worlds=1)), beta)


def test_future_fills_every_slot_with_the_best_and_respects_the_daily_limit():
    m = np.array([[3.0, 2.0, 1.0]])
    assert d.top_slots(m, slots=2) == pytest.approx([5.0])
    assert d.top_slots(m, slots=9) == pytest.approx([6.0])  # 在庫より多くは埋まらない
    assert d.daily_mix(m, per_day=5, limit=3, days=2) == pytest.approx([2 * (3 * 3 + 2 * 2)])


def test_correlated_draws_count_for_fewer_independent_ones():
    rng, rho, x = np.random.default_rng(3), 0.8, [0.0]
    for e in rng.normal(size=20000):
        x.append(rho * x[-1] + e)
    assert d.effective_draws(np.array(x)) == pytest.approx(20001 * (1 - rho) / (1 + rho), rel=0.2)
    assert d.effective_draws(rng.normal(size=4000)) > 3000
    assert d.effective_draws(np.ones(10)) == 10


def test_useless_results_look_less_useful_with_more_draws():
    def gain(n):
        rng = np.random.default_rng(4)
        got = []
        for _ in range(40):
            reward = rng.normal(0, 1, (n, 10))
            p = rng.dirichlet(np.ones(4), (n, 5))  # 良し悪しと無関係な結果
            got.append(d.information_value(reward, p, lambda m: m.max(-1)).mean())
        return np.mean(got)

    few, many = gain(200), gain(3200)
    assert few > 0  # 本当の学びは 0
    assert many < few / 2
