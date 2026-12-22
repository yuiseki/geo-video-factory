"""冒頭。opening/candidates/opening.mp4 を書く。語りは opening/narration.py。

1 行目: 小田原の空から箱根の山へ寄る (問い)。2 行目: 予想の点線を、実測の断面が裏切る (異変)。
3 行目: 断面を裏返して、下る 6 区。4 行目: 伏せた 10 本の棒 (この動画で確かめること)。
"""
import importlib.util
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "body"))
import common as C  # noqa: E402

km, z, _ = C.profile()
BOX = (110, 210, 1810, 850)
prof = C.Relief(km, z, BOX, 960, [(86.7, 102.9, C.UP), (102.9, 107.5, C.DOWN)])
k5, z5 = C.leg5()
down = C.Relief(k5, z5, (110, 260, 1810, 850), 960, [(0, 16.2, C.DOWN), (16.2, 20.8, C.UP)], flip=True)
plate = C.Plate("wall", 12)
GAPS = C.spread()["now"]


def hanko():
    p = C.REPO / ".agents/skills/geo-video-thumbnail/assets/ihen_stamp.py"
    spec = importlib.util.spec_from_file_location("ihen_stamp", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.direct_hanko(230, color=(181, 34, 25))


stamp = hanko()


def frame(im, t, ch):
    t2, t2b = ch.at(1), ch.at(1, "オ")          # 「往路の登りの」
    t3, t4 = ch.at(2), ch.at(3)
    if t < t2 - 0.1:
        im = plate.frame(t / (t2 + 0.6))
        u = C.ramp(t, 0.15, 0.35)
        C.runs(im, (90, 190), [("箱根駅伝の ", 76, C.WHITE, "serif"), ("5区", 128, (255, 112, 92), "serif"), (" は", 76, C.WHITE, "serif")], "l", u, 5, C.DARK)
        C.text(im, (90, 246), "なぜ特別なのか？", 128, C.WHITE, "serif", "la", C.ramp(t, ch.at(0, "ナ") - 0.1), 5, C.DARK)
        C.caption(im, C.W - 60, 60, "高さは1.6倍に強調", 28, 1, "r")
        return im
    if t < t3 - 0.1:
        a = t - t2 + 0.1
        x0, y0, x1, y1 = BOX
        base = y1 - 6
        C.runs(im, (110, 130), [("往路の高低差", 64, C.INK, "serif"), ("   東京・大手町 → 芦ノ湖  107.5km", 36, C.MUTED, "bold")])
        C.dashed(im, (x0, base), (x1, y1 - 728 / 960 * (y1 - y0)), C.MUTED, 6, u=C.ease(a / 0.9), alpha=1 - 0.55 * C.ramp(t, t2 + 2.0))
        C.text(im, (900, 470), "予想", 44, C.MUTED, "bold", "rm", C.win(t, t2 + 0.5, ch.at(1, "ロクジュウ") - 0.1))
        flat = C.ramp(t, t2 + 0.9, 1.6) * 86.7 / 107.5
        wall = C.ease((t - t2b - 0.1) / 1.5) * 20.8 / 107.5
        prof.draw(im, flat + wall)
        p = C.ramp(t, ch.at(1, "ロクジュウ") - 0.1, 0.3)
        C.runs(im, (150, 440), [("往路の登りの ", 60, C.INK, "black"), ("69%", 190, C.UP, "black")], "l", p)
        C.text(im, (150, 500), "が、5区だけに集まる", 60, C.INK, "black", "la", p)
        s = C.ramp(t, ch.at(1, "イヘン"), 0.2)
        if s > 0.05:
            q = stamp.resize((int(stamp.width * (1.4 - 0.4 * s)),) * 2, C.Image.BILINEAR)
            C.stamp_picture(im, q, 1300 - q.width / 2, 300 - q.height / 2, s)
        return im
    if t < t4 - 0.1:
        u = C.ease((t - t3 + 0.1) / 1.6)
        C.runs(im, (110, 170), [("6区", 110, C.DOWN, "black"), (" は、同じ山を下る", 64, C.INK, "black")])
        down.draw(im, u)
        q = C.ramp(t, ch.at(2, "ゴ"), 0.35)
        C.text(im, (1790, 330), "なのに、特別にならない", 72, C.INK, "black", "ra", q)
        if u < 1:
            x, y = down.xy(20.8 * (1 - u))
            C.disc(im, x, y, 14, C.DOWN, 1, C.WHITE)
        return im
    C.runs(im, (110, 170), [("217km", 110, C.INK, "black"), (" の地形と、", 60, C.INK, "black"), ("21大会", 110, C.INK, "black"), (" の記録", 60, C.INK, "black")])
    for i in range(10):
        h = 90 + 460 * GAPS[i + 1] / max(GAPS.values())
        g = C.ease((t - t4 + 0.05 - i * 0.07) / 0.5)
        x = 130 + i * 169
        col = C.UP if i == 4 else C.DOWN if i == 5 else C.FLAT
        C.rect(im, (x, 850 - 300 * g, x + 130, 850), C.RULE)
        C.text(im, (x + 65, 700), "？", 90, C.MUTED, "black", "mm", g)
        C.text(im, (x + 65, 880), f"{i + 1}区", 40, col if i in (4, 5) else C.INK, "black", "mm")
    return im


def credit(_):
    return [C.CR_PHOTO, C.CR_TERRAIN, C.CR_ROAD, C.CR_RECORD]


if __name__ == "__main__":
    C.run(HERE, frame, credit, "opening")
