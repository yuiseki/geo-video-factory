"""「道のなぜ」50 話の画面を作る。枠、字幕、動画の組み立ては、鉄道の回の render.py をそのまま使う。

python3 road.py water | maps [話…] | sheet | video    (使い方は鉄道の回と同じ)
"""

import json
import os
import pickle
import sqlite3
import sys
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[5]
RADIO = REPO / "projects/_ideas/trivia-radio-road/radio"
os.environ["RADIO_DIR"] = str(RADIO)
sys.path[:0] = [str(HERE), str(REPO / "projects/2026/12/31/trivia-radio-rail/body")]
import flight as F  # noqa: E402
import render as R  # noqa: E402
from road_scenes import HIDE, SCENES, TITLES  # noqa: E402

make, OUT = R.make, HERE / "out"
SHORTS = REPO / "projects/2026/12/24/shorts-ideas/out/data"
EDO = REPO / "tmp/.cache/tokaido-post-town-stations/codh/gpkg/geopackage/edo-road-v4.gpkg"
BIG = REPO / "tmp/.cache/trivia-radio-road/big.geojsonl"  # OSM の motorway と trunk
HAKONE = REPO / "projects/2026/11/24/tokaido-hakone-least-cost/tokaido_hakone_wgs84.geojson"
PALE = (120, 220, 255)  # 比べる線


@lru_cache(1)
def roads():
    """今の国道と高速道路。(ref の組, 座標)。"""
    f = BIG.with_suffix(".pkl")
    if not f.exists():
        got = [json.loads(r) for r in open(BIG)]
        f.write_bytes(pickle.dumps([(tuple((g["properties"].get("ref") or "").split(";")), np.array(g["geometry"]["coordinates"])) for g in got]))
    return pickle.loads(f.read_bytes())


def parts(x):
    """入れ子の座標から、線を全部取り出す。"""
    if isinstance(x[0][0], (int, float)):
        return [np.array([p[:2] for p in x], float)]
    return [q for y in x for q in parts(y)]


@lru_cache(None)
def edo(number):
    from shapely import wkb

    db = sqlite3.connect(f"file:{EDO}?mode=ro", uri=True)
    out = []
    for (b,) in db.execute("select geom from road_codh_260731 where numbering = ?", (number,)):
        g = wkb.loads(b[8 + {0: 0, 1: 32, 2: 48, 3: 48, 4: 64}[b[3] >> 1 & 7] :])
        out += [np.array(q.coords)[:, :2] for q in getattr(g, "geoms", [g])]
    return out


def line(spec):
    """road_scenes.py の書き方から、線の列。"""
    if isinstance(spec, list):
        return parts(spec)
    if isinstance(spec, str):
        return edo(spec)
    kind, *rest = spec
    if kind == "ref":
        ref, b = rest
        return [c for r, c in roads() if ref in r and (b is None or ((c >= b[:2]) & (c <= b[2:])).all())]
    if kind != "file":
        q = max(edo(kind), key=len)
        i, j = sorted(int(np.hypot(*(q - p).T).argmin()) for p in rest)
        return [q[i : j + 1]]
    name, *keys = rest
    if name == "hakone":
        return parts(next(f["geometry"]["coordinates"] for f in json.loads(HAKONE.read_text())["features"] if f["properties"]["id"] == keys[0]))
    if name in ("rivers", "expressways"):
        rows = json.loads((SHORTS / "expressways-over-rivers-lines.json").read_text())
        return [np.array(r[3])[:, :2] for r in rows if r[0].startswith("首都高") and (name == "expressways" or r[1] == "川の上")]
    x = json.loads((SHORTS / f"{name}.json").read_text())
    for k in keys:
        x = x[k]
    return parts(x)


def base(slug):
    if not SCENES[slug][2]:
        return drawing(slug)
    cam = R.camera(slug)
    a = R.fill_water(R.terrain(cam), R.waters()[slug], lambda r: R.xy(cam, r))
    w, s, e, n = R.box(slug)
    px = lambda got: [np.round(R.xy(cam, c) * 16).astype(np.int32) for c in got]
    near = [c for _, c in roads() if c[:, 0].max() > w and c[:, 0].min() < e and c[:, 1].max() > s and c[:, 1].min() < n]
    cv2.polylines(a, px(near), False, (150, 156, 154), 2, cv2.LINE_AA, 4)
    R.strokes(a, bold_lines(slug), lambda c: R.xy(cam, c))
    return Image.fromarray(a)


@lru_cache(8)
def bold_lines(slug):
    """比べる線と、目立たせる線。(座標の列, 色, 太さ)。"""
    other = ((140, 146, 144), 3) if slug == "matsue" else (PALE, 6)
    return [([c for x in specs for c in line(x)], color, width) for specs, color, width in ((SCENES[slug][4], *other), (SCENES[slug][1], R.LINE, 8))]


def joined(cs):
    """端でつながる線を 1 本にまとめてから、点を減らす。1 km より短い枝は落とす。"""
    from shapely import MultiLineString
    from shapely.ops import linemerge

    return [F.thin(np.array(g.coords)) for g in linemerge(MultiLineString(cs)).geoms if g.length > 0.01]


@lru_cache(1)
def network():
    """広い地図に描く道。(高速道路など, 1〜2 桁の国道)。"""
    f = BIG.with_name("network.pkl")
    if not f.exists():
        fast, slow = [], []
        for row in open(BIG):
            g = json.loads(row)
            ref = (g["properties"].get("ref") or "").split(";")
            c = np.array(g["geometry"]["coordinates"])
            if g["properties"].get("highway") == "motorway":
                fast.append(c[:, :2])
            elif any(r.isdigit() and int(r) < 100 for r in ref):
                slow.append(c[:, :2])
        f.write_bytes(pickle.dumps((joined(fast), joined(slow))))
    return pickle.loads(f.read_bytes())


def ground():
    """場所の無い話の背景。遠くへ延びる 1 本の道だけ。"""
    a = np.full((R.H, R.W, 3), R.BG, np.uint8)
    c = (R.W + R.LEFT) // 2
    cv2.fillPoly(a, [np.array([[c - 24, 330], [c + 24, 330], [c + 560, 820], [c - 560, 820]], np.int32)], (52, 55, 56), cv2.LINE_AA)
    for i in range(6):
        u, v = (i / 6) ** 2, ((i + 0.5) / 6) ** 2
        cv2.fillPoly(a, [np.array([[c - 2 - 9 * u, 330 + 490 * u], [c + 2 + 9 * u, 330 + 490 * u], [c + 2 + 9 * v, 330 + 490 * v], [c - 2 - 9 * v, 330 + 490 * v]], np.int32)], R.SOFT, cv2.LINE_AA)
    return a


def drawing(slug):
    """場所の無い 5 話の絵。"""
    im = Image.fromarray(ground())
    d, c = ImageDraw.Draw(im), (R.W + R.LEFT) // 2
    white, blue = R.WHITE, (20, 84, 190)
    if slug == "exhaust":
        d.rectangle((R.LEFT, 60, R.W, 819), fill=(74, 84, 78))
        d.pieslice((c - 420, 160, c + 420, 1000), 180, 360, fill=(150, 154, 150))
        d.pieslice((c - 370, 210, c + 370, 950), 180, 360, fill=(26, 26, 30))
        d.rectangle((c - 420, 580, c - 370, 819), fill=(150, 154, 150))
        d.rectangle((c + 370, 580, c + 420, 819), fill=(150, 154, 150))
        d.rectangle((c - 370, 579, c + 370, 819), fill=(26, 26, 30))
        d.polygon([(c - 16, 560), (c + 16, 560), (c + 330, 819), (c - 330, 819)], fill=(66, 70, 70))
        for i in range(7):
            v = 0.12 + 0.88 * (i / 6) ** 1.6
            for sgn in (-1, 1):
                x, y, r = c + sgn * 200 * v, 560 - 250 * v, 5 + 12 * v
                d.ellipse((x - r, y - r / 2, x + r, y + r / 2), fill=(255, 236, 190))
    elif slug == "onigiri":
        corner = np.array([[c - 170, 190], [c + 170, 190], [c, 480]], float)
        for r, fill in ((112, white), (100, blue)):
            d.polygon([tuple(p) for p in corner], fill=fill)
            for i in range(3):
                p, q = corner[i], corner[(i + 1) % 3]
                d.line((*p, *q), fill=fill, width=2 * r)
                d.ellipse((*(p - r), *(p + r)), fill=fill)
        d.text((c, 160), "国道", white, R.font(60), anchor="mm")
        d.text((c, 285), "58", white, R.font(170), anchor="mm")
        d.text((c, 430), "ROUTE", white, R.font(44), anchor="mm")
    elif slug == "distance":
        d.rectangle((c - 12, 460, c + 12, 760), fill=R.SOFT)
        d.rounded_rectangle((c - 430, 110, c + 430, 500), 28, fill=white)
        d.rounded_rectangle((c - 418, 122, c + 418, 488), 20, fill=blue)
        d.text((c - 370, 305), "横浜", white, R.font(150), anchor="lm")
        d.text((c + 370, 305), "12km", white, R.font(130), anchor="rm")
    elif slug == "yabane":
        d.line((c + 440, 800, c + 440, 90, c + 120, 90), fill=R.SOFT, width=22, joint="curve")
        arrow = [(c + 80, 90), (c + 160, 90), (c + 160, 330), (c + 225, 330), (c + 120, 480), (c + 15, 330), (c + 80, 330)]
        d.polygon(arrow, fill=(235, 40, 40))
        mask = Image.new("L", im.size)
        ImageDraw.Draw(mask).polygon(arrow, fill=255)
        stripes = im.copy()
        for y in range(90, 480, 120):
            ImageDraw.Draw(stripes).polygon([(c, y + 60), (c + 240, y - 20), (c + 240, y + 40), (c, y + 120)], fill=white)
        im.paste(stripes, mask=mask)
    elif slug == "signal":
        lamp = [(60, 200, 130), (255, 240, 60), (235, 50, 45)]
        d.rectangle((c - 214, 300, c - 206, 800), fill=R.SOFT)
        d.rounded_rectangle((c - 440, 250, c - 10, 400), 70, fill=(58, 62, 64), outline=R.SOFT, width=4)
        d.rectangle((c + 270, 100, c + 278, 800), fill=R.SOFT)
        d.rounded_rectangle((c + 190, 130, c + 340, 560), 70, fill=(58, 62, 64), outline=R.SOFT, width=4)
        for i in range(3):
            for x, y, col in ((c - 365 + 140 * i, 325, lamp[i]), (c + 265, 205 + 140 * i, lamp[2 - i])):
                d.ellipse((x - 54, y - 54, x + 54, y + 54), fill=col)
        d.rounded_rectangle((c - 430, 205, c - 20, 262), 28, fill=white)
        d.rounded_rectangle((c + 205, 88, c + 325, 142), 26, fill=white)
    return im


def credit(slug):
    specs = SCENES[slug][1] + SCENES[slug][4]
    old = any(not isinstance(s, list) and (s[0] == "R" or s[0][0] == "R" or s[1] in ("tw-paths", "os-paths", "on-paths", "old-hokuriku-paths", "old-west-paths")) for s in specs)
    return "地形：地理院タイル ／ " + ("昔の道：江戸主要街道データセット（CODH）などを加工 ／ " if old else "") + "今の道と水面：© OpenStreetMap contributors"


R.SCENES, R.TITLES, R.HIDE, R.RADIO, R.OUT = SCENES, TITLES, HIDE, RADIO, OUT
R.STORIES = make.load((RADIO / "stories.txt").read_text())
R.credit, R.blank, R.bold_lines = credit, ground, bold_lines
F.network, F.TITLE, F.SOURCE, F.FAST = network, ("道のなぜ", "50選"), "道と湖：© OpenStreetMap contributors", (2, 2)

if __name__ == "__main__":
    what, *slugs = sys.argv[1:]
    (OUT / "maps").mkdir(parents=True, exist_ok=True)
    if what == "maps":
        for s in slugs or make.ALL:
            base(s).save(OUT / f"maps/{s}.png")
            print(s, flush=True)
    else:
        {"water": R.water, "sheet": R.sheet, "video": R.video}[what]()
