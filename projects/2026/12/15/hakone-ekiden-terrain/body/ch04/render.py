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
SUB = "区間1位と10位のタイムの差 (2017〜2026年、10大会の平均)"


def runner(im, x, y, h, label, c, alpha=1.0):
    r = C.picture("runner.png", h=h)
    C.stamp_picture(im, r, x - r.width / 2, y - h, alpha)
    C.text(im, (x, y - h - 34), label, 48, c, "black", "mm", alpha)


def frame(im, t, ch):
    L = [ch.at(i) for i in range(16)]
    C.header(im, TITLE)
    if t < L[2] - 0.1:
        for i in range(10):
            g = C.ease((t - 0.2 - i * 0.07) / 0.5)
            hot = i == 1 and t >= L[1]
            x = 130 + i * 169
            C.rect(im, (x, 850 - 380 * g, x + 122, 850), C.INK if hot else C.RULE)
            C.text(im, (x + 61, 660), "？", 90, C.WHITE if hot else C.MUTED, "black", "mm", g)
            C.text(im, (x + 61, 884), f"{i + 1}区", 40, C.INK, "black", "mm")
        C.line(im, [(100, 850), (1810, 850)], C.INK, 4)
        C.runs(im, (110, 260), [("10区間", 90, C.INK, "black"), (" のうち、どれ？", 60, C.INK, "black")], "l", C.ramp(t, ch.at(0, "ジュウク")))
        C.text(im, (240, 340), "花の2区？", 80, C.INK, "black", "la", C.ramp(t, L[1] + 0.8))
        return im
    if t < L[3] - 0.1:
        C.runs(im, (110, 290), [("公式サイトの記録", 60, C.INK, "black"), ("   第93回から第102回", 42, C.MUTED, "bold")])
        for i in range(10):
            a = C.ramp(t, L[2] + 0.5 + i * 0.22, 0.25)
            x, y = 110 + (i % 5) * 345, 380 + (i // 5) * 210
            C.rect(im, (x, y, x + 315, y + 170), C.PANEL, a, 10, C.RULE, 4)
            C.text(im, (x + 157, y + 85), f"{2017 + i}", 84, C.INK, "black", "mm", a)
        return im
    if t < L[4] - 0.1:
        a = C.ramp(t, L[3] - 0.1)
        C.line(im, [(110, 760), (1810, 760)], C.INK, 6, a)
        runner(im, 1500, 757, 320, "区間1位", C.INK, a)
        u = C.ease((t - L[3] - 0.3) / 2.0)
        runner(im, 1300 - 800 * u, 757, 320, "区間10位", C.INK, a)
        b = C.ramp(t, L[3] + 1.8)
        C.line(im, [(500, 820), (1500, 820)], C.INK, 8, b)
        for x in (500, 1500):
            C.line(im, [(x, 796), (x, 844)], C.INK, 8, b)
        C.text(im, (1000, 866), "この差を、10区間で比べる", 54, C.INK, "black", "mm", b)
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
            items.append((C.lerp(s - 1, RANK[s], m), s, NOW[s], c, g, C.ramp(t, starts[s] + 0.4)))
        C.bars(im, items, height=500)
        C.text(im, (110, 204), SUB, 38, C.MUTED, "bold", "lm")
        if m < 0.02:
            C.progress(im, n, 10)
        else:
            C.text(im, (C.W - 64, 204), "差の大きい順", 40, C.INK, "black", "rm", m)
        C.text(im, (700, 290), "いちばん差がつくのは、5区", 66, C.UP, "black", "la", C.win(t, L[9] + 1.0, L[10]))
        a = C.ramp(t, L[10])
        C.text(im, (820, 290), "花の2区は、10区間で9番目", 66, C.INK, "black", "la", a)
        return im
    if t < L[12] - 0.1:
        a = C.ramp(t, L[11] - 0.1)
        C.runs(im, (110, 300), [("3分05秒", 120, C.UP, "black"), ("  の差は、5区なら", 56, C.INK, "black")], "l", a)
        C.line(im, [(110, 760), (1810, 760)], C.INK, 6, a)
        u = C.ease((t - L[11] - 0.6) / 2.2)
        runner(im, 1660, 757, 240, "1位", C.INK, a)
        runner(im, 1660 - 1400 * u, 757, 240, "10位", C.INK, a * C.ramp(t, L[11] + 0.6))
        C.line(im, [(1660 - 1400 * u, 810), (1660, 810)], C.UP, 8, a)
        C.runs(im, (960, 890), [("およそ ", 44, C.INK, "bold"), (f"{int(870 * u)}m", 90, C.UP, "black")], "m", a)
        return im
    if t < L[13] - 0.1:
        C.runs(im, (110, 260), [("大会ごとに、差がいちばん開いた区間", 58, C.INK, "black")])
        for i, (n, s) in enumerate(TOP.items()):
            a = C.ramp(t, L[12] + 0.2 + i * 0.14, 0.25)
            hot = s == 5 and t >= ch.at(12, "ゴ") - 0.1 and t > L[12] + 3
            x, y = 110 + (i % 5) * 345, 330 + (i // 5) * 240
            C.rect(im, (x, y, x + 315, y + 210), C.UP if hot else C.PANEL, a, 10, C.UP if hot else C.RULE, 4)
            C.text(im, (x + 157, y + 48), f"{n + 1924}年", 36, C.WHITE if hot else C.MUTED, "bold", "mm", a)
            C.text(im, (x + 157, y + 132), f"{s}区", 100, C.WHITE if hot else C.INK, "black", "mm", a)
        C.runs(im, (C.W - 70, 262), [("5区は ", 48, C.INK, "black"), ("10大会のうち4回", 68, C.UP, "black")], "r", C.ramp(t, ch.end(12) - 1.6))
        return im
    if t < L[15] - 0.1:
        C.bars(im, [(RANK[s], s, NOW[s], C.leg_color(s), 1, 1) for s in range(1, 11)], height=500)
        C.text(im, (110, 204), SUB, 38, C.MUTED, "bold", "lm")
        C.text(im, (480, 270), "平均すると、5区だけが飛び抜ける", 60, C.INK, "black", "la", C.win(t, L[13], L[14]))
        a = C.ramp(t, L[14])
        C.text(im, (480, 236), "5区は、順位が動く余地の", 58, C.INK, "black", "la", a)
        C.text(im, (480, 312), "いちばん大きい区間", 84, C.UP, "black", "la", a)
        return im
    for x, s, lab in ((330, 5, "山を登る"), (1090, 6, "同じ山を下る")):
        a = C.ramp(t, L[15] - 0.1 + (0.6 if s == 6 else 0))
        c = C.leg_color(s)
        h = 520 * NOW[s] / 190 * C.ease((t - L[15] - (0.6 if s == 6 else 0)) / 0.8)
        C.rect(im, (x, 850 - h, x + 260, 850), c, a)
        C.text(im, (x + 290, 760), f"{s}区", 110, c, "black", "ls", a)
        C.text(im, (x + 290, 820), lab, 46, C.INK, "bold", "ls", a)
        C.text(im, (x + 130, 850 - h - 46), C.mmss(NOW[s]), 66, c, "black", "mm", a)
    C.line(im, [(200, 850), (1720, 850)], C.INK, 4)
    C.text(im, (1090, 330), "なぜ6区は、差が開かない？", 60, C.INK, "black", "la", C.ramp(t, ch.at(15, "ココニ")))
    return im


if __name__ == "__main__":
    C.run(HERE, frame, [C.CR_RECORD, "参考記録の走者は除く", C.CR_ILLUST])
