"""坂の急さくらべ: 名のある坂を、縦横同じ縮尺の三角形で並べる。"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import common as C  # noqa: E402

k5, z5 = C.leg5()
TITLE = "権太坂は、本当に難所なのか"
ROWS = [("権太坂", "2区", 3.3), ("戸塚の手前", "2区", 4.6), ("遊行寺坂", "3区と8区", 6.9), ("5区の坂", "最も急な所", 10.2)]


def slope_row(im, y, name, sub, pct, u, hot=False, count=1.0):
    """幅 740 px の水平に対して pct% の高さ。縦横同じ縮尺なので、見えている角度が本当の角度。y は三角形の底。"""
    c = C.UP if hot else C.INK
    C.text(im, (110, y - 106), name, 68, c, "black", "lm", u)
    C.text(im, (110, y - 34), sub, 56, C.MUTED, "bold", "lm", u)
    w = 800 * C.ease(u)
    h = w * pct / 100
    C.poly(im, [(530, y), (530 + w, y - h), (530 + w, y)], c if hot else C.FLAT, u)
    C.num(im, (1810, y - 6), f"{pct * count:.1f}%", 160, c, "r", u)


def frame(im, t, ch):
    L = [ch.at(i) for i in range(12)]
    if t < L[2] - 0.1:
        C.photo(im, "gontazaka.jpg", t / L[2])
        C.runs(im, (90, 260), [("権太坂", 200, C.WHITE, "serif")], "l", C.ramp(t, ch.at(0, "ゴンタ")), 8, C.DARK)
        C.caption(im, 90, 320, "横浜市  2区の後半", 72, C.ramp(t, L[1]))
        C.caption(im, C.W - 60, 40, "権太坂上交差点 (2017年)", 56, 1, "r")
        return im
    C.header(im, TITLE)
    if t < L[3] - 0.1:
        a = C.ramp(t, L[2])
        C.poly(im, [(420, 720), (1500, 720), (1500, 610)], C.FLAT, a)
        C.line(im, [(420, 750), (1500, 750)], C.INK, 5, a)
        C.num(im, (960, 890), "200m", 160, C.INK, "m", a)
        r = C.picture("runner.png", h=300)
        u = C.ease((t - L[2]) / 3.4)
        x = 560 + 760 * u
        C.stamp_picture(im, r, x - r.width / 2, 720 - (x - 420) * 0.102 - 292, a)
        C.text(im, (110, 210), "コースの坂を、200mごとの傾きで比べる", 72, C.INK, "black", "lm", a)
        return im
    if L[8] - 0.1 <= t < L[10] - 0.1:
        a = C.ramp(t, L[8] - 0.1)
        C.rect(im, (0, 760, C.W, 900), (196, 214, 222), a)
        C.poly(im, [(0, 700), (480, 700), (560, 900), (0, 900)], C.FLAT, a)
        C.poly(im, [(1920, 700), (1440, 700), (1360, 900), (1920, 900)], C.FLAT, a)
        xs = np.linspace(400, 1520, 60)
        top = [(x, 700 - 120 * np.sin(np.pi * (x - 400) / 1120)) for x in xs]
        C.poly(im, top + [(x, y + 34) for x, y in reversed(top)], C.INK, a)
        for x in (720, 960, 1200):
            y = 730 - 120 * np.sin(np.pi * (x - 400) / 1120)
            C.rect(im, (x - 14, y, x + 14, 900), C.INK, a)
        b = C.ramp(t, L[8] + 1.2)
        C.dashed(im, (400, 700), (1520, 700), C.MUTED, 7, alpha=b)
        C.text(im, (960, 500), "本当の橋の盛り上がり", 64, C.INK, "black", "mm", a)
        C.text(im, (960, 815), "測ったのは、この点線", 64, C.INK, "black", "mm", b, 8, C.BG)
        C.text(im, (110, 210), "橋の坂は、標高データでは測れない", 76, C.INK, "black", "lm", a)
        C.text(im, (110, 325), "1区の六郷橋は、この比べ方に入っていない", 64, C.INK, "bold", "lm", C.ramp(t, L[9]))
        C.text(im, (C.W - 64, 850), "模式図", 56, C.INK, "bold", "rm", a)
        return im
    if t < L[11] - 0.1:
        starts = [L[3], L[4], L[6], L[10]]
        n = sum(t >= s for s in starts)
        C.progress(im, max(n, 1), 4, "か所")
        for i, (row, s) in enumerate(zip(ROWS, starts)):
            u = C.ramp(t, s, 0.7)
            slope_row(im, 325 + i * 186, *row, u, i == 3, C.ease((t - s) / 0.9))
        C.text(im, (530, 170), "縦と横は同じ縮尺", 56, C.MUTED, "bold", "lm", 1 - C.ramp(t, L[4] - 0.4))
        a = C.win(t, L[5], L[6])
        if a > 0.01:
            C.rect(im, (110, 560, 1810, 860), C.INK, 0.95 * a, 12)
            C.text(im, (160, 625), "公式のコース紹介", 60, C.WHITE, "bold", "lm", a)
            C.text(im, (160, 712), "「ラスト3kmには上り下りの", 80, C.WHITE, "black", "lm", a)
            C.text(im, (200, 806), "繰り返しが待ち受け」", 80, C.WHITE, "black", "lm", a)
        return im
    a = C.ramp(t, L[11] - 0.1)
    C.text(im, (110, 200), "5区の急な坂", 72, C.INK, "black", "lm", a)
    steep.draw(im, C.ease((t - L[11] + 0.1) / 1.6))
    C.runs(im, (110, 410), [("5%", 170, C.UP, "black"), (" を超える登り坂", 64, C.INK, "bold")], "l", C.ramp(t, L[11] + 0.8))
    return im


def steep_segments():
    """200 m の窓の傾きが 5% を超える登りを朱に。"""
    g = np.array([(np.interp(k + 0.1, k5, z5) - np.interp(k - 0.1, k5, z5)) / 200 for k in k5])
    out, a = [], None
    for k, v in zip(k5, g):
        if v > 0.05 and a is None:
            a = k
        elif v <= 0.05 and a is not None:
            out.append((a, k, C.UP))
            a = None
    return out


steep = C.Relief(k5, z5, (110, 260, 1810, 850), 960, steep_segments())

if __name__ == "__main__":
    C.run(HERE, frame, lambda t: ["写真：Quercus acuta / Wikimedia Commons (CC0)", "引用：箱根駅伝公式サイト「コース紹介」", C.CR_TERRAIN, C.CR_ROAD, C.CR_ILLUST])
