"""長かった 5 区: 帯と棒が伸び、温度計が峠の寒さを示し、2017 年に縮む。"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import common as C  # noqa: E402

S = C.spread()
TITLE = "5区は、いまより長かった"


def bands(im, u, alpha=1.0, y=270):
    """年ごとの 5 区の距離。測り直しで第 91 回 (2015 年) から 23.2 km。u は昔の帯の伸び。"""
    k = 56
    for yy, lab, v, c in ((y, "2006〜2014年", 23.4, C.INK), (y + 130, "2015〜2016年", 23.2, C.INK), (y + 260, "いま", 20.8, C.UP)):
        w = v * k * (u if v > 21 else 1)
        C.rect(im, (380, yy, 380 + w, yy + 100), c, alpha, 4)
        C.text(im, (350, yy + 50), lab, 42, C.INK, "black", "rm", alpha)
        if w > 300:
            C.text(im, (380 + w - 24, yy + 50), f"{v}km", 66, C.WHITE, "black", "rm", alpha)


def thermometer(im, cx, value, label, sub, c, u):
    y0, y1 = 300, 760
    C.rect(im, (cx - 38, y0, cx + 38, y1 + 20), C.PANEL, 1, 38, C.INK, 6)
    top = y1 - (y1 - y0 - 40) * value / 15 * u
    C.rect(im, (cx - 20, top, cx + 20, y1 + 10), c, 1, 6)
    C.disc(im, cx, y1 + 30, 56, c, 1, C.INK)
    for d in (0, 5, 10, 15):
        y = y1 - (y1 - y0 - 40) * d / 15
        C.line(im, [(cx - 66, y), (cx - 42, y)], C.INK, 4)
        C.text(im, (cx - 78, y), f"{d}", 30, C.MUTED, "bold", "rm")
    C.runs(im, (cx + 90, 480), [(f"{value:.0f}" if value > 9 else "5度未満", 120 if value > 9 else 100, c, "black"), ("度ほど" if value > 9 else "", 56, c, "black")], "l", C.ramp(u, 0.5, 0.3))
    C.text(im, (cx + 90, 560), label, 48, C.INK, "black", "la", u)
    C.text(im, (cx + 90, 632), sub, 34, C.MUTED, "bold", "la", u)


def gaps(im, t, t0):
    for i, (lab, v, c) in enumerate((("2006〜2016年", S["long"][5], C.INK), ("2017〜2026年", S["now"][5], C.UP))):
        g = C.ease((t - t0 - i * 0.5) / 0.9)
        x = 420 + i * 640
        h = 460 * v / 300 * g
        C.rect(im, (x, 830 - h, x + 280, 830), c)
        C.text(im, (x + 140, 830 - h - 46), C.mmss(v), 76, c, "black", "mm", g)
        C.text(im, (x + 140, 868), lab, 44, C.INK, "black", "mm", g)
    C.line(im, [(320, 830), (1440, 830)], C.INK, 4)
    C.text(im, (110, 204), "5区の、1位と10位のタイムの差 (平均)", 40, C.MUTED, "bold", "lm")


def frame(im, t, ch):
    L = [ch.at(i) for i in range(13)]
    if L[8] - 0.1 <= t < L[9] - 0.1:
        C.photo(im, "Hakone_Volcano_2012.jpg", (t - L[8]) / (L[9] - L[8]))
        p = C.picture("cold.png", h=560)
        a = C.ramp(t, ch.at(8, "サ"))
        C.rect(im, (1180, 190, 1800, 880), C.PANEL, 0.95 * a, 12)
        C.stamp_picture(im, p, 1490 - p.width / 2, 220, a)
        C.text(im, (1490, 830), "汗をかいた体で、下る", 52, C.INK, "black", "mm", a)
        C.caption(im, 60, 60, "箱根の山と芦ノ湖", 34)
        return im
    C.header(im, TITLE)
    if t < L[2] - 0.1:
        bands(im, C.ease((t - L[1] - 0.2) / 1.8))
        C.text(im, (380, 690), "10区間で、いちばん長い区間だった", 64, C.INK, "black", "la", C.ramp(t, ch.at(1, "ジュウク")))
        return im
    if t < L[4] - 0.1:
        if t < L[3] - 0.1:
            C.runs(im, (110, 290), [("第82回から第92回まで", 66, C.INK, "black"), ("   11大会", 66, C.INK, "black")])
            for i in range(11):
                a = C.ramp(t, L[2] + 0.2 + i * 0.14, 0.25)
                x, y = 110 + (i % 6) * 287, 380 + (i // 6) * 210
                C.rect(im, (x, y, x + 262, y + 170), C.PANEL, a, 10, C.RULE, 4)
                C.text(im, (x + 131, y + 85), f"{2006 + i}", 74, C.INK, "black", "mm", a)
        else:
            gaps(im, t, L[3])
            C.runs(im, (1480, 500), [("1分43秒", 84, C.INK, "black")], "l", C.ramp(t, L[3] + 6.0))
            C.text(im, (1480, 540), "大きい差", 54, C.INK, "black", "la", C.ramp(t, L[3] + 6.0))
        return im
    if t < L[5] - 0.1:
        C.text(im, (110, 220), "「山の神」と呼ばれた選手のうち、3人", 72, C.INK, "black", "la", C.ramp(t, L[4]))
        for i, (n, k) in enumerate((("今井 正人", "イマイ"), ("柏原 竜二", "カシワ"), ("神野 大地", "カミ"))):
            a = C.ramp(t, ch.at(4, k) - 0.05)
            x = 110 + i * 580
            C.rect(im, (x, 400, x + 540, 660), C.PANEL, a, 12, C.INK, 6)
            C.text(im, (x + 270, 530), n + " さん", 74, C.INK, "black", "mm", a)
        C.text(im, (110, 760), "3人が走ったのは、23km台の5区", 60, C.INK, "black", "la", C.ramp(t, ch.at(4, "コノ")))
        return im
    if t < L[6] - 0.1:
        bands(im, 1)
        C.text(im, (380, 690), "長い5区が、体を追いつめた", 72, C.INK, "black", "la", C.ramp(t, L[5]))
        return im
    if t < L[8] - 0.1:
        C.text(im, (110, 204), "1月2日の正午の気温", 48, C.INK, "black", "lm")
        thermometer(im, 330, 10.2, "小田原", "16年間の平均 (実測)", C.INK, C.ease((t - L[6]) / 1.2))
        if t > L[7]:
            thermometer(im, 1130, 4.6, "5区のいちばん高い所", "標高差から計算した推定", C.MUTED, C.ease((t - L[7] - 0.8) / 1.2))
        return im
    if t < L[11] - 0.1:
        C.text(im, (110, 230), "5区を短くした理由 (関東学生陸上競技連盟の発表)", 66, C.INK, "black", "la", C.ramp(t, L[9] - 0.1))
        for i, (s, sub, t0) in enumerate((("低体温症や低血糖症", "5区で起きる例が多い", ch.at(9, "テエタイ")), ("総合成績への影響", "5区だけで左右されすぎる", L[10]))):
            a = C.ramp(t, t0 - 0.1)
            y = 370 + i * 250
            C.rect(im, (110, y, 1810, y + 210), C.PANEL, a, 12, C.RULE, 4)
            C.text(im, (170, y + 105), s, 78, C.INK, "black", "lm", a)
            C.text(im, (1750, y + 105), sub, 48, C.INK, "bold", "rm", a)
        return im
    if t < L[12] - 0.1:
        u = C.ease((t - L[11] - 1.2) / 1.6)
        v = C.lerp(23.2, 20.8, u)
        C.runs(im, (110, 330), [("2017年", 120, C.INK, "black"), ("  5区が短くなる", 66, C.INK, "black")])
        C.rect(im, (110, 480, 110 + 23.2 * 72, 640), C.RULE, 1, 4)
        C.rect(im, (110, 480, 110 + v * 72, 640), C.UP, 1, 4)
        C.text(im, (110 + v * 72 - 30, 560), f"{v:.1f}km", 96, C.WHITE, "black", "rm")
        return im
    gaps(im, t, L[12] - 1.5)
    C.text(im, (1480, 400), "距離は", 48, C.INK, "bold", "la", C.ramp(t, L[12]))
    C.text(im, (1480, 456), "約1割減", 76, C.INK, "black", "la", C.ramp(t, L[12]))
    a = C.ramp(t, ch.at(12, "サン"))
    C.text(im, (1480, 610), "差は", 48, C.INK, "bold", "la", a)
    C.text(im, (1480, 666), "約3分の1減", 68, C.UP, "black", "la", a)
    return im


if __name__ == "__main__":
    C.run(HERE, frame, [C.CR_RECORD, "距離と変更の理由：関東学生陸上競技連盟の発表 (2014年、2016年)", "気温：気象庁の観測値 (小田原、2011〜2026年) を加工", "写真：Batholith (PD)", C.CR_ILLUST])
