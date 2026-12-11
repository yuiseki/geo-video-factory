"""Checks for analysis/slope-boxes.py: the corridor geometry, and that the boxes cover every corridor."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import pytest
from pyproj import Geod
from shapely.geometry import box as sbox
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('slope_boxes', HERE / 'slope-boxes.py')
sb = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sb)

DATA = json.loads(sb.SLOPES.read_text())
FUJI = tuple(DATA['fuji'])
GEOD = Geod(ellps='WGS84')


@pytest.mark.parametrize('slope', DATA['slopes'], ids=lambda s: s['name'])
def test_corridor_end_is_3km_toward_fuji(slope):
    lon, lat = slope['at']
    end = sb.corridor_end(lon, lat, FUJI)
    az, _, d = GEOD.inv(lon, lat, *end)
    fuji_az = GEOD.inv(lon, lat, *FUJI)[0] % 360
    assert d == pytest.approx(3000, rel=0.01)
    assert abs(az % 360 - fuji_az) < 0.5                # flat earth vs the geodesic
    assert 243 < az % 360 < 255                         # Tokyo to Fuji: about 245-250, 244-254 at the ends


@pytest.mark.parametrize('slope', DATA['slopes'], ids=lambda s: s['name'])
def test_corridor_box_holds_slope_and_end_with_margin(slope):
    lon, lat = slope['at']
    corr = unary_union([sbox(*b) for b in sb.corridor_boxes(lon, lat, FUJI)])
    for p in ((lon, lat), sb.corridor_end(lon, lat, FUJI)):
        q = sbox(p[0] - 0.003, p[1] - 0.003, p[0] + 0.003, p[1] + 0.003)   # about 270 x 330 m
        assert corr.contains(q)
    for b in sb.corridor_boxes(lon, lat, FUJI):
        assert sb.fits(b)


def test_every_corridor_is_covered_by_written_boxes():
    boxes = sb.read_boxes(sb.EXISTING) + sb.read_boxes(sb.OUT)
    cover = unary_union([sbox(*b) for b in boxes])
    for s in DATA['slopes']:
        corr = unary_union([sbox(*b) for b in sb.corridor_boxes(*s['at'], FUJI)])
        assert corr.difference(cover).area < 1e-9, s['name']


def test_written_boxes_match_the_plan_and_fit():
    _, _, new = sb.plan()
    assert sb.OUT.read_text().split() == [sb.fmt(b) for b in new]
    for b in new:
        assert sb.fits(b)
    covered = unary_union([sbox(*b) for b in sb.read_boxes(sb.EXISTING)])
    for b in new:
        assert not covered.contains(sbox(*b))
