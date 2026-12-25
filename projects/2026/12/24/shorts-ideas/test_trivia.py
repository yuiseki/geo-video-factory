from engine import load, form


def test_january():
    works = load(["trivia-january"])
    assert len(works) == 10
    assert sum("国土数値情報" in w["description"] for _, w in works.values()) == 3
    for slug, (_, w) in works.items():
        assert not form(slug, w), form(slug, w)
        assert "https://" in w["description"]
        assert all("次の動画" not in text for text, *_ in w["lines"])
