"""Body section 4: 日陰の 3 駅 (28 位 渋谷、29 位 有楽町、30 位 神田). Each station is two lines: the day on a full map,
then its best spot's panorama beside the map. Narration is cached in out/sec4_shade/.

    cd body && uv run --no-project -q --with numpy --with shapely --with pyproj --with matplotlib --with pillow python sec4_shade.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "opening"))
import numpy as np  # noqa: E402
import render_openings as R  # noqa: E402
from render_openings import StationMap, SIDE_MAP, scene_map_day, scene_map_pano, render  # noqa: E402

# what VOICEVOX misreads here: 一番日の当たらない came out as イチバンビノ
R.SPEECH["一番日の当たらない"] = "一番、日の当たらない"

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

NAVY = "#8fb4ff"
LINES = [
    "28位は、渋谷駅です。冬至の渋谷駅前は、お昼の12時でも、日なたの歩道が1割ほどしかありません。",
    "渋谷駅前で一番長く日が当たるのは、新南改札から歩いて176メートルの歩道です。それでも、日が当たるのは8時40分から12時半までの、3.8時間です。",
    "29位は、有楽町駅です。有楽町駅前は、お昼の12時でも、日なたの歩道が7%しかありません。",
    "有楽町駅前で一番長く日が当たるのは、駅から61メートルの歩道です。合わせて3.7時間、13時40分には、ビルに隠れます。",
    "そして30位、山手線で一番日の当たらない駅前は、神田駅です。",
    "神田駅前で一番長く日が当たるのは、西口から歩いて270メートルの歩道です。朝の日は届かず、10時40分にやっと日が差して、14時10分には隠れます。合わせて3時間です。",
]

_maps = {}


def full(key, label):
    if (key, "full") not in _maps:
        _maps[(key, "full")] = StationMap(key, label)
    return _maps[(key, "full")]


def side(key, label):
    if (key, "side") not in _maps:
        _maps[(key, "side")] = StationMap(key, label, rect=SIDE_MAP)
    return _maps[(key, "side")]


def hide_time(name):
    sky, az, el, _ = R.skyline(name)
    on = np.array([R.lit(sky, a, e) for a, e in zip(az, el)])
    ts = 8 + np.arange(len(az)) * 10 / 60
    return float(ts[np.nonzero(on)[0][-1]] + 10 / 60)


def pano(fig, key, label, u, line, knots):
    """scene_map_pano with the clock tied to the narration: knots are (fraction of the line, clock hours) pairs that
    the clock passes through (the last lit time is among them), so the 'ビルに隠れる' tag appears when it is spoken."""
    last = hide_time(key)
    at = [k for k, t in knots if abs(t - last) < 1e-6][0]
    ku = [0.0] + [k for k, _ in knots] + [1.0]
    kt = [8.0] + [t for _, t in knots] + [16 - 1e-6]
    t = float(np.interp(u, ku, kt))
    # scene_map_pano maps u -> t by [0, 0.5, 1] -> [8, last, 16]; hand it the u that gives this t
    u2 = float(np.interp(t, [8, last, 16 - 1e-6], [0, 0.5, 1]))
    scene_map_pano(fig, side(key, label), key, f"{label}駅前の 1 位", NAVY, u2, line, at=0.5)


SCENES = [
    lambda f, u, l: scene_map_day(f, full("渋谷", "渋谷"), u, l, title="28 位 渋谷駅前", stop=12),
    # "8時40分" about 0.70 through the line, "12時半" about 0.83
    lambda f, u, l: pano(f, "渋谷", "渋谷", u, l, [(0.70, 8 + 40 / 60), (0.83, 12.5)]),
    lambda f, u, l: scene_map_day(f, full("有楽町", "有楽町"), u, l, title="29 位 有楽町駅前", stop=12),
    # "13時40分には、ビルに" about 0.885
    lambda f, u, l: pano(f, "有楽町", "有楽町", u, l, [(0.885, 13 + 40 / 60)]),
    lambda f, u, l: scene_map_day(f, full("神田", "神田"), u, l, title="30 位 神田駅前"),
    # "10時40分" about 0.62, "14時10分" about 0.79
    lambda f, u, l: pano(f, "神田", "神田", u, l, [(0.62, 10 + 40 / 60), (0.79, 14 + 10 / 60)]),
]

if __name__ == "__main__":
    sys.exit(render("sec4_shade", LINES, SCENES, out=HERE / "out" / "sec4_shade", mp4=HERE / "out" / "sec4_shade.mp4"))
