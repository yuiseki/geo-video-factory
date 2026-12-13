"""Body section 8: 日だまりの駅を 5 位から (駒込、目白、原宿 and 日暮里 as a pair, 2 位 原宿, 1 位 日暮里, then the sky
view factors). 上野 (3 位) is made elsewhere. Narration is cached in out/sec8_sunny/.

    cd body && uv run --no-project -q --with numpy --with shapely --with pyproj --with matplotlib --with pillow python sec8_sunny.py
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "opening"))
import render_openings as R  # noqa: E402
from render_openings import (StationMap, SIDE_MAP, SUN, TRIAL, fisheye, outline, render, scene_map_pano,  # noqa: E402
                             skyline)

R.SPEECH["時間日が"] = "時間、日が"      # else 7.5時間日が runs on

def _wrap2(text, width=40):
    """Balanced lines, cut after 。 or 、 (render_openings' caption overflows past ~36 chars): two lines, or three for
    the very long ones."""
    if len(text) <= width:
        return text
    cuts = [i + 1 for i, c in enumerate(text) if c in "。、" and i + 1 < len(text)]
    n = 2 if len(text) <= 78 else 3
    best, score = None, None
    for a in cuts:
        for b in (cuts if n == 3 else [len(text)]):
            if n == 3 and b <= a:
                continue
            parts = [text[:a], text[a:b]] + ([text[b:]] if n == 3 else [])
            m = max(map(len, parts))
            if score is None or m < score:
                best, score = parts, m
    return "\n".join(best) if best else text


def _caption(fig, text):
    t = _wrap2(text)
    size = 32 if t.count("\n") < 2 else 28
    R.outline(fig.text(0.5, 0.09 if size == 32 else 0.10, t, color="white", fontsize=size, weight="bold", ha="center",
                       va="center", linespacing=1.3), size)


R.caption = _caption     # the scene functions look caption up in render_openings

LINES = [
    "ここからは、日だまりの駅を、5位から登っていきます。5位は駒込駅。北口を出て32メートル、7.5時間日が当たります。",
    "4位は目白駅。駅の北東38メートル、目白通りの歩道で、8時20分から16時まで、7.7時間です。",
    "残るは2駅。どちらも、8時から16時まで、ずっと日が当たります。",
    "2位は原宿駅。駅の南197メートルの歩道です。",
    "1位は日暮里駅。南改札口から歩いて276メートルの歩道です。",
    "時間が同じなので、空の広さで比べました。空の開け具合を表す数値で、日暮里は0.96、原宿は0.59。日暮里の方が、ずっと広い空です。",
]

_maps = {}


def side(key, label):
    if key not in _maps:
        _maps[key] = StationMap(key, label, rect=SIDE_MAP)
    return _maps[key]


def pick(name):
    return json.loads((TRIAL / "out" / "open_sky" / name / "picks.json").read_text())[0]


def best(f, key, label, u, line):
    scene_map_pano(f, side(key, label), key, f"{label}駅前の 1 位", SUN, u, line, best=True)


def fish_pair(f, u, line, named):
    """原宿 on the left, 日暮里 on the right, looking straight up. Not named: only '?' and the hours; named: station
    names and the sky view factor (picks.json svf_pointcloud)."""
    for k, (name, label) in enumerate([("原宿", "原宿"), ("日暮里", "日暮里")]):
        sky, az, el, h = skyline(name)
        ax = f.add_axes([0.06 + k * 0.5, 0.19, 0.38, 0.52], projection="polar")
        fisheye(ax, sky, az, el, 16)
        cx = 0.25 + k * 0.5
        outline(f.text(cx, 0.93, f"{label}駅前の 1 位" if named else "？ 駅前の 1 位", color=SUN, fontsize=44,
                       weight="black", ha="center", va="center"), 44)
        outline(f.text(cx, 0.86, f"冬至の日照 {h:.1f} 時間", color="white", fontsize=34, weight="bold", ha="center",
                       va="center"), 34)
        if named:
            svf = pick(name)["svf_pointcloud"]
            outline(f.text(cx, 0.79, f"空の開け具合 {svf:.2f}", color=SUN, fontsize=44, weight="black", ha="center",
                           va="center"), 44)
    R.caption(f, line)


SCENES = [
    lambda f, u, l: best(f, "駒込", "駒込", u, l),
    lambda f, u, l: best(f, "目白", "目白", u, l),
    lambda f, u, l: fish_pair(f, u, l, False),
    lambda f, u, l: best(f, "原宿", "原宿", u, l),
    lambda f, u, l: best(f, "日暮里", "日暮里", u, l),
    lambda f, u, l: fish_pair(f, u, l, True),
]

if __name__ == "__main__":
    sys.exit(render("sec8_sunny", LINES, SCENES, out=HERE / "out" / "sec8_sunny", mp4=HERE / "out" / "sec8_sunny.mp4"))
