"""217 km を真横から見る: 予想の点線を実測の断面が裏切り、登りの合計を東京タワーで量る。"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import common as C  # noqa: E402

km, z, _ = C.profile()
BOX = (110, 240, 1810, 820)
prof = C.Relief(km, z, BOX, 960, [(86.7, 102.9, C.UP), (102.9, 107.5, C.DOWN)])
EDGE = np.cumsum([0, 21.3, 23.1, 21.4, 20.9, 20.8])
TITLE = "箱根駅伝の往路を、真横から見る"
FLAT_U = 86.7 / 107.5


def x_of(k):
    return BOX[0] + k / 107.5 * (BOX[2] - BOX[0])


def legs(im, t, t0, hot=()):
    for i in range(5):
        a = C.ramp(t, t0 + i * 0.16, 0.3)
        x0, x1 = x_of(EDGE[i]) + 3, x_of(EDGE[i + 1]) - 3
        c = C.UP if i == 4 and 5 in hot else C.INK
        C.rect(im, (x0, 830, x1, 906), c, a, 4)
        C.text(im, ((x0 + x1) / 2, 867), f"{i + 1}区 {C.OFFICIAL_KM[i + 1]}km", 56, C.WHITE, "bold", "mm", a)


def section(im, t, ch, flat, wall, t_legs):
    C.header(im, TITLE)
    prof.draw(im, flat * FLAT_U + wall * (1 - FLAT_U))
    legs(im, t, t_legs, (5,) if wall > 0 else ())


def towers(im, t, t0, meters, label, color):
    """登りの合計を、左から東京タワーを積む高さで比べる。縮尺は画面の中で同じ。"""
    k, base = 0.5, 870
    C.header(im, TITLE)
    C.text(im, (110, 200), label + "の、登りの合計", 64, C.INK, "black", "lm")
    g = C.ease((t - t0 - 0.2) / 1.2)
    C.rect(im, (430, base - meters * k * g, 680, base), color)
    C.num(im, (555, base - meters * k * g - 24), f"{int(round(meters * g))}m", 160, color, "m")
    n = meters / 333
    C.line(im, [(300, base), (1700, base)], C.INK, 4)
    for i in range(int(np.ceil(n))):
        a = C.ramp(t, t0 + 1.2 + i * 0.3, 0.35)
        C.tower(im, 1010, base - i * 333 * k, 333 * k, C.INK if i + 1 <= n else C.RULE, a)
    C.text(im, (1180, 490), "東京タワー (333m)", 60, C.INK, "bold", "la", C.ramp(t, t0 + 1.2))
    C.runs(im, (1180, 740), [("約 ", 72, C.INK, "black"), (f"{n:.1f}" if n > 2 else "1.2", 180, color, "black"), (" 本分", 72, C.INK, "black")], "l", C.ramp(t, t0 + 1.9))


def frame(im, t, ch):
    L = [ch.at(i) for i in range(10)]
    t_km = ch.at(1, "オオロ") - 0.1      # ここまで、正式表記と断りを出しておく
    if t < L[5] - 0.1:
        flat = C.ease((t - L[3] - 0.2) / 3.6)
        section(im, t, ch, flat, 0, t_km)
        if t < t_km:
            p = C.ease((t - 0.4) / 5.0)
            C.line(im, [(BOX[0], 818), (BOX[0] + (BOX[2] - BOX[0]) * p, 818)], C.INK, 6)
            r = C.picture("runner.png", h=230)
            C.stamp_picture(im, r, BOX[0] + (BOX[2] - BOX[0] - r.width) * p, 590)
            C.text(im, (110, 205), "箱根駅伝", 100, C.INK, "black", "lm")
            C.text(im, (110, 325), "正式表記：東京箱根間往復大学駅伝競走", 72, C.INK, "black", "lm")
            C.text(im, (110, 430), "この動画は、大会の主催者とは関係のない解説です", 68, C.INK, "bold", "lm")
            C.text(im, (110, 870), "東京・大手町", 56, C.INK, "black", "lm")
            C.text(im, (1810, 870), "芦ノ湖", 56, C.INK, "black", "rm")
            return im
        a = C.ramp(t, L[2] - 0.1)
        C.dashed(im, (BOX[0], 814), (BOX[2], BOX[3] - 728 / 960 * 580), C.MUTED, 6, u=C.ease((t - L[2]) / 1.6), alpha=a * (1 - 0.5 * C.ramp(t, L[3] + 0.5)))
        C.text(im, (930, 470), "予想のコース", 64, C.MUTED, "bold", "rm", a * (1 - C.ramp(t, L[3] + 1.0)))
        b = C.win(t, t_km, L[3])
        C.text(im, (110, 205), "往路：東京・大手町から芦ノ湖まで", 60, C.INK, "bold", "lm", b)
        C.runs(im, (110, 400), [("107.5", 170, C.INK, "black"), ("km", 96, C.INK, "black"), (" を5人で", 64, C.INK, "black")], "l", b)
        b = C.ramp(t, L[4])
        C.text(im, (110, 205), "1区から4区まで", 64, C.INK, "bold", "lm", b)
        C.runs(im, (110, 400), [("約", 72, C.INK, "black"), ("87", 170, C.INK, "black"), ("km", 96, C.INK, "black"), (" ほとんど平ら", 72, C.INK, "black")], "l", b)
        return im
    if t < L[6] - 0.1:
        towers(im, t, L[5], 383, "1区から4区まで", C.FLAT)
        return im
    if t < L[7] - 0.1:
        section(im, t, ch, 1, C.ease((t - L[6] - 0.5) / 1.8), 0)
        C.text(im, (150, 400), "5区で、壁になる", 110, C.UP, "black", "la", C.ramp(t, ch.at(6, "カベ")))
        return im
    if t < L[8] - 0.1:
        towers(im, t, L[7], 864, "5区だけ", C.UP)
        return im
    if t < L[9] - 0.1:
        # 冒頭の 69% を壁に返し、そのあと 5 区の距離の割合を横の帯で並べる
        section(im, t, ch, 1, 1, 0)
        C.runs(im, (110, 330), [("登りの ", 72, C.INK, "black"), ("69%", 200, C.UP, "black")], "l", C.ramp(t, ch.at(8, "ロクジュウ") - 0.1))
        t0 = ch.at(8, "ゴクノ") - 0.1
        C.runs(im, (110, 600), [("距離の ", 72, C.INK, "black"), ("19%", 200, C.INK, "black")], "l", C.ramp(t, t0))
        C.line(im, [(x_of(86.7), 800), (x_of(86.7), 230), (x_of(107.5), 230), (x_of(107.5), 800)], C.INK, 7, C.ramp(t, t0))
        return im
    section(im, t, ch, 1, 1, 0)
    a = C.ramp(t, L[9] + 0.6)
    x0, x1 = x_of(33), x_of(53)
    C.rect(im, (x0, 700, x1, 824), None, a, 8, C.INK, 6)
    C.text(im, ((x0 + x1) / 2, 620), "この坂は、きつい？", 84, C.INK, "black", "mm", a)
    return im


if __name__ == "__main__":
    C.run(HERE, frame, [C.CR_TERRAIN, C.CR_ROAD, "区間距離：箱根駅伝公式サイト", C.CR_ILLUST])
