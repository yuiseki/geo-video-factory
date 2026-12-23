"""5 区を 1 km ずつ登る: 3D の地形で線をたどり、最高地点のあとの下りを断面で明かす。"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import common as C  # noqa: E402

k5, z5 = C.leg5()
SEG = [(0, 16.2, C.UP), (16.2, 20.8, C.DOWN)]
mini = C.Relief(k5, z5, (70, 185, 880, 355), 960, SEG)
big = C.Relief(k5, z5, (110, 260, 1810, 850), 960, SEG)
plate = C.Plate("climb", 40)
TITLE = "山登りの5区は、どこで終わるのか"


def panel(im, km):
    """左上に、いまの距離、標高、その 1 km の登りと断面。"""
    C.rect(im, (40, 40, 910, 470), C.PANEL, 0.93, 10)
    zz = float(np.interp(km, k5, z5))
    i = min(int(km), 19)
    rise = np.interp(i + 1, k5, z5) - np.interp(i, k5, z5)
    C.num(im, (70, 150), f"{km:.1f}km", 110, C.INK)
    C.runs(im, (880, 150), [("標高 ", 56, C.INK, "bold"), (f"{zz:.0f}", 88, C.INK, "black"), ("m", 56, C.INK, "black")], "r")
    C.runs(im, (70, 446), [("この1kmで ", 56, C.INK, "bold"), (f"{rise:+.0f}", 88, C.UP if rise > 5 else C.INK, "black"), ("m", 56, C.UP if rise > 5 else C.INK, "black")])
    mini.draw(im, 1, 0.22)
    mini.draw(im, km / 20.8)
    x, y = mini.xy(km)
    C.disc(im, x, y, 11, C.INK, 1, C.WHITE)


def frame(im, t, ch):
    L = [ch.at(i) for i in range(12)]
    if t < L[8] - 0.1:
        ts = [0, L[1], L[2], L[3], L[4], ch.at(4, "サカ"), L[5], ch.end(5), L[6], ch.at(7, "ヒョオコオ")]
        ks = [1.5, 1.8, 4.0, 4.6, 8.0, 8.4, 8.97, 9.98, 10.6, 16.18]
        k = float(np.interp(t, ts, ks))
        im = plate.frame((k - 1.5) / 14.68)
        panel(im, k)
        C.caption(im, C.W - 60, 40, "高さは1.6倍に強調", 56, 1, "r")
        C.caption(im, C.W - 60, 150, "箱根湯本を抜ける", 72, C.win(t, L[1] + 0.4, L[2]), "r")
        a = C.win(t, ch.at(3, "タテ") - 0.2, L[4])
        if a > 0.01:
            C.rect(im, (1190, 140, 1860, 730), C.PANEL, 0.93 * a, 10)
            q = C.picture("stairs.png", h=210)
            C.stamp_picture(im, q, 1525 - q.width / 2, 155, a)
            C.text(im, (1525, 410), "1kmごとに、建物の", 60, C.INK, "bold", "mm", a)
            C.runs(im, (1525, 600), [("20", 170, C.UP, "black"), ("階分以上", 88, C.UP, "black")], "m", a)
            C.text(im, (1525, 675), "1階を3mとして計算", 56, C.INK, "bold", "mm", a)
        C.caption(im, C.W - 60, 150, "宮ノ下で、坂がゆるむ", 72, C.win(t, L[4] + 0.5, L[5]), "r")
        C.card(im, "いちばん急な1km", "+76m", C.win(t, L[5] + 0.3, L[6]), C.UP)
        C.card(im, "5%を超える登り坂の合計", "10km", C.win(t, L[6] + 0.3, L[7]), C.UP)
        C.card(im, "国道1号のいちばん高い所", "約874m", C.ramp(t, ch.at(7, "ヒョオコオ")), C.UP)
        return im
    if t < L[11] - 0.1:
        C.header(im, TITLE)
        u = 16.2 / 20.8 + C.ease((t - ch.at(9, "ソシテ")) / 1.6) * 4.6 / 20.8
        big.draw(im, u)
        x, y = big.xy(16.2)
        C.line(im, [(x, y - 14), (x, y - 60)], C.INK, 4)
        C.text(im, (x, y - 100), "16.2km  約874m", 64, C.INK, "black", "mm")
        a = C.win(t, L[8] + 0.3, L[9])
        C.text(im, (110, 290), "ここで、終わり？", 120, C.INK, "black", "la", a)
        a = C.win(t, L[9] + 0.5, L[10])
        C.text(im, (110, 220), "ゴールまで、まだ", 72, C.INK, "black", "lm", a)
        C.num(im, (110, 420), "4.6km", 180, C.DOWN, "l", a)
        a = C.ramp(t, L[10])
        C.text(im, (110, 220), "ここから一気に下る", 72, C.INK, "black", "lm", a)
        C.num(im, (110, 420), "145m", 180, C.DOWN, "l", a)
        if t > L[10]:
            k = 16.2 + 4.6 * C.ease((t - L[10] - 0.3) / 3.6)
            px, py = big.xy(k)
            r = C.picture("runner.png", h=130)
            C.stamp_picture(im, r, px - r.width / 2, py - 128)
        for k, s in ((0.0, "小田原"), (20.8, "芦ノ湖")):
            C.text(im, (110 + 1700 * k / 20.8, 880), s, 56, C.INK, "black", "lm" if k == 0 else "rm")
        return im
    C.photo(im, "Lake_Ashi_Hakone_volcano_2010.jpg", (t - L[11]) / (ch.total - L[11]))
    C.text(im, (90, 170), "走る人の差は、", 120, C.WHITE, "serif", "la", C.ramp(t, ch.at(11, "ハシ")), 6, C.DARK)
    C.text(im, (90, 330), "どれくらい開く？", 150, C.WHITE, "serif", "la", C.ramp(t, ch.at(11, "ドレク")), 6, C.DARK)
    C.caption(im, C.W - 60, 40, "芦ノ湖と箱根山", 56, 1, "r")
    return im


T8 = C.Chapter(HERE).at(8)


def credit(t):
    """3D の画の間はその出典、あとは断面と写真の出典。"""
    if t < T8 - 0.1:
        return [C.CR_PHOTO, C.CR_LANDSAT, C.CR_ROAD, C.CR_ILLUST]
    return [C.CR_TERRAIN, C.CR_ROAD, C.CR_ILLUST, "写真：Batholith / Wikimedia Commons (PD)"]


if __name__ == "__main__":
    C.run(HERE, frame, credit)
