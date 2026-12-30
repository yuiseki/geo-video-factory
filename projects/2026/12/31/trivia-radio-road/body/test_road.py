import re

import road

R, make = road.R, road.make


def test_every_story_has_a_scene_and_a_title():
    assert set(road.SCENES) == set(make.ALL) and len(make.ALL) == 50
    assert {s: t.replace("|", "") for s, t in road.TITLES.items()} == {s: v[0] for s, v in R.STORIES.items()}


def test_every_line_exists_and_crosses_the_screen():
    for slug, (_, lit, spots, _, other) in road.SCENES.items():
        for spec in lit + other:
            got = road.line(spec)
            assert got, (slug, spec)
            q = R.xy(R.camera(slug), __import__("numpy").concatenate(got))
            assert ((q[:, 0] > R.LEFT) & (q[:, 0] < R.W) & (q[:, 1] > 0) & (q[:, 1] < R.SUB)).any(), (slug, spec)


def test_hidden_place_is_told_in_the_script():
    for slug, line in road.HIDE.items():
        assert line in R.STORIES[slug][1]


def test_subtitles_have_no_reading_marks():
    for _, rows in R.STORIES.values():
        for r in rows:
            if isinstance(r, str):
                assert not re.search(r"[{}|]", R.shown(r))
                assert len(R.wrap(R.shown(r), R.font(44), R.W - 200)) <= 2, r
