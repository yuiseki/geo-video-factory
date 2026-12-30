import re

import render

make = render.make


def test_every_story_has_a_scene():
    assert set(render.SCENES) == set(make.ALL)


def test_lines_and_stations_exist():
    lines = {(n, o) for n, o, _ in render.rails()}
    for slug, (_, lit, _, _) in render.SCENES.items():
        for n, o, *_ in lit:
            assert any(a == n and b.startswith(o) for a, b in lines), (slug, n, o)
        render.spots(slug)


def test_subtitles_have_no_reading_marks():
    for _, rows in render.STORIES.values():
        for r in rows:
            if isinstance(r, str):
                assert not re.search(r"[{}|]", render.shown(r))
                assert len(render.wrap(render.shown(r), render.font(44), render.W - 200)) <= 2, r


def test_wrap_keeps_every_letter():
    s = "長いあいだ、終点は、横浜駅でした。それから、まっすぐな線路の上に、駅を置きました。"
    assert "".join(render.wrap(s, render.font(58), 600)) == s


def test_screen_titles_match_the_spoken_ones():
    assert {s: t.replace("|", "") for s, t in render.TITLES.items()} == {s: v[0] for s, v in render.STORIES.items()}


def test_first_railway_goes_by_kawasaki_and_stops_at_sakuragicho():
    p = render.between("inu")
    assert abs(p - [139.697, 35.531]).sum(axis=1).min() < 0.01  # 川崎
    assert abs(p - [139.660, 35.576]).sum(axis=1).min() > 0.02  # 武蔵小杉
    assert p[:, 1].min() > 35.445
