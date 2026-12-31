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
    assert {s: t.replace("|", "") for s, t in render.TITLES.items()} == {s: render.STORIES[s][0] for s in make.ALL}


def test_only_the_part_between_the_two_stations_is_lit():
    p = render.between("tohoku")
    assert 35.9 < p[:, 1].min() and p[:, 1].max() < 37.41  # 大宮と郡山の外へ出ない


def test_hidden_place_is_told_in_the_script():
    for slug, line in render.HIDE.items():
        assert line in render.STORIES[slug][1]
