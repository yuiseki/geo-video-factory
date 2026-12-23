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
big = C.Relief(k5, z5, (110, 430, 1810, 880), 960, [(0, 16.2, C.UP), (16.2, 20.8, C.DOWN)])
NOW = C.spread()["now"]
RANK = C.order(NOW)
TITLE = "5区を特別にしたもの"


def frame(im, t, ch):
    L = [ch.at(i) for i in range(10)]
    if t >= L[7] - 0.1:
        C.photo(im, "Lake_Ashi_Hakone_volcano_2010.jpg", (t - L[7]) / (ch.total - L[7]))
        C.text(im, (90, 170), "あなたの街にも、", 130, C.WHITE, "serif", "la", C.win(t, L[7], L[8]), 7, C.DARK)
        C.text(im, (90, 340), "走ると分かる坂は？", 130, C.WHITE, "serif", "la", C.win(t, ch.at(7, "ハシ"), L[8]), 7, C.DARK)
        a = C.ramp(t, L[8])
        C.rect(im, (60, 160, 1240, 800), C.PANEL, 0.94 * a, 14)
        C.text(im, (110, 250), "チャンネル登録と高評価を", 84, C.INK, "black", "lm", a)
        C.text(im, (110, 370), "お願いします", 84, C.INK, "black", "lm", a)
        b = C.ramp(t, L[9])
        C.line(im, [(110, 470), (1190, 470)], C.RULE, 4, a)
        C.text(im, (110, 580), "調べてほしい坂や異変を", 84, C.INK, "black", "lm", b)
        C.text(im, (110, 700), "コメントで教えてください", 84, C.INK, "black", "lm", b)
        C.caption(im, C.W - 60, 40, C.SERIES, 56, 1, "r")
        return im
    C.header(im, TITLE)
    if t < L[2] - 0.1:
        course.draw(im, C.ease(t / 2.6))
        C.runs(im, (110, 420), [("往路の登りの ", 72, C.INK, "black"), ("69%", 200, C.UP, "black")], "l", C.ramp(t, L[1]))
        C.text(im, (110, 520), "が、5区だけに集まる", 80, C.INK, "black", "lm", C.ramp(t, L[1]))
        return im
    if t < L[4] - 0.1:
        C.bars(im, [(RANK[s], s, NOW[s], C.leg_color(s), C.ease((t - L[2] - RANK[s] * 0.05) / 0.7), 0) for s in range(1, 11)], labels=())
        C.text(im, (110, 180), "区間1位と10位のタイムの差 (2017〜2026年の平均)", 56, C.MUTED, "bold", "lm")
        for s, a, lab in ((5, C.win(t, L[2] + 0.6, L[3]), "いちばん大きい"), (6, C.ramp(t, L[3]), "大きく開かない")):
            c = C.leg_color(s)
            C.runs(im, (420, 370), [(f"{s}区 ", 88, c, "black")], "l", a)
            C.num(im, (580, 370), C.mmss(NOW[s]), 160, c, "l", a)
            C.text(im, (1810, 335), lab, 76, C.INK, "black", "rm", a)
        return im
    if t < L[5] - 0.1:
        big.draw(im, 1)
        C.text(im, (110, 230), "箱根の山を、", 110, C.INK, "black", "lm", C.ramp(t, L[4]))
        C.text(im, (110, 410), "登ること", 170, C.UP, "black", "lm", C.ramp(t, ch.at(4, "ノボル")))
        return im
    big.draw(im, 1)
    x, y = big.xy(16.2)
    a = C.ramp(t, ch.at(5, "ジュウ"))
    C.line(im, [(x, y - 12), (x, y - 110)], C.INK, 5, a)
    C.num(im, (x, y - 132), "16.2km", 170, C.INK, "m", a)
    u = C.ease((t - L[6]) / 3.4)
    px, py = big.xy(14.2 + 5.0 * u)
    r = C.picture("runner.png", h=115)
    C.stamp_picture(im, r, px - r.width / 2, py - 113, C.ramp(t, L[6]))
    C.text(im, (110, 260), "登りから、", 100, C.UP, "black", "lm", C.ramp(t, L[6]))
    C.text(im, (110, 390), "下りの走りへ", 100, C.DOWN, "black", "lm", C.ramp(t, ch.at(6, "クダリ")))
    return im


if __name__ == "__main__":
    C.run(HERE, frame, [C.CR_TERRAIN, C.CR_ROAD, C.CR_RECORD, "写真：Batholith / Wikimedia Commons (PD)", C.CR_ILLUST])
