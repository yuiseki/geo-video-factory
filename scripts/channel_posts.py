"""YouTube の「投稿」(チャンネルのお知らせ) に付ける、正方形の画像を作る。

フィードでは 1:1 で出る (https://support.google.com/youtube/answer/7124474)。クイズの画像は、問いではなく回答に付く。
文面は projects/_release/_posts/<日>/post.md にある。
使い方: python3 scripts/channel_posts.py [quiz|straight ...]
"""

import sys

import numpy as np
import thumbnail_v51 as v51
from PIL import Image, ImageDraw, ImageFilter
from v5_dec26_29 import load
from v6_dec28 import sea, words
from v6_jan03 import tint
from v6_yearend import DARK, RED, WHITE, along, vivid

OUT = v51.ROOT / "projects/_release/_posts"
SIDE = 1080
QUIZ = {"1-tokaido": "東海道", "2-sanyo": "山陽", "3-hokuriku": "北陸", "4-joetsu": "上越"}


def square(im, left):
    return im.crop((left, 0, left + SIDE, SIDE))


def quiz():
    """新幹線ごとに、線路 (赤) と、端の駅をまっすぐ結んだ点線 (白)。縮尺は線ごとにちがう。"""
    (C,), (F,) = load("shinkansen-detours", "common"), load("farthest-from-station", "common")
    left = (1920 - SIDE) // 2
    for name, line in QUIZ.items():
        p, e = C.between(line), C.chord(line)
        (w, s), (e1, n) = p.min(0), p.max(0)
        cam = C.fit(w, s, e1, n, (left + 130, 130, left + SIDE - 130, SIDE - 130))
        g, m = Image.fromarray(C.shot("japan", cam)), Image.new("L", (1920, 1080))
        for r in F.polys("land")[0]:
            q = C.xy(cam, r)
            if q.max(0).min() > 0 and q[:, 0].min() < 1920 and q[:, 1].min() < 1080 and np.ptp(q, axis=0).sum() > 3:
                ImageDraw.Draw(m).polygon([tuple(v) for v in q.tolist()], fill=255)
        m = m.filter(ImageFilter.MedianFilter(9))  # 市町村の境のすき間を埋める
        a = np.array(Image.composite(tint(g, (24, 74, 52), (196, 226, 150)), sea(g.size), m))
        q = C.xy(cam, e)
        C.line(a, q, WHITE, 16, dash=(38, 28), halo=False)
        C.line(a, C.xy(cam, p), DARK, 52, halo=False)
        C.line(a, C.xy(cam, p), RED, 34, halo=False)
        for v in q:
            C.dot(a, *v, 30, WHITE)
        yield name, square(Image.fromarray(a), left)


def straight():
    """国道12号の直線を、地面の近くから見た画。"""
    (C,) = load("straightest-road", "common")
    p = C.DATA()["chords"]["r12"]
    im = square(vivid(along(p["a"], p["b"], 150, 420, 1150, 1330, 26).convert("RGB")), 790)
    yield "straight", words(im, ("この道は", "white", 150), ("なぜ直線？", v51.YELLOW, 175), width=1000, y=40)


DAYS = {"quiz": "2026-12-28", "straight": "2026-12-29"}

if __name__ == "__main__":
    for key in sys.argv[1:] or DAYS:
        out = OUT / DAYS[key]
        out.mkdir(parents=True, exist_ok=True)
        for name, im in globals()[key]():
            assert im.size == (SIDE, SIDE), im.size
            im.save(out / f"{name}.jpg", quality=94, subsampling=0)
            print(out / f"{name}.jpg", flush=True)
