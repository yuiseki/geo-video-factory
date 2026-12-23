"""長かった 5 区: 帯と棒が伸び、温度計が峠の寒さを示し、2017 年に縮む。"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import common as C  # noqa: E402

S = C.spread()
TITLE = "5区は、いまより長かった"


def bands(im, u, alpha=1.0, y=160):
    """年ごとの 5 区の距離。測り直しで第 91 回 (2015 年) から 23.2 km。u は昔の帯の伸び。"""
    k = 54
    for yy, lab, v, c in ((y, "2006〜2014年", 23.4, C.INK), (y + 172, "2015〜2016年", 23.2, C.INK), (y + 344, "2017年から", 20.8, C.UP)):
        w = v * k * (u if v > 21 else 1)
        C.rect(im, (530, yy, 530 + w, yy + 156), c, alpha, 4)
        C.text(im, (500, yy + 78), lab, 58, C.INK, "black", "rm", alpha)
        if w > 640:
            C.num(im, (530 + w - 24, yy + 134), f"{v}km", 160, C.WHITE, "r", alpha)


def thermometer(im, cx, value, label, sub, c, u):
    y0, y1 = 270, 760
    C.rect(im, (cx - 38, y0, cx + 38, y1 + 20), C.PANEL, 1, 38, C.INK, 6)
    top = y1 - (y1 - y0 - 40) * value / 15 * u
    C.rect(im, (cx - 20, top, cx + 20, y1 + 10), c, 1, 6)
    C.disc(im, cx, y1 + 30, 56, c, 1, C.INK)
    for d in (0, 5, 10, 15):
        y = y1 - (y1 - y0 - 40) * d / 15
        C.line(im, [(cx - 66, y), (cx - 42, y)], C.INK, 4)
        C.text(im, (cx - 78, y), f"{d}", 56, C.MUTED, "bold", "rm")
    C.num(im, (cx + 80, 500), "10度ほど" if value > 9 else "5度未満", 180, c, "l", C.ramp(u, 0.5, 0.3))
    C.text(im, (cx + 80, 590), label, 60, C.INK, "black", "lm", u)
    C.text(im, (cx + 80, 675), sub, 56, C.INK, "bold", "lm", u)


def gaps(im, t, t0):
    for i, (lab, v, c) in enumerate((("2006〜2016年", S["long"][5], C.INK), ("2017〜2026年", S["now"][5], C.UP))):
        g = C.ease((t - t0 - i * 0.5) / 0.9)
        x = 230 + i * 530
        h = 420 * v / 300 * g
        C.rect(im, (x, 810 - h, x + 260, 810), c)
        C.num(im, (x + 130, 810 - h - 24), C.mmss(v), 160, c, "m", g)
        C.text(im, (x + 130, 858), lab, 60, C.INK, "black", "mm", g)
    C.line(im, [(140, 810), (1130, 810)], C.INK, 4)
    C.text(im, (110, 180), "5区の、1位と10位のタイムの差 (平均)", 56, C.MUTED, "bold", "lm")


def frame(im, t, ch):
    L = [ch.at(i) for i in range(13)]
    if L[8] - 0.1 <= t < L[9] - 0.1:
        C.photo(im, "Hakone_Volcano_2012.jpg", (t - L[8]) / (L[9] - L[8]))
        p = C.picture("cold.png", h=560)
        a = C.ramp(t, ch.at(8, "サ"))
        C.rect(im, (1090, 170, 1850, 890), C.PANEL, 0.95 * a, 12)
        C.stamp_picture(im, p, 1470 - p.width / 2, 195, a)
        C.text(im, (1470, 825), "汗をかいた体で、下る", 70, C.INK, "black", "mm", a)
        C.caption(im, 60, 40, "箱根の山と芦ノ湖", 56)
        return im
    C.header(im, TITLE)
    if t < L[2] - 0.1:
        bands(im, C.ease((t - L[1] - 0.2) / 1.8))
        C.text(im, (110, 790), "10区間で、いちばん長い区間だった", 84, C.INK, "black", "lm", C.ramp(t, ch.at(1, "ジュウク")))
        return im
    if t < L[4] - 0.1:
        if t < L[3] - 0.1:
            C.runs(im, (110, 310), [("11", 170, C.INK, "black"), ("大会", 96, C.INK, "black"), (" の公式の記録 (第82〜92回)", 64, C.INK, "black")])
            for i in range(11):
                a = C.ramp(t, L[2] + 0.2 + i * 0.14, 0.25)
                x, y = 110 + (i % 6) * 287, 380 + (i // 6) * 230
                C.rect(im, (x, y, x + 262, y + 200), C.PANEL, a, 10, C.RULE, 4)
                C.text(im, (x + 131, y + 100), f"{2006 + i}", 96, C.INK, "black", "mm", a)
        else:
            gaps(im, t, L[3])
            C.num(im, (1210, 520), "1分43秒", 160, C.INK, "l", C.ramp(t, L[3] + 6.0))
            C.text(im, (1210, 600), "大きい差", 84, C.INK, "black", "lm", C.ramp(t, L[3] + 6.0))
        return im
    if t < L[5] - 0.1:
        C.text(im, (110, 240), "「山の神」と呼ばれた選手のうち、3人", 84, C.INK, "black", "lm", C.ramp(t, L[4]))
        for i, (n, k) in enumerate((("今井 正人", "イマイ"), ("柏原 竜二", "カシワ"), ("神野 大地", "カミ"))):
            a = C.ramp(t, ch.at(4, k) - 0.05)
            x = 110 + i * 580
            C.rect(im, (x, 370, x + 540, 640), C.PANEL, a, 12, C.INK, 6)
            C.text(im, (x + 270, 505), n + " さん", 76, C.INK, "black", "mm", a)
        C.text(im, (110, 770), "3人が走ったのは、23km台の5区", 84, C.INK, "black", "lm", C.ramp(t, ch.at(4, "コノ")))
        return im
    if t < L[6] - 0.1:
        bands(im, 1)
        C.text(im, (110, 790), "長い5区が、体を追いつめた", 96, C.INK, "black", "lm", C.ramp(t, L[5]))
        return im
    if t < L[8] - 0.1:
        C.text(im, (110, 195), "1月2日の正午の気温", 68, C.INK, "black", "lm")
        thermometer(im, 240, 10.2, "小田原", "16年間の平均 (実測)", C.INK, C.ease((t - L[6]) / 1.2))
        if t > L[7]:
            thermometer(im, 1090, 4.6, "5区のいちばん高い所", "標高差からの推定", C.MUTED, C.ease((t - L[7] - 0.8) / 1.2))
        return im
    if t < L[11] - 0.1:
        a = C.ramp(t, L[9] - 0.1)
        C.text(im, (110, 200), "5区を短くした理由", 80, C.INK, "black", "lm", a)
        C.text(im, (110, 295), "関東学生陸上競技連盟の発表", 60, C.MUTED, "bold", "lm", a)
        for i, (s, sub, t0) in enumerate((("低体温症や低血糖症", "5区で起きる例が多い", ch.at(9, "テエタイ")), ("総合成績への影響", "5区だけで左右されすぎる", L[10]))):
            a = C.ramp(t, t0 - 0.1)
            y = 360 + i * 270
            C.rect(im, (110, y, 1810, y + 245), C.PANEL, a, 12, C.RULE, 4)
            C.text(im, (170, y + 82), s, 96, C.INK, "black", "lm", a)
            C.text(im, (170, y + 182), sub, 68, C.INK, "bold", "lm", a)
        return im
    if t < L[12] - 0.1:
        u = C.ease((t - L[11] - 1.2) / 1.6)
        v = C.lerp(23.2, 20.8, u)
        C.runs(im, (110, 370), [("2017", 170, C.INK, "black"), ("年", 96, C.INK, "black"), ("  5区が短くなる", 84, C.INK, "black")])
        C.rect(im, (110, 480, 110 + 23.2 * 72, 700), C.RULE, 1, 4)
        C.rect(im, (110, 480, 110 + v * 72, 700), C.UP, 1, 4)
        C.num(im, (110 + v * 72 - 40, 656), f"{v:.1f}km", 190, C.WHITE, "r")
        return im
    gaps(im, t, L[12] - 1.5)
    C.text(im, (1210, 300), "5区の距離は", 64, C.INK, "bold", "lm", C.ramp(t, L[12]))
    C.runs(im, (1210, 470), [("約", 72, C.INK, "black"), ("1", 160, C.INK, "black"), ("割 短い", 88, C.INK, "black")], "l", C.ramp(t, L[12]))
    a = C.ramp(t, ch.at(12, "サン"))
    C.text(im, (1210, 570), "5区の差は", 64, C.INK, "bold", "lm", a)
    C.runs(im, (1210, 740), [("約", 72, C.UP, "black"), ("3", 160, C.UP, "black"), ("分の", 72, C.UP, "black"), ("1", 160, C.UP, "black"), (" 減", 88, C.UP, "black")], "l", a)
    return im


if __name__ == "__main__":
    C.run(HERE, frame, [C.CR_RECORD, "距離と変更の理由：関東学生陸上競技連盟の発表 (2014年、2016年)", "気温：気象庁の観測値 (小田原、2011〜2026年) を加工", "写真：Batholith (PD)", C.CR_ILLUST])
