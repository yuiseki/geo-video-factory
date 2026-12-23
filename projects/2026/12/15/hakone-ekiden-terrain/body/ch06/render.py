"""下りの 6 区: 生のペースの順と、平地に換算したペースの順を並べ替えて見せる。"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import common as C  # noqa: E402

k5, z5 = C.leg5()
SEG = [(0, 16.2, C.DOWN), (16.2, 20.8, C.UP)]
mini = C.Relief(k5, z5, (70, 185, 880, 365), 960, SEG, flip=True)
big = C.Relief(k5, z5, (110, 260, 1810, 850), 960, SEG, flip=True)
low = C.Relief(k5, z5, (110, 440, 1810, 880), 960, SEG, flip=True)      # 上に引用を置く場面
plate = C.Plate("down", 20)
TITLE = "下りの6区は、楽なのか"
RECORD = {1: 3628, 2: 3909, 3: 3565, 4: 3600, 5: 4036, 6: 3407, 7: 3643, 8: 3825, 9: 4035, 10: 4051}
EQUIV = {1: 170.4, 2: 167.0, 3: 168.0, 4: 170.5, 5: 159.2, 6: 190.5, 7: 172.1, 8: 176.3, 9: 176.3, 10: 176.2}   # trial/analyze.py
RAW = {n: RECORD[n] / C.OFFICIAL_KM[n] for n in RECORD}


def rank(v):
    return {s: i for i, s in enumerate(sorted(v, key=v.get))}


def pace(s):
    s = int(s + 0.49)
    return f"{s // 60}分{s % 60:02d}秒"


def table(im, u, alpha=1.0, hot=(5, 6)):
    """10 区間を速い順に縦に並べる。u = 0 が生の記録、1 が平地に換算。"""
    a, b = rank(RAW), rank(EQUIV)
    for s in sorted(RAW, key=lambda s: s in hot):
        y = 226 + 67 * C.lerp(a[s], b[s], u)
        v = C.lerp(RAW[s], EQUIV[s], u)
        c = C.leg_color(s)
        w = (v - 140) / 55 * 760
        C.rect(im, (260, y, 260 + w, y + 58), c, alpha if s in hot else 0.55 * alpha, 4)
        C.text(im, (236, y + 28), f"{s}区", 56, c if s in hot else C.INK, "black", "rm", alpha)
        C.text(im, (260 + w + 20, y + 28), pace(v), 56, c if s in hot else C.INK, "black", "lm", alpha)


def frame(im, t, ch):
    L = [ch.at(i) for i in range(14)]
    t3 = ch.at(3, "イチキロ") - 0.1
    if t < L[2] - 0.1:
        C.header(im, TITLE)
        k = 20.8 * C.ease((t - 0.3) / 2.2) if t < L[1] - 0.1 else 4.6 * C.ease((t - L[1]) / 4.2)
        big.draw(im, 1 if t >= L[1] - 0.1 else k / 20.8)
        x, y = big.xy(20.8 - k)
        r = C.picture("runner.png", h=130)
        C.stamp_picture(im, r, x - r.width / 2, y - 128)
        C.text(im, (1810, 210), "6区は、5区の逆の道", 84, C.DOWN, "black", "rm", C.win(t, 0.3, L[1]))
        C.text(im, (1810, 210), "はじめの4kmあまりは、登り", 84, C.UP, "black", "rm", C.ramp(t, ch.at(1, "ハジ")))
        for q, n in ((0.0, "芦ノ湖"), (20.8, "小田原")):
            C.text(im, (110 + 1700 * q / 20.8, 880), n, 56, C.INK, "black", "lm" if q == 0 else "rm")
        return im
    if t < t3:
        k = C.lerp(4.8, 16.8, (t - L[2] + 0.1) / (t3 - L[2] + 0.1))      # down.mp4 が映している範囲
        im = plate.frame((k - 4.8) / 12.0)
        C.rect(im, (40, 40, 910, 390), C.PANEL, 0.93, 10)
        C.num(im, (70, 150), f"{k:.1f}km", 110, C.INK)
        C.runs(im, (880, 150), [("標高 ", 56, C.INK, "bold"), (f"{np.interp(20.8 - k, k5, z5):.0f}", 88, C.INK, "black"), ("m", 56, C.INK, "black")], "r")
        mini.draw(im, 1, 0.22)
        mini.draw(im, k / 20.8)
        x, y = mini.xy(20.8 - k)
        C.disc(im, x, y, 11, C.INK, 1, C.WHITE)
        C.caption(im, C.W - 60, 40, "高さは1.6倍に強調", 56, 1, "r")
        C.card(im, "小田原まで下る高さ", "800m以上", C.win(t, L[2] + 0.2, L[3]), C.DOWN)
        C.card(im, "6区の区間記録", "56分47秒", C.ramp(t, L[3]), C.DOWN)
        return im
    C.header(im, TITLE)
    if t < L[4] - 0.1:
        C.text(im, (110, 180), "区間記録の、1kmあたりの時間 (速い順)", 56, C.MUTED, "bold", "lm")
        table(im, 0, C.ramp(t, t3))
        a = C.ramp(t, t3 + 0.2)
        C.text(im, (1810, 330), "6区がいちばん速い", 76, C.DOWN, "black", "rm", C.ramp(t, ch.at(3, "ハヤ")))
        C.num(im, (1810, 530), "2分44秒", 170, C.DOWN, "r", a)
        return im
    if t < L[6] - 0.1:
        big.draw(im, 1)
        C.text(im, (1810, 240), "下りだから、楽？", 120, C.INK, "black", "rm", C.win(t, L[4], L[5]))
        C.text(im, (1810, 240), "そうとは限らない", 120, C.INK, "black", "rm", C.ramp(t, L[5]))
        return im
    if t < L[7] - 0.1:
        C.text(im, (110, 200), "6区を、平地の距離に直すと", 76, C.INK, "black", "lm")
        k, x0 = 60, 110
        C.rect(im, (x0, 280, x0 + 20.8 * k, 430), C.DOWN, 1, 4)
        C.text(im, (x0 + 24, 355), "実際の6区", 64, C.WHITE, "black", "lm")
        C.num(im, (x0 + 20.8 * k - 24, 399), "20.8km", 120, C.WHITE, "r")
        u = C.ease((t - L[6] - 1.0) / 1.2)
        C.rect(im, (x0, 480, x0 + 17.9 * k * u, 680), C.FLAT, 1, 4)
        C.text(im, (x0 + 24, 580), "平地なら", 64, C.WHITE, "black", "lm", C.ramp(u, 0.3, 0.2))
        C.num(im, (x0 + 17.9 * k * u - 24, 644), "17.9km", 180, C.WHITE, "r", C.ramp(u, 0.7, 0.2))
        C.text(im, (110, 840), "実験の式による計算です。レースの速さは予測できません。", 56, C.INK, "bold", "lm")
        return im
    if t < L[10] - 0.1:
        u = C.ease((t - L[7] - 0.8) / 2.2)
        C.text(im, (110, 180), "区間記録の、1kmあたりの時間 (速い順)", 56, C.MUTED, "bold", "lm", 1 - u)
        C.text(im, (110, 180), "平地の距離に直した、1kmあたりの時間 (速い順)", 56, C.INK, "black", "lm", u)
        table(im, u)
        a = C.win(t, ch.at(7, "サンプン"), L[8])
        C.text(im, (1810, 330), "6区は、10番目へ", 76, C.DOWN, "black", "rm", a)
        C.num(im, (1810, 530), "3分10秒", 170, C.DOWN, "r", a)
        a = C.win(t, L[8], L[9])
        C.text(im, (1810, 330), "5区は、1番へ", 76, C.UP, "black", "rm", a)
        C.num(im, (1810, 530), "2分39秒", 170, C.UP, "r", a)
        a = C.ramp(t, L[9])
        C.text(im, (1810, 370), "レースの速さの", 76, C.INK, "black", "rm", a)
        C.text(im, (1810, 480), "予測ではない", 76, C.INK, "black", "rm", a)
        return im
    if t < L[11] - 0.1:
        C.text(im, (110, 200), "同じ山を登って、下ると", 76, C.INK, "black", "lm")
        base, k = 530, 50
        C.line(im, [(180, base), (1740, base)], C.INK, 4)
        a, b = C.ease((t - L[10] - 0.1) / 0.8), C.ease((t - ch.at(10, "クダリ")) / 0.8)
        C.rect(im, (260, base - 4.6 * k * a, 520, base), C.UP)
        C.text(im, (570, base - 90), "登りで余分に", 72, C.UP, "black", "lm", a)
        C.num(im, (1040, base - 36), "+4.6km分", 160, C.UP, "l", a)
        C.rect(im, (260, base, 520, base + 2.9 * k * b), C.DOWN)
        C.text(im, (570, base + 100), "下りで戻る", 72, C.DOWN, "black", "lm", b)
        C.num(im, (1040, base + 155), "-2.9km分", 160, C.DOWN, "l", b)
        C.text(im, (960, 820), "取り返しきれない", 110, C.INK, "black", "mm", C.ramp(t, ch.at(10, "トリ")))
        return im
    if t < L[12] - 0.1:
        a = C.ramp(t, L[11] - 0.1)
        C.poly(im, [(110, 420), (110, 880), (1500, 880)], C.DOWN, a)
        n = C.clamp((t - L[11]) / (L[12] - L[11]))
        x = 330 + 700 * n
        y = 420 + (x - 110) * 460 / 1390
        r = C.picture("runner.png", h=320)
        hop = abs(np.sin(t * 5.2)) * 24
        C.stamp_picture(im, r, x - r.width / 2, y - 312 - hop, a)
        b = C.ramp(t, ch.at(11, "ブレ"))
        C.text(im, (1810, 210), "着地のたびに、", 76, C.INK, "black", "rm", a)
        C.text(im, (1810, 310), "筋肉が伸ばされながら", 76, C.INK, "black", "rm", C.ramp(t, ch.at(11, "アシ")))
        C.text(im, (1810, 450), "ブレーキ", 140, C.DOWN, "black", "rm", b)
        return im
    if t < L[13] - 0.1:
        low.draw(im, 1)
        a = C.ramp(t, L[12] + 0.3)
        x0 = 110 + 1700 * (17.8 / 20.8)
        C.rect(im, (x0, 660, 1810, 880), None, a, 6, C.INK, 7)
        C.text(im, (1810, 595), "残り3km", 96, C.INK, "black", "rm", a)
        C.text(im, (1810, 178), "公式のコース紹介", 60, C.MUTED, "bold", "rm", a)
        C.text(im, (1810, 262), "「足への負担も大きく、下りで飛ばしすぎると", 72, C.INK, "black", "rm", a)
        C.text(im, (1810, 352), "残り3kmが苦しく、ペース配分がカギとなる」", 72, C.DOWN, "black", "rm", C.ramp(t, ch.at(12, "ノコリ")))
        return im
    now = C.spread()["now"]
    C.rect(im, (C.W - 330, 146, C.W - 110, 242), C.INK, 1, 6)
    C.text(im, (C.W - 220, 194), "仮説", 72, C.WHITE, "black", "mm")
    for x, s, lab in ((130, 5, "登り：体を持ち上げる力"), (1010, 6, "下り：脚が耐える速さ")):
        c, h = C.leg_color(s), 400 * now[s] / 190
        g = C.ease((t - L[13]) / 0.8)
        C.rect(im, (x + 60, 790 - h * g, x + 320, 790), c)
        C.num(im, (x + 190 if s == 6 else x + 232, 790 - h * g - 24), C.mmss(now[s]), 160, c, "m", C.ramp(t, L[13] + 0.7))
        C.text(im, (x + 350, 770), f"{s}区", 120, c, "black", "ls")
        C.text(im, (x, 850), lab, 70, C.INK, "black", "lm")
    C.line(im, [(130, 790), (1790, 790)], C.INK, 4)
    C.text(im, (110, 180), "区間1位と10位のタイムの差", 56, C.MUTED, "bold", "lm")
    return im


_ch = C.Chapter(HERE)
PLATE = (_ch.at(2) - 0.1, _ch.at(3, "イチキロ") - 0.1)      # 3D の画の間
QUOTE = (_ch.at(12) - 0.1, _ch.at(13) - 0.1)      # 公式のコース紹介を引用する間


def credit(t):
    if PLATE[0] <= t < PLATE[1]:
        return [C.CR_PHOTO, C.CR_LANDSAT, C.CR_ROAD, C.CR_RECORD]
    if QUOTE[0] <= t < QUOTE[1]:
        return [C.CR_TERRAIN, C.CR_ROAD, "引用：箱根駅伝公式サイト「コース紹介」"]
    return [C.CR_TERRAIN, C.CR_ROAD, C.CR_RECORD, "換算の式：Minetti et al. 2002", C.CR_ILLUST]


if __name__ == "__main__":
    C.run(HERE, frame, credit)
