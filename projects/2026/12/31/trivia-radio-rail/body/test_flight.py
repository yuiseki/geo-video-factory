import flight as F
import numpy as np
import render as R


def test_parts_have_no_gap_and_match_the_voice():
    parts = F.plan()
    assert parts[0][:2] == ("open", 0) and all(a[2] == b[1] for a, b in zip(parts, parts[1:]))
    assert abs(parts[-1][2] / F.FPS - sum(r[2] for r in R.timeline())) < 0.05
    assert next(p[2] for p in parts if p[0] == "fly") <= 60 * F.FPS  # 1 話目に着くまでを含む
    assert sum(p[0] == "open" for p in parts) == F.OPEN_PARTS  # 紹介は 60 秒まで
    assert [p[3][1] for p in parts if p[0] == "fly"] == R.make.ALL  # どの話へも飛んでいく
    assert all(p[2] - p[1] > 3.3 * F.FPS for p in parts if p[0] == "fly")
    assert {p[3][0] for p in parts if p[0] == "reveal"} == set(R.HIDE)


def test_path_starts_and_ends_on_the_story_maps_and_moves_smoothly():
    stops = [F.OPEN] + [F.node(s, s in R.HIDE) for s in R.make.ALL]
    for a, b in zip(stops, stops[1:]):
        assert np.allclose(F.path(a, b, 0.0), a, rtol=1e-6) and np.allclose(F.path(a, b, 1.0), b, rtol=1e-6)
        s = np.log([F.path(a, b, t).s for t in np.linspace(0, 1, 120)])
        assert np.abs(np.diff(s)).max() < 0.2, (a, b)


def test_projection_there_and_back():
    for c, flat in ((F.JAPAN, 1.0), (F.JAPAN, 0.0), (F.OPEN._replace(s=F.GLOBE), 0.0)):
        lon, lat, _ = F.screen_to_earth(c, flat)
        for y, x in ((300, 1200), (500, 900)):
            assert np.allclose(F.earth_to_screen(c, flat, [(lon[y, x], lat[y, x])])[0], (x, y), atol=0.1)


def test_landing_projection_is_the_story_map():
    c = F.node("maibara")
    p = [s[1:] for s in R.spots("maibara")]
    assert np.allclose(F.earth_to_screen(c, 1.0, p), R.xy(R.camera("maibara"), p), atol=0.01)


def test_every_letter_of_the_opening_title_is_drawn():
    a = np.zeros((F.H, F.W, 3), np.uint8)
    o = F.title_layer()
    assert np.allclose(F.title(a, 1.0), o[..., :3] * o[..., 3:] / 255, atol=0.5)
