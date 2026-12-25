import shorts_eig as e


def test_more_samples_teach_less():
    got = [e.gain(e.posterior([3.0] * n, 3.3, 0.34, 0.26)[1], 0.26) for n in (0, 1, 3, 10)]
    assert got == sorted(got, reverse=True) and abs(got[0] - 0.72) < 0.01


def test_posterior_moves_to_the_data():
    center, var = e.posterior([4.0] * 50, 3.0, 0.3, 0.3)
    assert center > 3.95 and var < 0.3**2 / 50
    assert e.posterior([], 3.0, 0.3, 0.3) == (3.0, 0.3**2)


def test_chance_is_half_at_the_goal():
    assert abs(e.chance(4.0, 0.1, 0.3) - 0.5) < 1e-9


def test_fit_finds_themes_that_differ():
    _, between, within = e.fit([[2.9, 3.0, 3.1], [3.9, 4.0, 4.1], [3.4, 3.5, 3.6]])
    assert between > within
