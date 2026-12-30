"""1月2日「線路のなぜ50選」の v6 サムネイル。

v6 の決まり (絵を先に決め、画面いっぱいに 1 つだけ置く) は scripts/v6_dec28.py にある。
使い方: python3 scripts/v6_radio_rail.py   (先に制作フォルダの body/render.py water を流しておく)
"""

import math
import sys

import cv2
import numpy as np
import thumbnail_v51 as v51
from PIL import Image, ImageDraw, ImageFont
from v6_dec28 import DEEP, words

sys.path.insert(0, str(v51.ROOT / "projects/2026/12/31/trivia-radio-rail/body"))
import render as R  # noqa: E402

SLUG = "2027-01/2027-01-02-trivia-radio-rail"
RED, WHITE, INK = (255, 40, 24), (255, 255, 255), (16, 18, 24)


def ground(w, s, e, n, area):
    """範囲を area (1920x1080 の中の左、上、右、下) に収めた、明るい緑の山と青い海。"""
    k = math.cos(math.radians((s + n) / 2))
    x0, y0, x1, y1 = area
    scale = min((x1 - x0) / ((e - w) * k), (y1 - y0) / (n - s))
    lon = (w + e) / 2 - ((x0 + x1) / 2 - (R.W + R.LEFT) / 2) / (k * scale)
    lat = (s + n) / 2 + ((y0 + y1) / 2 - R.SUB / 2) / scale
    cam = (lon, lat, scale, k)
    g = R.terrain(cam).astype(np.float32).mean(axis=2)
    water = g < 30
    t = np.clip((g - 40) / 120, 0, 1)[..., None]
    a = np.array([30, 92, 58.0]) * (1 - t) + np.array([206, 232, 158.0]) * t
    m = cv2.GaussianBlur(cv2.medianBlur(water.astype(np.uint8) * 255, 5), (0, 0), 1.0)[..., None] / 255.0
    return cam, (a * (1 - m) + np.array(DEEP) * m).astype(np.uint8)


def lines(cam, a, lit, w, color=RED):
    q = [np.round(R.xy(cam, c) * 16).astype(np.int32) for n, o, c in R.rails() if any(n == x and o.startswith(y) for x, y in lit)]
    for col, width in ((INK, w + 12), (color, w)):
        cv2.polylines(a, q, False, col, width, cv2.LINE_AA, 4)


def straight(cam, a, p, q, w=16):
    """まっすぐ結んだ白い点線。"""
    p, q = R.xy(cam, [p, q])
    n = max(3, int(np.hypot(*(q - p)) // 52))
    for col, width in ((INK, w + 10), (WHITE, w)):
        for i in range(n):
            u, v = p + (q - p) * (i + 0.2) / n, p + (q - p) * (i + 0.75) / n
            cv2.line(a, tuple(map(int, u)), tuple(map(int, v)), col, width, cv2.LINE_AA)


def dot(cam, a, p, r=24, color=WHITE):
    c = tuple(map(int, R.xy(cam, [p])[0]))
    cv2.circle(a, c, r + 8, INK, -1, cv2.LINE_AA)
    cv2.circle(a, c, r, color, -1, cv2.LINE_AA)


def done(a):
    return Image.fromarray(a).resize((1280, 720), Image.Resampling.LANCZOS)


def tag(im, x, y, s="線路のなぜ 50選", size=84):
    """回の名前の札。白い字に黒い地。"""
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(v51.SANS, size)
    w = d.textlength(s, font=f)
    d.rectangle((x, y, x + w + 44, y + size + 40), fill="#101014")
    d.text((x + 22, y + 18), s, "white", f, anchor="lt")
    return im


def station(name, line):
    return np.mean(R.stations()[name, line], axis=0)


def japan():
    """本州の新幹線と、50 話の本当の場所。"""
    cam, a = ground(130.2, 33.2, 141.9, 41.6, (300, 20, 1900, 1070))
    lines(cam, a, [(n, "") for n in {x[0] for x in R.rails()} if n.endswith("新幹線")], 13)
    for slug in R.SCENES:
        if R.SCENES[slug][2]:
            dot(cam, a, R.spots(slug)[0][1:], 13, (255, 255, 0))
    return words(done(a), ("線路のなぜ", "white", 190), ("50選", v51.YELLOW, 225), width=900, y=40)


def alps():
    """北陸新幹線の大回りと、まっすぐ結んだ点線。"""
    cam, a = ground(135.9, 35.55, 139.2, 37.25, (800, 60, 1900, 1000))
    lines(cam, a, [("北陸新幹線", "")], 30)
    p, q = station("長野", "北陸新幹線"), station("富山", "北陸新幹線")
    straight(cam, a, p, q, 20)
    for s in (p, q):
        dot(cam, a, s, 28)
    im = words(done(a), ("なぜ", "white", 210), ("遠回り？", v51.YELLOW, 200), width=640, y=40)
    return tag(im, 36, 560)


def ushape():
    """丸ノ内線の U の字。"""
    cam, a = ground(139.690, 35.664, 139.775, 35.737, (760, 90, 1840, 990))
    lines(cam, a, [("4号線丸ノ内線", "")], 34)
    p, q = station("池袋", "4号線丸ノ内線"), station("新宿", "4号線丸ノ内線")
    straight(cam, a, p, q, 20)
    for s in (p, q):
        dot(cam, a, s, 32)
    im = words(done(a), ("なぜ", "white", 210), ("Uの字？", v51.YELLOW, 200), width=600, y=40)
    return tag(im, 36, 560)


def render(root):
    out = root / SLUG / "thumbnails/v6"
    out.mkdir(parents=True, exist_ok=True)
    sheet = Image.new("RGB", (1920, 360))
    for i, (name, im) in enumerate((("1-japan", japan()), ("2-alps", alps()), ("3-ushape", ushape()))):
        im.save(out / f"{name}.jpg", quality=94, subsampling=0)
        sheet.paste(im.resize((640, 360), Image.Resampling.LANCZOS), (640 * i, 0))
    sheet.save(out / "preview.png")


if __name__ == "__main__":
    render(v51.ROOT / "projects/_release")
