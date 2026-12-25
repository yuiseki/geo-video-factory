import shorts_rank as r


def test_rank_borders():
    assert [r.rank(v) for v in (1999, 2000, 4999, 5000, 9999, 10000)] == ["N", "HN", "HN", "R", "R", "SR"]


def test_value_uses_the_reading_nearest_48h():
    assert r.settled([(47.5, 100), (48.1, 200), (90, 900)]) == 200


def test_young_video_is_not_ranked():
    assert r.settled([(3, 900), (30, 12000)]) is None


def test_gap_around_48h_is_not_ranked():
    assert r.settled([(20, 900), (60, 1200)]) is None


def test_theme_rank_needs_three_videos():
    assert r.theme_rank([20000, 30000]) == "未定"


def test_theme_rank_is_the_best_rank_half_the_videos_reach():
    assert r.theme_rank([20000, 13000, 27000, 4000]) == "SR"
    assert r.theme_rank([20000, 6000, 900, 800]) == "R"
    assert r.theme_rank([20000, 900, 800]) == "N"


def test_videos_that_were_not_delivered_are_left_out():
    assert r.delivered(36) is False
    assert r.delivered(262) is True
