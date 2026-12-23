"""5 区を 1 km ずつ登る: 3D の地形で線をたどり、最高地点のあとの下りを断面で明かす。"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import common as C  # noqa: E402

k5, z5 = C.leg5()
SEG = [(0, 16.2, C.UP), (16.2, 20.8, C.DOWN)]
mini = C.Relief(k5, z5, (90, 150, 850, 370), 960, SEG)
big = C.Relief(k5, z5, (110, 260, 1810, 850), 960, SEG)
plate = C.Plate("climb", 40)
TITLE = "山登りの5区は、どこで終わるのか"


def panel(im, km):
    """左上に、いまの距離、標高、その 1 km の傾きと断面。"""
    C.rect(im, (60, 50, 880, 400), C.PANEL, 0.93, 10)
    zz = float(np.interp(km, k5, z5))
    i = min(int(km), 19)
    rise = np.interp(i + 1, k5, z5) - np.interp(i, k5, z5)
    C.runs(im, (90, 126), [(f"{km:.1f}", 76, C.INK, "black"), ("km", 38, C.INK, "black"), (f"  標高{zz:.0f}", 44, C.INK, "black"), ("m", 34, C.INK, "black")])
    C.runs(im, (850, 126), [("この1km ", 26, C.MUTED, "bold"), (f"{rise:+.0f}m", 50, C.UP if rise > 5 else C.INK, "black")], "r")
    mini.draw(im, 1, 0.22)
    mini.draw(im, km / 20.8)
    x, y = mini.xy(km)
    C.disc(im, x, y, 11, C.INK, 1, C.WHITE)


def frame(im, t, ch):
    L = [ch.at(i) for i in range(12)]
    if t < L[8] - 0.1:
        ts = [0, L[1], L[2], L[3], L[4], ch.at(4, "サカ"), L[5], ch.end(5), L[6], ch.at(7, "ヒョオコオ")]
        ks = [1.5, 1.8, 4.0, 4.6, 8.0, 8.6, 9.2, 10.0, 10.6, 16.18]
        k = float(np.interp(t, ts, ks))
        im = plate.frame((k - 1.5) / 14.68)
        panel(im, k)
        C.caption(im, C.W - 60, 60, "高さは1.6倍に強調", 28, 1, "r")
        a = C.win(t, L[1] + 0.4, L[2])
        C.caption(im, C.W - 60, 130, "箱根湯本を抜ける", 48, a, "r")
        a = C.win(t, ch.at(3, "タテ") - 0.2, L[4])
        if a > 0.01:
            C.rect(im, (1290, 130, 1860, 590), C.PANEL, 0.93 * a, 10)
            C.stamp_picture(im, C.picture("stairs.png", h=250), 1450, 150, a)
            C.text(im, (1575, 430), "1kmごとに、建物の", 40, C.INK, "bold", "mm", a)
            C.text(im, (1575, 494), "20階分以上", 70, C.UP, "black", "mm", a)
            C.text(im, (1575, 558), "1階を3mとして計算", 22, C.MUTED, "bold", "mm", a)
        C.caption(im, C.W - 60, 130, "宮ノ下で、坂がゆるむ", 48, C.win(t, L[4] + 0.5, L[5]), "r")
        C.caption(im, C.W - 60, 130, "いちばん急な1km  +76m", 60, C.win(t, L[5] + 0.3, L[6]), "r", C.UP)
        C.caption(im, C.W - 60, 130, "5%を超える登り坂は、合計10km", 48, C.win(t, L[6] + 0.3, L[7]), "r")
        C.caption(im, C.W - 60, 130, "国道1号のいちばん高い所  約874m", 52, C.ramp(t, ch.at(7, "コクドオ")), "r", C.UP)
        return im
    if t < L[11] - 0.1:
        C.header(im, TITLE)
        u = 16.2 / 20.8 + C.ease((t - ch.at(9, "ソシテ")) / 1.6) * 4.6 / 20.8
        big.draw(im, u)
        x, y = big.xy(16.2)
        C.line(im, [(x, y - 14), (x, y - 70)], C.INK, 4)
        C.text(im, (x, y - 96), "16.2km  約874m", 44, C.INK, "black", "mm")
        a = C.win(t, L[8] + 0.3, L[9])
        C.text(im, (150, 330), "ここで、終わり？", 100, C.INK, "black", "la", a)
        C.runs(im, (150, 420), [("ゴールまで、まだ ", 54, C.INK, "black"), ("4.6km", 130, C.DOWN, "black")], "l", C.win(t, L[9] + 0.5, L[10]))
        C.runs(im, (150, 420), [("145m", 130, C.DOWN, "black"), (" を一気に下る", 54, C.INK, "black")], "l", C.ramp(t, L[10]))
        if t > L[10]:
            k = 16.2 + 4.6 * C.ease((t - L[10] - 0.3) / 3.6)
            px, py = big.xy(k)
            r = C.picture("runner.png", h=130)
            C.stamp_picture(im, r, px - r.width / 2, py - 128)
        for k, s in ((0.0, "小田原"), (20.8, "芦ノ湖")):
            C.text(im, (110 + 1700 * k / 20.8, 882), s, 40, C.INK, "black", "lm" if k == 0 else "rm")
        return im
    C.photo(im, "Lake_Ashi_Hakone_volcano_2010.jpg", (t - L[11]) / (ch.total - L[11]))
    C.text(im, (90, 150), "走る人の差は、", 100, C.WHITE, "serif", "la", C.ramp(t, ch.at(11, "ハシ")), 6, C.DARK)
    C.text(im, (90, 290), "どれくらい開く？", 130, C.WHITE, "serif", "la", C.ramp(t, ch.at(11, "ドレク")), 6, C.DARK)
    C.caption(im, C.W - 60, 60, "芦ノ湖と箱根山", 28, 1, "r")
    return im


T8 = C.Chapter(HERE).at(8)


def credit(t):
    """3D の画の間はその出典、あとは断面と写真の出典。"""
    if t < T8 - 0.1:
        return [C.CR_PHOTO, C.CR_LANDSAT, C.CR_ROAD, C.CR_ILLUST]
    return [C.CR_TERRAIN, C.CR_ROAD, C.CR_ILLUST, "写真：Batholith / Wikimedia Commons (PD)"]


if __name__ == "__main__":
    C.run(HERE, frame, credit)
