"""The solar-time window: the Building Standards Act counts shade from 8:00 to 16:00 true solar time (真太陽時)."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[3] / "packages" / "pipeline"))

from open_sky import solar_noon_clock, solar_window  # noqa: E402


def test_tokyo_noon_on_the_2026_solstice_is_11_39():
    # 国立天文台 暦計算室, 東京 2026-12-22: 南中 11:39 (to the minute)
    h = solar_noon_clock(139.7414, 35.6581, "2026-12-22")
    assert abs(h - (11 + 39 / 60)) < 1 / 60


def test_window_is_four_hours_either_side_of_noon():
    start, end = solar_window(139.7414, 35.6581, "2026-12-22")
    noon = solar_noon_clock(139.7414, 35.6581, "2026-12-22")
    assert abs(start - (noon - 4)) < 1e-9 and abs(end - (noon + 4)) < 1e-9


def test_east_of_tokyo_noon_comes_earlier():
    west = solar_noon_clock(139.70, 35.68, "2026-12-22")
    east = solar_noon_clock(139.78, 35.68, "2026-12-22")
    assert 0 < (west - east) * 60 < 0.5      # 0.08 degrees of longitude: about 19 seconds
