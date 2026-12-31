import package


def test_every_story_has_a_source_and_a_chapter():
    assert list(package.SOURCES) == package.make.ALL
    c = package.chapters()
    assert [s for _, s in c] == package.make.PLAY
    assert c[0][0] == 0 and all(b[0] - a[0] > 40 for a, b in zip(c, c[1:]))


def test_description_fits_youtube():
    d = package.description()
    assert len(d) <= 5000 and "<" not in d and ">" not in d


def test_clock():
    assert [package.clock(s) for s in (0, 61.9, 3600)] == ["0:00", "1:01", "1:00:00"]
