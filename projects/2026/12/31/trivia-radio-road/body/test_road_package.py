import road_package as P


def test_every_story_has_a_source_and_a_chapter():
    assert list(P.SOURCES) == P.make.ALL
    c = P.chapters()
    assert [s for _, s in c] == P.make.PLAY
    assert c[0][0] == 0 and all(b[0] - a[0] > 40 for a, b in zip(c, c[1:]))


def test_description_fits_youtube():
    d = P.description()
    assert len(d) <= 5000 and "<" not in d and ">" not in d and "線路のなぜ" not in d and "国土数値情報" not in d
