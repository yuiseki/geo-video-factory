"""下りの 6 区: 生のペースの順と、平地に換算したペースの順を並べ替えて見せる。"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import common as C  # noqa: E402

k5, z5 = C.leg5()
SEG = [(0, 16.2, C.DOWN), (16.2, 20.8, C.UP)]
mini = C.Relief(k5, z5, (90, 150, 850, 370), 960, SEG, flip=True)
big = C.Relief(k5, z5, (110, 260, 1810, 850), 960, SEG, flip=True)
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
        y = 262 + 62 * C.lerp(a[s], b[s], u)
        v = C.lerp(RAW[s], EQUIV[s], u)
        c = C.leg_color(s)
        w = (v - 140) / 55 * 1000
        C.rect(im, (330, y, 330 + w, y + 50), c, alpha if s in hot else 0.55 * alpha, 4)
        C.text(im, (300, y + 25), f"{s}区", 42, c if s in hot else C.INK, "black", "rm", alpha)
        C.text(im, (330 + w + 20, y + 25), pace(v), 42, c if s in hot else C.INK, "black", "lm", alpha)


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
        C.text(im, (1790, 230), "6区は、5区の逆の道", 72, C.DOWN, "black", "ra", C.win(t, 0.3, L[1]))
        C.text(im, (1790, 230), "はじめの4kmあまりは、登り", 72, C.UP, "black", "ra", C.ramp(t, ch.at(1, "ハジ")))
        for q, n in ((0.0, "芦ノ湖"), (20.8, "小田原")):
            C.text(im, (110 + 1700 * q / 20.8, 882), n, 40, C.INK, "black", "lm" if q == 0 else "rm")
        return im
    if t < t3:
        k = C.lerp(4.8, 16.8, (t - L[2] + 0.1) / (t3 - L[2] + 0.1))      # down.mp4 が映している範囲
        im = plate.frame((k - 4.8) / 12.0)
        C.rect(im, (60, 50, 880, 400), C.PANEL, 0.93, 10)
        C.runs(im, (90, 126), [("6区  ", 60, C.DOWN, "black"), (f"{k:.1f}", 76, C.INK, "black"), ("km", 38, C.INK, "black"),
                               (f"   標高 {np.interp(20.8 - k, k5, z5):.0f}m", 46, C.INK, "black")])
        mini.draw(im, 1, 0.22)
        mini.draw(im, k / 20.8)
        x, y = mini.xy(20.8 - k)
        C.disc(im, x, y, 11, C.INK, 1, C.WHITE)
        C.caption(im, C.W - 60, 60, "高さは1.6倍に強調", 28, 1, "r")
        C.caption(im, C.W - 60, 130, "小田原まで800m以上を下る", 50, C.win(t, L[2] + 0.2, L[3]), "r", C.DOWN)
        C.caption(im, C.W - 60, 130, "6区の区間記録  56分47秒", 60, C.ramp(t, L[3]), "r", C.DOWN)
        return im
    C.header(im, TITLE)
    if t < L[4] - 0.1:
        C.text(im, (110, 204), "区間記録の、1kmあたりの時間 (速い順)", 40, C.MUTED, "bold", "lm")
        table(im, 0, C.ramp(t, t3))
        C.text(im, (C.W - 80, 290), "6区がいちばん速い", 62, C.DOWN, "black", "ra", C.ramp(t, ch.at(3, "ハヤ")))
        return im
    if t < L[6] - 0.1:
        big.draw(im, 1)
        C.text(im, (1790, 260), "下りだから、楽？", 100, C.INK, "black", "ra", C.win(t, L[4], L[5]))
        C.text(im, (1790, 260), "そうとは限らない", 100, C.INK, "black", "ra", C.ramp(t, L[5]))
        return im
    if t < L[7] - 0.1:
        C.text(im, (110, 230), "6区を、平地の距離に直すと", 66, C.INK, "black", "la")
        k, x0 = 60, 110
        C.rect(im, (x0, 370, x0 + 20.8 * k, 480), C.DOWN, 1, 4)
        C.text(im, (x0 + 24, 425), "実際の6区", 46, C.WHITE, "black", "lm")
        C.text(im, (x0 + 20.8 * k + 24, 425), "20.8km", 76, C.DOWN, "black", "lm")
        u = C.ease((t - L[6] - 1.0) / 1.2)
        C.rect(im, (x0, 560, x0 + 17.9 * k * u, 670), C.FLAT, 1, 4)
        C.text(im, (x0 + 24, 615), "平地なら", 46, C.WHITE, "black", "lm", C.ramp(u, 0.3, 0.2))
        C.text(im, (x0 + 17.9 * k * u + 24, 615), "17.9km", 76, C.INK, "black", "lm", C.ramp(u, 0.7, 0.2))
        C.text(im, (110, 850), "一定の速さで走った実験の式です。レースの速さは予測できません。", 36, C.MUTED, "bold", "la")
        return im
    if t < L[10] - 0.1:
        u = C.ease((t - L[7] - 0.8) / 2.2)
        C.text(im, (110, 204), "区間記録の、1kmあたりの時間 (速い順)", 40, C.MUTED, "bold", "lm", 1 - u)
        C.text(im, (110, 204), "平地の距離に直した、1kmあたりの時間 (速い順)", 40, C.INK, "black", "lm", u)
        table(im, u)
        C.text(im, (C.W - 80, 700), "6区は、10番目へ", 60, C.DOWN, "black", "ra", C.ramp(t, ch.at(7, "コ")))
        C.text(im, (C.W - 80, 250), "5区は、1番へ", 60, C.UP, "black", "ra", C.ramp(t, L[8]))
        a = C.ramp(t, L[9])
        C.text(im, (C.W - 80, 520), "レースの速さの", 40, C.MUTED, "bold", "ra", a)
        C.text(im, (C.W - 80, 574), "予測ではない", 40, C.MUTED, "bold", "ra", a)
        return im
    if t < L[11] - 0.1:
        C.text(im, (110, 220), "同じ山を登って、下ると", 66, C.INK, "black", "la")
        base, k = 560, 60
        C.line(im, [(330, base), (1600, base)], C.INK, 4)
        a, b = C.ease((t - L[10] - 0.1) / 0.8), C.ease((t - ch.at(10, "クダリ")) / 0.8)
        C.rect(im, (520, base - 4.6 * k * a * 0.8, 780, base), C.UP)
        C.text(im, (820, base - 110), "登りで余分に  +4.6km分", 54, C.UP, "black", "lm", a)
        C.rect(im, (520, base, 780, base + 2.9 * k * b * 0.8), C.DOWN)
        C.text(im, (820, base + 70), "下りで戻る  -2.9km分", 54, C.DOWN, "black", "lm", b)
        C.text(im, (650, 800), "取り返しきれない", 76, C.INK, "black", "lm", C.ramp(t, ch.at(10, "トリ")))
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
        b = C.ramp(t, ch.at(11, "ブレ")) * (1 - hop / 24 * 0.6)
        C.text(im, (1790, 300), "着地のたびに、", 60, C.INK, "black", "ra", a)
        C.text(im, (1790, 380), "筋肉が伸ばされながら", 60, C.INK, "black", "ra", C.ramp(t, ch.at(11, "アシ")))
        C.text(im, (1790, 470), "ブレーキ", 110, C.DOWN, "black", "ra", b if b > 0 else 0)
        return im
    if t < L[13] - 0.1:
        big.draw(im, 1)
        a = C.ramp(t, L[12] + 0.3)
        x0 = 110 + 1700 * (17.8 / 20.8)
        C.rect(im, (x0, 560, 1810, 850), None, a, 6, C.INK, 7)
        C.text(im, ((x0 + 1810) / 2, 515), "残り3km", 56, C.INK, "black", "mm", a)
        C.text(im, (1790, 160), "「足への負担も大きく、下りで飛ばしすぎると", 56, C.INK, "black", "ra", a)
        C.text(im, (1790, 240), "残り3kmが苦しく、ペース配分がカギとなる」", 56, C.DOWN, "black", "ra", C.ramp(t, ch.at(12, "ノコリ")))
        C.text(im, (1790, 330), "引用：箱根駅伝公式サイト「コース紹介」6区", 36, C.MUTED, "bold", "ra", a)
        return im
    now = C.spread()["now"]
    C.rect(im, (C.W - 330, 160, C.W - 64, 240), C.INK, 1, 6)
    C.text(im, (C.W - 197, 200), "仮説", 44, C.WHITE, "black", "mm")
    for x, s, lab in ((190, 5, "登り：体を持ち上げる力の差"), (1030, 6, "下り：脚が耐える速さの上限")):
        c, h = C.leg_color(s), 430 * now[s] / 190
        g = C.ease((t - L[13]) / 0.8)
        C.rect(im, (x, 800 - h * g, x + 240, 800), c)
        C.text(im, (x + 120, 800 - h * g - 44), C.mmss(now[s]), 60, c, "black", "mm", g)
        C.text(im, (x + 270, 780), f"{s}区", 100, c, "black", "ls")
        C.text(im, (x, 850), lab, 48, C.INK, "black", "lm")
    C.line(im, [(150, 800), (1770, 800)], C.INK, 4)
    C.text(im, (110, 204), "区間1位と10位のタイムの差", 40, C.MUTED, "bold", "lm")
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
