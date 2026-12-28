"""冒頭の数字と地図が、最初の 1 秒から一緒に動くこと。数字の終わりが、台本の答えと合うこと。"""

import numpy as np
import pytest
import moving
from engine import picture

SLUGS = ["lake-suwa-depth/suwa-fills-up", "if-numata-dam/numata-station-underwater", "farthest-from-expressway/half-of-people",
         "tokyo-tower-reach/half-tower", "broken-mergers-map/how-many-cities", "city-growth-timelapse/kyoto-prewar-share"]  # fmt: skip


def changed(a, b):
    """地図の部分 (数字の下から) で、色が変わった画素の割合。"""
    return (np.abs(a[330:].astype(int) - b[330:]).max(2) > 40).mean()


@pytest.mark.parametrize("slug", SLUGS)
def test_map_moves_from_first_second(slug):
    f = [picture(slug, 0, u) for u in (0, 0.2, 0.6, 1)]
    assert changed(f[0], f[1]) > 0.003, "最初の 1 秒ほどで、形が変わらない"
    assert changed(f[0], f[3]) > 0.03, "場面の終わりまでに、形が大きく変わらない"


@pytest.mark.parametrize("slug", SLUGS)
def test_second_scene_continues(slug):
    """答えの場面は、問いの場面と同じ地図から始まる。"""
    assert changed(picture(slug, 0, 1), picture(slug, 1, 0)) < 0.12


def test_numbers_match_the_script():
    assert int(moving.mergers()["total"]) == 1718 - 1382
    d = moving.reach()
    lost = d["pop"][d["h"] < 999].sum() - d["pop"][d["h"] <= 173].sum()
    assert abs(lost / 1e4 - 378) < 3
    g = moving.gates()
    assert abs(np.interp(0.5, g["share"], g["d"]) - 6.1) < 0.15
    assert 300 <= float(moving.numata()["low"]) < 333
