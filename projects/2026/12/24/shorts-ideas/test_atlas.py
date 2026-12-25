from engine import form, load


def test_atlas():
    episodes = load(["rail-atlas"])
    assert len(episodes) >= 20
    for slug, (_, w) in episodes.items():
        assert not form(slug, w), (slug, form(slug, w))
        assert "N02-2025" in w["description"]
        assert w["note"]


def test_map_measurements():
    from engine import module
    from pytest import approx, skip

    atlas = module("rail-atlas")
    if not atlas.DATA.is_file():
        skip("Run projects/_ideas/rail-atlas/measure.py with N02-25 first")
    expected = {
        "boso": (56.17, 92.49),
        "joetsu": (176.62, 192.58),
        "enoden": (6.09, 9.84),
        "hokkaido": (119.57, 148.66),
        "shikoku": (80.64, 126.06),
        "chuo": (102.36, 121.04),
        "hakodate": (152.65, 285.55),
        "kyushu": (222.49, 256.42),
        "metro": (10.33, 14.18),
        "sanyo": (485.43, 554.14),
        "twin": (0.51, 44.32),
        "coast": (489.73, 3.18),
        "tohoku": (86.36, 1.76),
        "strait": (0.70, 104.81),
        "ise": (92.56, 0.09),
        "north": (831.36, 887.46),
        "island": (860.88, 887.46),
        "ferry": (104.81, 152.66),
        "seto": (36.86, 98.53),
        "inland": (255.46, 268.20),
    }
    for key, distances in expected.items():
        assert [v for _, v in atlas.metrics(key)] == approx(distances, abs=0.01), key


def test_personalised_description():
    for slug, (_, work) in load(["rail-atlas"]).items():
        assert "。" in work["intro"] and work["intro"] in work["description"], slug
