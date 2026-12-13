"""The credit bar names PLATEAU exactly when a frame shows a composed panorama (PLATEAU++ walls)."""
import matplotlib.pyplot as plt

import render_openings as ro


def bar(draw):
    fig = plt.figure(figsize=(19.2, 10.8), dpi=100)
    extra = draw(fig)
    ro.credit(fig, extra if isinstance(extra, str) else None)
    text = fig.texts[-1].get_text()
    plt.close(fig)
    return text


def test_panorama_frame_credits_plateau():
    t = bar(lambda f: ro.scene_one(f, "渋谷", "渋谷駅前の 1 位", ro.SUN, 0.5, 0.62, "x"))
    assert "PLATEAU" in t and t.count("PLATEAU") == 1


def test_map_frame_credits_osm_not_plateau():
    m = ro.StationMap("渋谷", "渋谷")
    t = bar(lambda f: ro.scene_map_day(f, m, 0.5, "x"))
    assert "PLATEAU" not in t and "OpenStreetMap" in t


def test_ring_frame_credits_neither():
    t = bar(lambda f: ro.scene_ring(f, 0.5, "x", ro.stations()))
    assert "PLATEAU" not in t and "OpenStreetMap" not in t


def test_3d_pair_credits_plateau_once():
    t = bar(lambda f: ro.scene_3d_pair(f, 0.5, "x"))
    assert t.count("PLATEAU") == 1 and "地理院タイル" in t


def test_long_bar_fits_the_frame():
    m = ro.StationMap("渋谷", "渋谷", rect=ro.SIDE_MAP)
    fig = plt.figure(figsize=(19.2, 10.8), dpi=100)
    ro.scene_map_pano(fig, m, "渋谷", "渋谷駅前の 1 位", ro.SUN, 0.5, "x", at=0.62)
    ro.credit(fig)
    t = fig.texts[-1]
    assert "PLATEAU" in t.get_text() and "OpenStreetMap" in t.get_text()
    assert t.get_window_extent(renderer=fig.canvas.get_renderer()).width <= ro.W - 40 + 1
    plt.close(fig)
