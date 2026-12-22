"""まとめ: 断面、棒、16.2 km 地点を 1 枚ずつ大きく。最後にチャンネル登録とコメントのお願い。"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import common as C  # noqa: E402

km, z, _ = C.profile()
k5, z5 = C.leg5()
course = C.Relief(km, z, (110, 240, 1810, 850), 960, [(86.7, 102.9, C.UP), (102.9, 107.5, C.DOWN)])
big = C.Relief(k5, z5, (110, 260, 1810, 850), 960, [(0, 16.2, C.UP), (16.2, 20.8, C.DOWN)])
NOW = C.spread()["now"]
RANK = C.order(NOW)
TITLE = "5区を特別にしたもの"


def frame(im, t, ch):
    L = [ch.at(i) for i in range(10)]
    if t >= L[7] - 0.1:
        C.photo(im, "Lake_Ashi_Hakone_volcano_2010.jpg", (t - L[7]) / (ch.total - L[7]))
        C.text(im, (90, 130), "あなたの街にも、", 110, C.WHITE, "serif", "la", C.win(t, L[7], L[8]), 7, C.DARK)
        C.text(im, (90, 280), "走ると分かる坂は？", 110, C.WHITE, "serif", "la", C.win(t, ch.at(7, "ハシ"), L[8]), 7, C.DARK)
        a = C.ramp(t, L[8])
        C.rect(im, (60, 150, 1000, 640), C.PANEL, 0.94 * a, 14)
        C.text(im, (110, 210), "チャンネル登録と高評価を", 60, C.INK, "black", "la", a)
        C.text(im, (110, 292), "お願いします", 60, C.INK, "black", "la", a)
        b = C.ramp(t, L[9])
        C.line(im, [(110, 400), (950, 400)], C.RULE, 4, a)
        C.text(im, (110, 440), "調べてほしい坂や異変を", 60, C.INK, "black", "la", b)
        C.text(im, (110, 522), "コメントで教えてください", 60, C.INK, "black", "la", b)
        C.caption(im, C.W - 60, 60, C.SERIES, 40, 1, "r")
        return im
    C.header(im, TITLE)
    if t < L[2] - 0.1:
        course.draw(im, C.ease(t / 2.6))
        C.runs(im, (150, 440), [("往路の登りの ", 60, C.INK, "black"), ("69%", 190, C.UP, "black")], "l", C.ramp(t, L[1]))
        C.text(im, (150, 500), "が、5区だけに集まる", 60, C.INK, "black", "la", C.ramp(t, L[1]))
        return im
    if t < L[4] - 0.1:
        C.bars(im, [(RANK[s], s, NOW[s], C.leg_color(s), C.ease((t - L[2] - RANK[s] * 0.05) / 0.7), C.ramp(t, L[2] + 0.6)) for s in range(1, 11)], height=500)
        C.text(im, (110, 204), "区間1位と10位のタイムの差 (2017〜2026年の平均)", 40, C.MUTED, "bold", "lm")
        C.text(im, (420, 260), "5区の差が、いちばん大きい", 66, C.UP, "black", "la", C.win(t, L[2] + 1, L[3]))
        C.text(im, (420, 260), "下る6区の差は、大きく開かない", 66, C.DOWN, "black", "la", C.ramp(t, L[3]))
        return im
    if t < L[5] - 0.1:
        big.draw(im, 1)
        C.text(im, (110, 230), "箱根の山を、", 100, C.INK, "black", "la", C.ramp(t, L[4]))
        C.text(im, (110, 360), "登ること", 150, C.UP, "black", "la", C.ramp(t, ch.at(4, "ノボル")))
        return im
    big.draw(im, 1)
    x, y = big.xy(16.2)
    a = C.ramp(t, ch.at(5, "ジュウ"))
    C.line(im, [(x, y - 12), (x, y - 76)], C.INK, 5, a)
    C.text(im, (x, y - 120), "16.2km地点", 76, C.INK, "black", "mm", a)
    u = C.ease((t - L[6]) / 3.4)
    px, py = big.xy(14.2 + 5.0 * u)
    r = C.picture("runner.png", h=130)
    C.stamp_picture(im, r, px - r.width / 2, py - 128, C.ramp(t, L[6]))
    C.text(im, (150, 420), "登りから、", 72, C.UP, "black", "la", C.ramp(t, L[6]))
    C.text(im, (150, 520), "下りの走りへ", 72, C.DOWN, "black", "la", C.ramp(t, ch.at(6, "クダリ")))
    return im


if __name__ == "__main__":
    C.run(HERE, frame, [C.CR_TERRAIN, C.CR_ROAD, C.CR_RECORD, "写真：Batholith / Wikimedia Commons (PD)", C.CR_ILLUST])
