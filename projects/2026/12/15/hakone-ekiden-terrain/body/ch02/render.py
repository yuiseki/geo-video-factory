"""坂の急さくらべ: 名のある坂を、縦横同じ縮尺の三角形で並べる。"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import common as C  # noqa: E402

k5, z5 = C.leg5()
TITLE = "権太坂は、本当に難所なのか"
ROWS = [("権太坂", "2区", 3.3), ("戸塚の手前", "2区の最後の3km", 4.6), ("遊行寺坂", "3区は下り、8区は登り", 6.9), ("5区の坂", "いちばん急な所", 10.2)]


def slope_row(im, y, name, sub, pct, u, hot=False, count=1.0):
    """幅 860 px の水平に対して pct% の高さ。縦横同じ縮尺なので、見えている角度が本当の角度。"""
    c = C.UP if hot else C.INK
    C.text(im, (110, y - 62), name, 58, c, "black", "la", u)
    C.text(im, (110, y + 6), sub, 32, C.MUTED, "bold", "la", u)
    w = 860 * C.ease(u)
    h = w * pct / 100
    C.poly(im, [(600, y + 40), (600 + w, y + 40 - h), (600 + w, y + 40)], c if hot else C.FLAT, u)
    C.runs(im, (1790, y + 38), [(f"{pct * count:.1f}", 104, c, "black"), ("%", 60, c, "black")], "r", u)


def frame(im, t, ch):
    L = [ch.at(i) for i in range(12)]
    if t < L[2] - 0.1:
        C.photo(im, "gontazaka.jpg", t / L[2])
        C.runs(im, (90, 210), [("権太坂", 170, C.WHITE, "serif")], "l", C.ramp(t, ch.at(0, "ゴンタ")), 8, C.DARK)
        C.caption(im, 90, 270, "横浜市  2区の後半", 44, C.ramp(t, L[1]))
        C.caption(im, C.W - 60, 60, "権太坂上交差点 (2017年)", 28, 1, "r")
        return im
    C.header(im, TITLE)
    if t < L[3] - 0.1:
        a = C.ramp(t, L[2])
        C.poly(im, [(420, 760), (1500, 760), (1500, 650)], C.FLAT, a)
        C.line(im, [(420, 800), (1500, 800)], C.INK, 5, a)
        C.text(im, (960, 846), "200m", 60, C.INK, "black", "mm", a)
        r = C.picture("runner.png", h=300)
        u = C.ease((t - L[2]) / 3.4)
        x = 560 + 760 * u
        C.stamp_picture(im, r, x - r.width / 2, 760 - (x - 420) * 0.102 - 292, a)
        C.text(im, (110, 250), "コースの坂を、200mごとの傾きで比べる", 60, C.INK, "black", "la", a)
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
        C.text(im, (960, 480), "本当の橋の盛り上がり", 46, C.INK, "black", "mm", a)
        C.text(im, (960, 800), "測ったのは、前後の地面をつないだ線", 46, C.INK, "black", "mm", b, 6, C.BG)
        C.text(im, (110, 250), "橋の坂は、標高データでは測れない", 60, C.INK, "black", "la", a)
        C.text(im, (110, 340), "1区の六郷橋は、この比べ方に入っていない", 46, C.MUTED, "bold", "la", C.ramp(t, L[9]))
        C.text(im, (C.W - 64, 880), "模式図", 30, C.INK, "bold", "rm", a)
        return im
    if t < L[11] - 0.1:
        starts = [L[3], L[4], L[6], L[10]]
        n = sum(t >= s for s in starts)
        C.progress(im, max(n, 1), 4, "か所")
        C.text(im, (600, 204), "縦と横は同じ縮尺", 32, C.MUTED, "bold", "lm")
        for i, (row, s) in enumerate(zip(ROWS, starts)):
            u = C.ramp(t, s, 0.7)
            slope_row(im, 330 + i * 162, *row, u, i == 3, C.ease((t - s) / 0.9))
        a = C.win(t, L[5], L[6])
        C.caption(im, 600, 560, "公式のコース紹介「ラスト3kmには上り下りの繰り返しが待ち受け」", 34, a)
        return im
    a = C.ramp(t, L[11] - 0.1)
    C.text(im, (110, 230), "5区の急な坂", 60, C.INK, "black", "la", a)
    steep.draw(im, C.ease((t - L[11] + 0.1) / 1.6))
    C.runs(im, (110, 420), [("5%", 110, C.UP, "black"), (" を超える登り坂", 50, C.INK, "bold")], "l", C.ramp(t, L[11] + 0.8))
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
