"""登り坂が差を広げる理由: 傾けたランニングマシン、25.4 km に伸びる帯、風よけ (仮説)。"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import common as C  # noqa: E402

TITLE = "なぜ登り坂では、差が開くのか"


def cost(i):
    """Minetti 2002: 傾き i の坂を走るときの、平地を 1 とした 1 m あたりのエネルギー。"""
    f = lambda g: 155.4 * g ** 5 - 30.4 * g ** 4 - 43.3 * g ** 3 + 46.3 * g ** 2 + 19.5 * g + 3.6
    return f(i) / f(0)


NOTE = "実験の式による計算です。レースの速さは予測できません。"


def tag(im, s, alpha):
    C.rect(im, (C.W - 330, 150, C.W - 110, 246), C.INK, alpha, 6)
    C.text(im, (C.W - 220, 198), s, 72, C.WHITE, "black", "mm", alpha)


def frame(im, t, ch):
    L = [ch.at(i) for i in range(13)]
    C.header(im, TITLE)
    if t < L[1] - 0.1:
        a = C.ramp(t, 0.1)
        C.poly(im, [(260, 850), (1500, 850), (1500, 500)], C.UP, a)
        r = C.picture("runner.png", h=280)
        for k, (u0, v) in enumerate(((0.25, 0.10), (0.35, 0.22), (0.45, 0.36))):
            u = u0 + v * C.ease(t / 3.6)
            x = 260 + 1240 * u
            C.stamp_picture(im, r, x - r.width / 2, 850 - 350 * u - 272, a)
        C.text(im, (110, 220), "登り坂で、差が開いていく", 88, C.INK, "black", "lm", a)
        return im
    if t < L[4] - 0.1:
        a = C.ramp(t, L[1] - 0.1)
        C.text(im, (110, 200), "手がかり 1", 60, C.MUTED, "bold", "lm", a)
        C.text(im, (110, 290), "体が使うエネルギー", 76, C.INK, "black", "lm", a)
        tilt = 0.10 * C.ease((t - ch.at(3, "ジュ")) / 1.6)
        p = C.picture("treadmill.png", h=370)
        q = p.rotate(np.degrees(np.arctan(tilt)), C.Image.BICUBIC, expand=True)
        C.stamp_picture(im, q, 500 - q.width / 2, 545 - q.height / 2, C.ramp(t, L[1] + 0.4))
        c = C.UP if tilt > 0.001 else C.INK
        C.runs(im, (500, 890), [("傾き ", 64, C.INK, "bold"), (f"{tilt * 100:.0f}", 160, c, "black"), ("%", 88, c, "black")], "m", C.ramp(t, L[2]))
        b = C.ramp(t, L[2] + 0.6)
        base, k = 830, 250
        for x, v, c, lab, g in ((1090, 1.0, C.FLAT, "平地", b), (1480, cost(tilt), C.UP, "登り坂", b * C.ramp(t, L[3]))):
            C.rect(im, (x, base - k * v * g, x + 240, base), c, g)
            C.text(im, (x + 120, base + 42), lab, 60, C.INK, "black", "mm", g)
            C.num(im, (x + 120, base - k * v * g - 24), f"{v:.1f}倍", 160, c if c == C.UP else C.INK, "m", g)
        C.line(im, [(1040, base), (1770, base)], C.INK, 4, b)
        C.text(im, (1810, 200), "同じ距離を走るエネルギー", 56, C.MUTED, "bold", "rm", b)
        return im
    if t < L[6] - 0.1:
        a = C.ramp(t, L[4] - 0.1)
        C.text(im, (110, 200), "5区を、平地の距離に直すと", 76, C.INK, "black", "lm", a)
        k, x0 = 60, 110
        C.rect(im, (x0, 265, x0 + 20.8 * k, 415), C.UP, a, 4)
        C.text(im, (x0 + 24, 340), "実際の5区", 64, C.WHITE, "black", "lm", a)
        C.num(im, (x0 + 20.8 * k - 24, 384), "20.8km", 120, C.WHITE, "r", a)
        u = C.ease((t - ch.at(4, "ヘイ") + 0.2) / 1.6)
        v = 25.4 * u
        C.rect(im, (x0, 445, x0 + v * k, 625), C.FLAT, 1, 4)
        C.text(im, (x0 + 24, 535), "平地なら", 64, C.WHITE, "black", "lm", C.ramp(u, 0.3, 0.2))
        C.num(im, (x0 + v * k - 24, 594), "25.4km", 170, C.WHITE, "r", C.ramp(u, 0.8, 0.2))
        b = C.ramp(t, L[5] + 0.4)
        C.line(im, [(x0 + 20.8 * k, 650), (x0 + 25.4 * k, 650)], C.UP, 10, b)
        C.num(im, (x0 + 25.4 * k, 800), "+4.6km", 160, C.UP, "r", b)
        C.text(im, (110, 865), NOTE, 56, C.INK, "bold", "lm", a)
        return im
    a = C.ramp(t, L[6] - 0.1)
    if t < L[9] - 0.1:
        C.runs(im, (110, 240), [("手がかり 2  ", 60, C.MUTED, "bold"), ("風", 110, C.INK, "black")], "l", a)
        wind(im, t, 760, 470, 900, 1.0, C.ramp(t, L[7]))
        b = C.ramp(t, L[8] + 0.6)
        C.line(im, [(905, 795), (1125, 795)], C.INK, 6, b)
        C.text(im, (1015, 855), "1m", 96, C.INK, "black", "mm", b)
        C.text(im, (110, 420), "体が使う酸素", 72, C.INK, "bold", "lm", C.ramp(t, ch.at(8, "カラダ")))
        C.num(im, (100, 610), "-6.5%", 170, C.INK, "l", C.ramp(t, ch.at(8, "ロ")))
        return im
    if t < L[10] - 0.1:
        C.text(im, (110, 190), "遅くなると、風の抵抗は小さくなる", 76, C.INK, "black", "lm", a)
        # 記録のペース: 平らな 3 区 2:46.6/km と、5 区 3:14.0/km。抵抗は速さの 2 乗
        r = (166.6 / 194.0) ** 2
        for x, v, c, lab, sub in ((420, 1.0, C.FLAT, "3区の記録の速さ", "1km 2分47秒"), (1120, r, C.UP, "5区の記録の速さ", "1km 3分14秒")):
            g = C.ease((t - L[9] - (0 if v == 1 else ch.at(9, "オソ") - L[9])) / 0.9)
            C.rect(im, (x, 760 - 290 * v * g, x + 340, 760), c)
            C.num(im, (x + 170, 760 - 290 * v * g - 20), "100" if v == 1 else f"約{v * 100:.0f}", 160, c if c == C.UP else C.INK, "m", g)
            C.text(im, (x + 170, 800), lab, 60, C.INK, "black", "mm", g)
            C.text(im, (x + 170, 870), sub, 56, C.INK, "bold", "mm", g)
        C.line(im, [(340, 760), (1560, 760)], C.INK, 4)
        C.text(im, (110, 275), "風の抵抗 (3区の速さを100とした計算)", 56, C.MUTED, "bold", "lm", C.ramp(t, L[9]))
        return im
    if t < L[12] - 0.1:
        tag(im, "仮説", C.ramp(t, L[11]))
        for x, c, s0, s1, t0 in ((110, C.FLAT, "平らな道", "誰かについていく力", ch.at(10, "ダ")), (990, C.UP, "登り坂", "体を持ち上げる力", ch.at(10, "ジブン"))):
            b = C.ramp(t, t0 - 0.1)
            C.rect(im, (x, 270, x + 820, 890), C.PANEL, b, 12, c, 8)
            C.text(im, (x + 410, 340), s0, 72, C.INK, "bold", "mm", b)
            C.text(im, (x + 410, 820), s1, 84, C.INK if c == C.FLAT else c, "black", "mm", b)
            r = C.picture("runner.png", h=280)
            if c == C.FLAT:
                C.line(im, [(x + 90, 716), (x + 730, 716)], c, 8, b)
                C.stamp_picture(im, r, x + 230, 432, b)
                C.stamp_picture(im, r, x + 400, 432, b)
            else:
                C.poly(im, [(x + 90, 730), (x + 730, 730), (x + 730, 640)], c, b)
                C.stamp_picture(im, r, x + 330, 408, b)
        return im
    C.text(im, (1790, 220), "同じ坂を、下るなら？", 110, C.INK, "black", "rm", C.ramp(t, L[12] - 0.1))
    down.draw(im, C.ease((t - L[12]) / 1.8))
    return im


def wind(im, t, cx, y0, y1, amount, sheltered):
    """右から左へ流れる風。前の走者の後ろには風が来ない。"""
    r = C.picture("runner.png", h=330)
    front, back = 1130, 900
    for k in range(9):
        y = 440 + k * 34
        for j in range(5):
            x = 1880 - ((t * 420 + j * 260 + k * 97) % 1300)
            if x < front + 60 and sheltered > 0.5:
                continue
            C.line(im, [(x, y), (x + 110, y)], C.MUTED, 5, 0.6)
    C.stamp_picture(im, r, front - r.width / 2, 440, 1)
    C.stamp_picture(im, r, back - r.width / 2, 440, sheltered)
    C.line(im, [(700, 772), (1830, 772)], C.INK, 6)


_k5, _z5 = C.leg5()
down = C.Relief(_k5, _z5, (110, 300, 1810, 850), 960, [(0, 16.2, C.DOWN), (16.2, 20.8, C.UP)], flip=True)

_ch = C.Chapter(HERE)
PACE = (_ch.at(9) - 0.1, _ch.at(10) - 0.1)      # 3 区と 5 区の区間記録の速さを棒で見せる間


def credit(t):
    if PACE[0] <= t < PACE[1]:
        return [C.CR_RECORD]
    return ["エネルギーの式：Minetti et al. 2002, J Appl Physiol 93:1039", "風よけの実験：Pugh 1971, J Physiol 213:255", C.CR_TERRAIN, C.CR_ROAD, C.CR_ILLUST]


if __name__ == "__main__":
    C.run(HERE, frame, credit)
