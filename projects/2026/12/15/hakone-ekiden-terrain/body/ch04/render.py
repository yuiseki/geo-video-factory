"""いちばん差がつく区間: 1 位と 10 位の差を 1 区から順に立て、並べ替える。題の問いの答え。"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import common as C  # noqa: E402

S = C.spread()
NOW = S["now"]
RANK = C.order(NOW)
TOP = {n: max(v, key=v.get) for n, v in S["each"].items()}
TITLE = "走る人の差が、いちばん開く区間は？"
SUB = "区間1位と10位のタイムの差 (2017〜2026年の平均)"


def runner(im, x, y, h, label, c, alpha=1.0):
    r = C.picture("runner.png", h=h)
    C.stamp_picture(im, r, x - r.width / 2, y - h, alpha)
    C.text(im, (x, y - h - 36), label, 60, c, "black", "mm", alpha)


def value(im, sec, alpha):
    """いま読み上げている区間の差を、大きく 1 つだけ出す。"""
    c = C.UP if sec == 5 else C.INK
    C.runs(im, (127, 370), [(f"{sec}区  ", 88, c, "black")], "l", alpha)
    C.num(im, (350, 370), C.mmss(NOW[sec]), 160, c, "l", alpha)


def frame(im, t, ch):
    L = [ch.at(i) for i in range(16)]
    C.header(im, TITLE)
    if t < L[2] - 0.1:
        for i in range(10):
            g = C.ease((t - 0.2 - i * 0.07) / 0.5)
            hot = i == 1 and t >= L[1]
            x = 127 + i * 169
            C.rect(im, (x, 835 - 380 * g, x + 126, 835), C.INK if hot else C.RULE)
            C.text(im, (x + 63, 650), "？", 100, C.WHITE if hot else C.MUTED, "black", "mm", g)
            C.text(im, (x + 63, 873), f"{i + 1}区", 56, C.INK, "black", "mm")
        C.line(im, [(100, 835), (1801, 835)], C.INK, 4)
        C.runs(im, (110, 280), [("10", 160, C.INK, "black"), ("区間", 88, C.INK, "black"), (" のうち、どれ？", 72, C.INK, "black")], "l", C.ramp(t, ch.at(0, "ジュウク")))
        C.text(im, (240, 385), "花の2区？", 88, C.INK, "black", "lm", C.ramp(t, L[1] + 0.8))
        return im
    if t < L[3] - 0.1:
        C.runs(im, (110, 310), [("10", 170, C.INK, "black"), ("大会", 96, C.INK, "black"), (" の公式の記録 (第93〜102回)", 64, C.INK, "black")])
        for i in range(10):
            a = C.ramp(t, L[2] + 0.5 + i * 0.22, 0.25)
            x, y = 110 + (i % 5) * 345, 380 + (i // 5) * 230
            C.rect(im, (x, y, x + 315, y + 200), C.PANEL, a, 10, C.RULE, 4)
            C.text(im, (x + 157, y + 100), f"{2017 + i}", 110, C.INK, "black", "mm", a)
        return im
    if t < L[4] - 0.1:
        a = C.ramp(t, L[3] - 0.1)
        C.line(im, [(110, 700), (1810, 700)], C.INK, 6, a)
        runner(im, 1500, 697, 320, "区間1位", C.INK, a)
        u = C.ease((t - L[3] - 0.3) / 2.0)
        runner(im, 1250 - 750 * u, 697, 320, "区間10位", C.INK, a)
        b = C.ramp(t, L[3] + 1.8)
        C.line(im, [(500, 760), (1500, 760)], C.INK, 8, b)
        for x in (500, 1500):
            C.line(im, [(x, 736), (x, 784)], C.INK, 8, b)
        C.text(im, (1000, 850), "この差を、10区間で比べる", 80, C.INK, "black", "mm", b)
        return im
    if t < L[11] - 0.1:
        starts = {1: L[4], 2: L[5], 3: L[6], 4: ch.at(6, "ヨン"), 5: L[7]}
        starts.update({6 + i: L[8] + i * 0.4 for i in range(5)})
        n = max([s for s, v in starts.items() if t >= v] or [1])
        m = C.ease((t - L[9]) / 1.6)
        items = []
        for s in range(1, 11):
            g = C.ease((t - starts[s]) / 0.7)
            c = C.leg_color(s)
            if s == 2 and t >= L[10]:
                c = C.INK
            items.append((C.lerp(s - 1, RANK[s], m), s, NOW[s], c, g, C.ramp(t, L[8] - 0.2)))
        C.bars(im, items)
        C.text(im, (110, 180), SUB, 56, C.MUTED, "bold", "lm")
        if m < 0.02:
            C.progress(im, n, 10)
        for s in range(1, 6):
            value(im, s, C.win(t, starts[s], starts[s + 1] if s < 5 else L[8], 0.25))
        a = C.win(t, L[8] + 0.2, L[9])
        C.text(im, (700, 300), "6区から10区は、どれも", 64, C.INK, "black", "lm", a)
        C.runs(im, (1500, 325), [("2", 160, C.INK, "black"), ("分前後", 80, C.INK, "black")], "l", a)
        C.runs(im, (560, 360), [("いちばん差がつくのは ", 72, C.INK, "black"), ("5区", 160, C.UP, "black")], "l", C.win(t, L[9] + 1.0, L[10]))
        C.runs(im, (560, 360), [("花の2区は、10区間で ", 72, C.INK, "black"), ("9", 170, C.INK, "black"), ("番目", 88, C.INK, "black")], "l", C.ramp(t, L[10]))
        return im
    if t < L[12] - 0.1:
        a = C.ramp(t, L[11] - 0.1)
        C.num(im, (110, 300), "3分5秒", 170, C.UP, "l", a)
        C.text(im, (610, 262), "の差は、5区を走る速さなら", 72, C.INK, "black", "lm", a)
        C.line(im, [(110, 680), (1810, 680)], C.INK, 6, a)
        u = C.ease((t - L[11] - 0.6) / 2.2)
        runner(im, 1660, 677, 240, "1位", C.INK, a)
        runner(im, 1660 - 1400 * u, 677, 240, "10位", C.INK, C.ramp(t, L[11] + 1.0))
        C.line(im, [(1660 - 1400 * u, 722), (1660, 722)], C.UP, 8, a)
        C.runs(im, (960, 890), [("およそ ", 72, C.INK, "bold"), (f"{int(round(870 * u))}", 170, C.UP, "black"), ("m", 96, C.UP, "black")], "m", a)
        return im
    if t < L[13] - 0.1:
        C.text(im, (110, 235), "大会ごとに、差がいちばん開いた区間", 64, C.INK, "black", "lm")
        for i, (n, s) in enumerate(TOP.items()):
            a = C.ramp(t, L[12] + 0.2 + i * 0.14, 0.25)
            hot = s == 5 and t >= ch.at(12, "ゴ") - 0.1 and t > L[12] + 3
            x, y = 110 + (i % 5) * 345, 340 + (i // 5) * 285
            C.rect(im, (x, y, x + 315, y + 260), C.UP if hot else C.PANEL, a, 10, C.UP if hot else C.RULE, 4)
            C.text(im, (x + 157, y + 52), f"{n + 1924}年", 60, C.WHITE if hot else C.MUTED, "bold", "mm", a)
            C.text(im, (x + 157, y + 165), f"{s}区", 130, C.WHITE if hot else C.INK, "black", "mm", a)
        C.runs(im, (1810, 290), [("5区は ", 72, C.UP, "black"), ("4", 170, C.UP, "black"), ("回", 96, C.UP, "black")], "r", C.ramp(t, ch.end(12) - 1.6))
        return im
    if t < L[15] - 0.1:
        C.bars(im, [(RANK[s], s, NOW[s], C.leg_color(s), 1, 1) for s in range(1, 11)])
        C.text(im, (110, 180), SUB, 56, C.MUTED, "bold", "lm")
        C.text(im, (480, 320), "平均すると、5区だけが飛び抜ける", 80, C.INK, "black", "lm", C.win(t, L[13], L[14]))
        a = C.ramp(t, L[14])
        C.text(im, (480, 280), "5区は、順位が動く余地の", 80, C.INK, "black", "lm", a)
        C.text(im, (480, 400), "いちばん大きい区間", 110, C.UP, "black", "lm", a)
        return im
    for x, s, lab in ((330, 5, "山を登る"), (1090, 6, "同じ山を下る")):
        a = C.ramp(t, L[15] - 0.1 + (0.6 if s == 6 else 0))
        c = C.leg_color(s)
        h = 480 * NOW[s] / 190 * C.ease((t - L[15] - (0.6 if s == 6 else 0)) / 0.8)
        C.rect(im, (x, 880 - h, x + 260, 880), c, a)
        C.text(im, (x + 290, 770), f"{s}区", 120, c, "black", "ls", a)
        C.text(im, (x + 290, 850), lab, 60, C.INK, "bold", "ls", a)
        C.num(im, (x + 130, 880 - h - 26), C.mmss(NOW[s]), 160, c, "m", C.ramp(t, L[15] + 0.6 + (0.6 if s == 6 else 0)))
    C.line(im, [(200, 880), (1720, 880)], C.INK, 4)
    C.text(im, (1810, 210), "なぜ6区は、差が開かない？", 76, C.INK, "black", "rm", C.ramp(t, ch.at(15, "ココニ")))
    return im


if __name__ == "__main__":
    C.run(HERE, frame, [C.CR_RECORD, "参考記録の走者は除く", C.CR_ILLUST])
