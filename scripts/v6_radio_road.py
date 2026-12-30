"""1月3日「道のなぜ50選」の v6 サムネイル。絵の型は、前の日の「線路のなぜ50選」(v6_radio_rail.py) とそろえる。

使い方: python3 scripts/v6_radio_road.py
"""

import sys

import cv2
import numpy as np
import thumbnail_v51 as v51
from PIL import Image
from v6_dec28 import words

sys.path.insert(0, str(v51.ROOT / "projects/2026/12/31/trivia-radio-road/body"))
import road  # noqa: E402  (v6_radio_rail が読む render を、先に道路の回にする)
import v6_radio_rail as T  # noqa: E402

SLUG = "2027-01/2027-01-03-trivia-radio-road"
NAME = "道のなぜ 50選"


def lines(cam, a, specs, w):
    q = [np.round(T.R.xy(cam, c) * 16).astype(np.int32) for s in specs for c in road.line(s)]
    for col, width in ((T.INK, w + 12), (T.RED, w)):
        cv2.polylines(a, q, False, col, width, cv2.LINE_AA, 4)


def japan():
    """江戸時代の主な街道と、50 話の本当の場所。"""
    cam, a = T.ground(130.2, 33.2, 141.9, 41.6, (300, 20, 1900, 1070))
    lines(cam, a, ["R001", "R002", "R003", "R004", "R005", "R201", "R400", "R700", "R701", "R900"], 11)
    for slug, scene in road.SCENES.items():
        if scene[2]:
            T.dot(cam, a, scene[2][0][1:], 13, (255, 255, 0))
    return words(T.done(a), ("道のなぜ", "white", 200), ("50選", v51.YELLOW, 225), width=900, y=40)


def chuo():
    """中央道の大回りと、東京と名古屋をまっすぐ結んだ点線。"""
    cam, a = T.ground(136.8, 34.95, 139.8, 36.2, (640, 330, 1880, 1000))
    lines(cam, a, road.SCENES["chuo"][1][:3], 28)
    p, q = (139.625, 35.671), (136.92, 35.27)
    T.straight(cam, a, p, q, 20)
    for s in (p, q):
        T.dot(cam, a, s, 28)
    im = words(T.done(a), ("なぜ", "white", 210), ("遠回り？", v51.YELLOW, 200), width=640, y=30)
    return T.tag(im, 36, 560, NAME)


def ring():
    """首都高速の都心環状線。"""
    cam, a = T.ground(139.725, 35.645, 139.79, 35.70, (760, 60, 1860, 1020))
    lines(cam, a, road.SCENES["ring"][1], 36)
    im = words(T.done(a), ("なぜ", "white", 210), ("輪なの？", v51.YELLOW, 200), width=640, y=40)
    return T.tag(im, 36, 560, NAME)


def render(root):
    out = root / SLUG / "thumbnails/v6"
    out.mkdir(parents=True, exist_ok=True)
    sheet = Image.new("RGB", (1920, 360))
    for i, (name, im) in enumerate((("1-japan", japan()), ("2-chuo", chuo()), ("3-ring", ring()))):
        im.save(out / f"{name}.jpg", quality=94, subsampling=0)
        sheet.paste(im.resize((640, 360), Image.Resampling.LANCZOS), (640 * i, 0))
    sheet.save(out / "preview.png")


if __name__ == "__main__":
    render(v51.ROOT / "projects/_release")
