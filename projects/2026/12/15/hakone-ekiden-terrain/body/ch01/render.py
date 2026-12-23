"""217 km を真横から見る: 予想の点線を実測の断面が裏切り、登りの合計を東京タワーで量る。"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import common as C  # noqa: E402

km, z, _ = C.profile()
BOX = (110, 240, 1810, 840)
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
        C.rect(im, (x0, 852, x1, 902), c, a, 4)
        C.text(im, ((x0 + x1) / 2, 877), f"{i + 1}区  {C.OFFICIAL_KM[i + 1]}km", 30, C.WHITE, "bold", "mm", a)


def section(im, t, ch, flat, wall, t_legs):
    C.header(im, TITLE)
    prof.draw(im, flat * FLAT_U + wall * (1 - FLAT_U))
    legs(im, t, t_legs, (5,) if wall > 0 else ())


def towers(im, t, t0, meters, label, color):
    """登りの合計を、左から東京タワーを積む高さで比べる。1 m = 0.62 px (画面の中で同じ)。"""
    k, base = 0.55, 850
    C.header(im, TITLE)
    C.runs(im, (110, 250), [(label, 64, C.INK, "black"), ("  登りの合計", 44, C.MUTED, "bold")])
    g = C.ease((t - t0 - 0.2) / 1.2)
    C.rect(im, (430, base - meters * k * g, 680, base), color)
    C.runs(im, (555, base - meters * k * g - 24), [(f"{int(round(meters * g))}", 96, color, "black"), ("m", 54, color, "black")], "m")
    n = meters / 333
    C.line(im, [(300, base), (1700, base)], C.INK, 4)
    for i in range(int(np.ceil(n))):
        a = C.ramp(t, t0 + 1.2 + i * 0.3, 0.35)
        y = base - i * 333 * k
        C.tower(im, 1010, y, 333 * k, C.INK if i + 1 <= n else C.RULE, a)
    C.text(im, (1180, 490), "東京タワー (333m)", 46, C.INK, "bold", "la", C.ramp(t, t0 + 1.2))
    C.runs(im, (1180, 720), [("約 ", 56, C.INK, "black"), (f"{n:.1f}" if n > 2 else "1.2", 130, color, "black"), (" 本分", 56, C.INK, "black")], "l", C.ramp(t, t0 + 1.9))


def frame(im, t, ch):
    L = [ch.at(i) for i in range(10)]
    if t < L[5] - 0.1:
        flat = C.ease((t - L[3] - 0.2) / 3.6)
        section(im, t, ch, flat, 0, L[1])
        a = C.ramp(t, L[2] - 0.1)
        C.dashed(im, (BOX[0], 834), (BOX[2], BOX[3] - 728 / 960 * 600), C.MUTED, 6, u=C.ease((t - L[2]) / 1.6), alpha=a * (1 - 0.5 * C.ramp(t, L[3] + 0.5)))
        C.text(im, (930, 480), "予想のコース", 46, C.MUTED, "bold", "rm", a * (1 - C.ramp(t, L[3] + 1.0)))
        C.text(im, (110, 300), "東京・大手町から芦ノ湖まで", 50, C.INK, "bold", "ls", C.win(t, L[1], L[3]))
        C.runs(im, (110, 420), [("107.5", 120, C.INK, "black"), ("km を 5人で", 60, C.INK, "black")], "l", C.win(t, L[1] + 0.8, L[3]))
        C.runs(im, (110, 420), [("約87km、ほとんど ", 60, C.INK, "black"), ("平ら", 120, C.INK, "black")], "l", C.ramp(t, L[4]))
        C.text(im, (110, 300), "1区から4区まで", 50, C.INK, "bold", "ls", C.ramp(t, L[4]))
        p = C.ease((t - 0.4) / 3.0)
        if t < L[1]:
            C.line(im, [(BOX[0], 838), (BOX[0] + (BOX[2] - BOX[0]) * p, 838)], C.INK, 6)
            r = C.picture("runner.png", h=230)
            C.stamp_picture(im, r, BOX[0] + (BOX[2] - BOX[0] - r.width) * p, 610)
            C.runs(im, (110, 290), [("箱根駅伝", 90, C.INK, "black"), ("  正式名称：東京箱根間往復大学駅伝競走", 48, C.INK, "bold")])
            C.text(im, (110, 330), "この動画は、大会の主催者とは関係のない解説です", 40, C.MUTED, "bold", "la")
            C.text(im, (110, 880), "東京・大手町", 46, C.INK, "black", "lm")
            C.text(im, (1810, 880), "芦ノ湖", 46, C.INK, "black", "rm")
        return im
    if t < L[6] - 0.1:
        towers(im, t, L[5], 383, "1区から4区まで", C.FLAT)
        return im
    if t < L[7] - 0.1:
        section(im, t, ch, 1, C.ease((t - L[6] - 0.5) / 1.8), 0)
        C.text(im, (150, 400), "5区で、壁になる", 96, C.UP, "black", "la", C.ramp(t, ch.at(6, "カベ")))
        return im
    if t < L[8] - 0.1:
        towers(im, t, L[7], 864, "5区だけ", C.UP)
        return im
    if t < L[9] - 0.1:
        C.header(im, TITLE)
        for y, lab, share, t0, c in ((300, "距離", 0.193, L[8], C.INK), (580, "登りの合計", 0.69, ch.at(8, "ノボリノ"), C.UP)):
            a = C.ramp(t, t0)
            C.text(im, (110, y), f"往路の{lab}のうち、5区は", 48, C.INK, "bold", "la", a)
            C.rect(im, (110, y + 84, 1500, y + 194), C.RULE, a, 6)
            w = 1390 * share * C.ease((t - t0) / 1.1)
            C.rect(im, (1500 - w, y + 84, 1500, y + 194), c, a, 6)
            C.text(im, (1540, y + 139), f"{round(share * 100)}%", 120, c, "black", "lm", C.ramp(t, t0 + 0.6))
        return im
    section(im, t, ch, 1, 1, 0)
    a = C.ramp(t, L[9] + 0.6)
    x0, x1 = x_of(33), x_of(53)
    C.rect(im, (x0, 716, x1, 846), None, a, 8, C.INK, 6)
    C.text(im, ((x0 + x1) / 2, 650), "この坂は、きつい？", 60, C.INK, "black", "mm", a)
    return im


if __name__ == "__main__":
    C.run(HERE, frame, [C.CR_TERRAIN, C.CR_ROAD, "区間距離：箱根駅伝公式サイト", C.CR_ILLUST])
