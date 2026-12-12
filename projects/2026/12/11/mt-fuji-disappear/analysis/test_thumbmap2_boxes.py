"""Checks for analysis/thumbmap2-boxes.py: the frame fits the 636x540 panel, and every box file together covers the
frame plus its upstream toward Fuji."""
from __future__ import annotations

import importlib.util
import math
from pathlib import Path

import pytest
from pyproj import Geod
from shapely.geometry import Point, box as sbox
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('thumbmap2_boxes', HERE / 'thumbmap2-boxes.py')
tb = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tb)
G = Geod(ellps='WGS84')


def all_boxes():
    return [b for f in (tb.THUMBMAP, tb.SLOPES, tb.OUT) for b in tb.sb.read_boxes(f)]


def test_frame_fits_panel_aspect():
    w, s, e, n = tb.frame()
    my = tb._merc_y
    ratio = math.radians(e - w) / (my(n) - my(s))
    assert ratio == pytest.approx(636 / 540, rel=2e-3)
    for lon, lat in ((139.700, 35.690), (139.701, 35.658), (139.7111, 35.7302), (139.7705, 35.7283)):
        assert w < lon < e and s < lat < n          # Shinjuku, Shibuya, Ikebukuro, Nippori


def test_frame_and_upstream_covered_by_all_box_files():
    cover = unary_union([sbox(*b) for b in all_boxes()])
    assert tb.needed().difference(cover).area < 1e-10


def test_every_frame_point_has_3km_toward_fuji_covered():
    cover = unary_union([sbox(*b) for b in all_boxes()]).buffer(1e-9)
    w, s, e, n = tb.frame()
    for i in range(9):
        for j in range(9):
            lon, lat = w + (e - w) * i / 8, s + (n - s) * j / 8
            az = G.inv(lon, lat, *tb.FUJI)[0]
            for d in range(0, 3001, 250):
                p = G.fwd(lon, lat, az, d)[:2]
                assert cover.contains(Point(p)), (lon, lat, d)


def test_written_boxes_match_the_plan_and_fit():
    _, new = tb.plan()
    assert tb.OUT.read_text().split() == [tb.sb.fmt(b) for b in new]
    for b in new:
        assert tb.sb.fits(b)
