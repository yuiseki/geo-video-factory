"""なぜ箱根だったのか: 1919 年の汽車の中、東京から日光の案、たいまつの夜道。古い絵はがきと広重の絵で見せる。"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import common as C  # noqa: E402

TITLE = "なぜ、箱根だったのか"


def card(im, x, y, w, h, year, alpha):
    C.rect(im, (x, y, x + w, y + h), C.PANEL, alpha, 12, C.INK, 6)
    C.text(im, (x + w / 2, y + h / 2), year, 170, C.INK, "black", "mm", alpha)


def frame(im, t, ch):
    L = [ch.at(i) for i in range(12)]
    if t < L[1] - 0.1:
        C.photo(im, "Old_Hakone_Road_NYPL.jpg", t / L[1], crop=ROAD)
        C.text(im, (90, 170), "なぜ、この山を", 130, C.WHITE, "serif", "la", C.ramp(t, 0.2), 7, C.DARK)
        C.text(im, (90, 340), "走ることに？", 130, C.WHITE, "serif", "la", C.ramp(t, ch.at(0, "ナ")), 7, C.DARK)
        C.caption(im, C.W - 60, 40, "箱根の旧街道 (古い絵はがき)", 56, 1, "r")
        return im
    if t < L[4] - 0.1:
        C.header(im, TITLE)
        if t < L[2] - 0.1:
            card(im, 110, 190, 740, 270, "1919年", C.ramp(t, L[1]))
            C.text(im, (110, 530), "金栗四三たち3人が、", 84, C.INK, "black", "la", C.ramp(t, ch.at(1, "カナ")))
            C.text(im, (110, 650), "汽車の中で", 84, C.INK, "black", "la", C.ramp(t, ch.at(1, "キシャ")))
            C.text(im, (110, 770), "長距離走を語り合う", 84, C.INK, "black", "la", C.ramp(t, ch.at(1, "チョオキョリ")))
            a = C.ramp(t, ch.at(1, "キシャ"))
            train(im, 1010, 330, a, t)
            return im
        k = 1700 / 1300
        a = C.ramp(t, L[2])
        if t < L[3] - 0.1:
            C.text(im, (110, 230), "その年の夏に、金栗が走った距離", 80, C.INK, "black", "lm", a)
            u = C.ease((t - L[2] - 1.2) / 2.4)
            C.rect(im, (110, 330, 110 + 1200 * k * u, 550), C.INK, 1, 4)
            C.text(im, (140, 440), "下関 → 東京", 76, C.WHITE, "black", "lm", C.ramp(u, 0.3, 0.2))
            C.num(im, (110 + 1200 * k * u - 30, 504), "約1200km", 180, C.WHITE, "r", C.ramp(u, 0.85, 0.15))
            C.rect(im, (110, 630, 110 + 107.5 * k, 850), C.FLAT, C.ramp(t, L[2] + 2.4), 4)
            C.text(im, (110 + 107.5 * k + 36, 740), "箱根駅伝の往路", 76, C.INK, "black", "lm", C.ramp(t, L[2] + 2.4))
            C.num(im, (1779, 804), "107.5km", 180, C.INK, "r", C.ramp(t, L[2] + 2.4))
            return im
        C.text(im, (110, 220), "3人の話は、アメリカ大陸へ", 88, C.INK, "black", "lm", C.ramp(t, L[3]))
        u = C.ease((t - L[3] - 0.8) / 2.5)
        C.line(im, [(200, 640), (1720, 640)], C.RULE, 14)
        C.line(im, [(200, 640), (200 + 1520 * u, 640)], C.INK, 14)
        for x, s, an in ((200, "西海岸", "lm"), (1720, "東海岸", "rm")):
            C.text(im, (x, 715), s, 68, C.INK, "black", an)
        r = C.picture("runner.png", h=230)
        C.stamp_picture(im, r, 200 + 1520 * u - r.width / 2, 402)
        C.text(im, (1720, 850), "計画が生まれたと伝えられている", 68, C.INK, "bold", "rm", C.ramp(t, L[3] + 1))
        return im
    if t < L[5] - 0.1:
        C.header(im, TITLE)
        for i, (s, sub, t0, c) in enumerate((("箱根駅伝は、その予選だった", "よく聞く話", L[4], C.INK), ("あとから作られた話", "異説", ch.at(4, "ア"), C.INK))):
            a = C.ramp(t, t0)
            y = 190 + i * 255
            C.rect(im, (110, y, 1810, y + 230), C.PANEL, a, 12, C.RULE, 4)
            C.text(im, (160, y + 58), sub, 60, C.MUTED, "bold", "lm", a)
            C.text(im, (160, y + 155), s, 96, c, "black", "lm", a)
        C.text(im, (960, 800), "はっきりしない", 120, C.INK, "black", "mm", C.ramp(t, ch.at(4, "ハッ")))
        return im
    if t < L[8] - 0.1:
        C.header(im, TITLE)
        no = C.ramp(t, L[6] + 0.8)
        a = C.ramp(t, ch.at(5, "トオキョオ") - 0.1)
        ox, oy = 420, 540
        C.disc(im, ox, oy, 20, C.INK)
        C.text(im, (ox - 40, oy), "東京", 84, C.INK, "black", "rm")
        C.dashed(im, (ox, oy), (1360, 300), C.INK, 9, u=C.ease((t - ch.at(5, "トオキョオ")) / 1.0), alpha=a * (1 - 0.65 * no))
        C.text(im, (1400, 300), "日光", 130, C.INK, "black", "lm", a * (1 - 0.6 * no))
        C.text(im, (1810, 420), "はじめに出たとされる案", 60, C.MUTED, "bold", "rm", a * (1 - 0.6 * no))
        C.text(im, (800, 330), "遠すぎる", 88, C.INK, "black", "mm", C.win(t, L[6] + 0.8, L[7]))
        b = C.ramp(t, ch.at(6, "コ"))
        C.line(im, [(ox, oy), (C.lerp(ox, 1360, b), C.lerp(oy, 690, b))], C.UP, 12, b)
        C.text(im, (1400, 690), "箱根", 150, C.UP, "black", "lm", b)
        C.text(im, (110, 200), "コースの候補 (位置は模式図)", 64, C.INK, "black", "lm")
        C.text(im, (110, 845), "日光なら、いまの5区は無い", 88, C.INK, "black", "lm", C.ramp(t, L[7]))
        return im
    if t < L[9] - 0.1:
        C.photo(im, "Old_Hakone_postcard.jpg", (t - L[8]) / (L[9] - L[8]))
        C.rect(im, (60, 150, 1080, 640), C.PANEL, 0.94, 12)
        C.text(im, (110, 185), "第1回大会", 72, C.INK, "black", "la")
        C.text(im, (110, 295), "1920年2月14日 午後1時", 80, C.INK, "black", "la")
        C.runs(im, (110, 580), [("4", 180, C.INK, "black"), ("つの学校がスタート", 80, C.INK, "black")], "l", C.ramp(t, ch.at(8, "ヨッ")))
        C.caption(im, C.W - 60, 40, "元箱根 (古い絵はがき)", 56, 1, "r")
        return im
    u = (t - L[9]) / (ch.total - L[9])
    if t < L[11] - 0.1:
        im = night(im, t, ch, L)
        return im
    C.photo(im, "Hakone_Kosui_MET_DP122184.jpg", (t - L[11]) / (ch.total - L[11]))
    C.rect(im, (60, 160, 1130, 470), C.PANEL, 0.94, 12)
    C.text(im, (110, 205), "はじめての大会から、", 80, C.INK, "black", "la")
    C.text(im, (110, 320), "特別な区間だった", 100, C.INK, "black", "la")
    C.caption(im, C.W - 60, 40, "歌川広重が描いた箱根", 56, 1, "r")
    return im


ROAD = (330, 130, 1590, 1000)


def train(im, x, y, a, t):
    """汽車の窓。3 つの席の影。"""
    C.rect(im, (x, y, x + 800, y + 400), C.INK, a, 24)
    for i in range(3):
        wx = x + 40 + i * 250
        C.rect(im, (wx, y + 50, wx + 220, y + 250), (222, 226, 226), a, 10)
        C.disc(im, wx + 110, y + 140, 40, C.MUTED, a)
        C.rect(im, (wx + 50, y + 190, wx + 170, y + 250), C.MUTED, a, 20)
    for i in range(4):
        C.disc(im, x + 110 + i * 194, y + 410, 46, C.MUTED, a, C.INK)
    C.line(im, [(x - 60, y + 462), (x + 860, y + 462)], C.INK, 6, a)


def night(im, t, ch, L):
    """日暮れの雪道とたいまつ。"""
    C.rect(im, (0, 0, C.W, C.H), C.DARK)
    C.poly(im, [(0, 900), (0, 820), (1920, 420), (1920, 900)], (226, 230, 232))
    rng = np.random.default_rng(3)
    for sx, sy, v in rng.random((90, 3)):
        yy = (sy * 900 + t * (40 + 50 * v)) % 900
        C.rect(im, (sx * C.W, yy, sx * C.W + 5 + 4 * v, yy + 5 + 4 * v), C.WHITE, 0.75, 4)
    u = C.ease((t - L[9]) / (L[11] - L[9]))
    tq = C.picture("torch.png", h=330)
    for i, x in enumerate((420, 1120, 1640)):
        a = C.ramp(t, ch.at(10, "ジモト") + i * 0.35)
        gy = 820 - 400 * x / 1920
        C.stamp_picture(im, tq, x - tq.width / 2, gy - 318, a)
    r = C.picture("runner.png", h=280)
    x = 160 + 1160 * u
    C.stamp_picture(im, r, x - r.width / 2, 850 - 400 * x / 1920 - 250)
    C.text(im, (90, 110), "5区に着くころ、日が暮れていた", 96, C.WHITE, "serif", "la", C.win(t, L[9], L[10]))
    C.text(im, (90, 110), "たいまつで照らす、雪の悪路", 96, C.WHITE, "serif", "la", C.ramp(t, L[10] + 0.4))
    return im


_ch = C.Chapter(HERE)
CUT = [_ch.at(i) - 0.1 for i in (1, 4, 5, 8, 9, 11)]


def credit(t):
    """場面ごとの出典。"""
    n = sum(t >= c for c in CUT)
    okao = "岡尾惠市「陸上競技のルーツをさぐる22」(筑波大学陸上競技部OB・OG会のサイト)"
    site = "箱根駅伝公式サイト「箱根駅伝とは」"
    return [["絵はがき：From The New York Public Library / Wikimedia Commons (PD)"],
            ["創設の話：" + okao, site, C.CR_ILLUST],
            ["異説：Wikipedia「東京箱根間往復大学駅伝競走」"],
            ["コースの案：" + okao],
            ["絵はがき：作者不明 / Wikimedia Commons (PD)", "第1回大会：" + site],
            ["第1回大会の様子：" + site, C.CR_ILLUST],
            ["歌川広重「東海道五十三次之内 箱根 湖水図」：メトロポリタン美術館 (CC0)"]][n]


if __name__ == "__main__":
    C.run(HERE, frame, credit)
