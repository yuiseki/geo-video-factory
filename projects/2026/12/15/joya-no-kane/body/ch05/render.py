"""寺がひしめく、いちばん多い所。"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import *  # noqa: E402,F403

CHION = "知恩院の大鐘: 浄土宗総本山 知恩院「除夜の鐘」"
CALC = f"{CREDIT_GSI}  |  {CREDIT_POP}"
SANJO = (35.0052, 135.7766)


def build(ch):
    bg = paper_bg()
    CX = 1400
    vk = MapView(*SANJO, 5.4, cx=CX, cy=465)
    kyoto = base_map(vk)
    around = temple_points(vk)
    inside = temple_points(vk, within=(*SANJO, 1.0))
    R = vk.px_per_km
    vj = japan_view(1230)
    jp = base_map(vj, "low")
    north = temple_points(vj, order="north")

    def crowd(c, t):
        c.bg(jp)
        c.dots(north, 1.0, None, TEMPLE, 0.75)
        c.shade("l", 1000, 0.95)
        c.heading("半径1kmの中に、", 90, 190, 104)
        c.heading("寺がいちばん", 90, 340, 104)
        c.heading("多い場所は？", 90, 490, 104)

    def sanjo(c, t):
        c.bg(kyoto)
        c.dots(around, 5, None, mix(BG, TEMPLE, 0.55))
        t0 = ch.at(1, "京都市")
        t1, t2 = ch.at(2, "106"), ch.at(3, "108回")
        n = int(106 * grow(t, t1 - 0.8, 2.2))
        v = 1 - ease((t - ch.cut(1)) / (t0 - ch.cut(1)))      # 円を動かして探し、三条大橋の東で止める
        c.circle(CX + 330 * v * math.cos(9 * v), 465 + 260 * v * math.sin(9 * v), R, TEMPLE, 1, 6)
        c.dots(inside, 8, n, WHITE)
        if t > t2:
            for k in (0, 17, 38, 61, 84, 99):
                c.ripple(float(inside.x[k]), float(inside.y[k]), t + k * 0.31, 110, BELL, 2, 2.4, 0.8 * ramp(t, t2), 3)
        c.shade("l", 1050, 0.95)
        if t < t0:
            c.heading("半径1kmの円を動かし、", 90, 250, 84)
            c.heading("寺がいちばん多い", 90, 390, 100)
            c.heading("場所を探す", 90, 530, 100)
        c.heading("京都市", 90, 40, 88, ramp(t, t0))
        c.heading("三条大橋の東側", 90, 150, 88, ramp(t, ch.at(1, "三条大橋")))
        c.text(94, 290, "半径1kmの中にある寺", 64, SILVER, alpha=ramp(t, t1 - 0.8))
        if t > t1 - 0.8:
            c.number(86, 575, str(n), "か寺", 240, WHITE)
        t3 = ch.at(3, "1万1448")
        c.text(94, 620, "すべて108回ずつ撞くと", 64, SILVER, alpha=ramp(t, t2))
        if t > t3 - 0.5:
            c.number(88, 860, f"{int(11448 * grow(t, t3 - 0.5, 1.6)):,}", "回", 190, BELL)
        c.tag(CX, 465 + R + 40, "半径 1km", 56, WHITE, TEMPLE, ramp(t, t0))

    def ranks(c, t):
        c.bg(bg)
        c.heading("家から1km以内にある寺の数（平均）", 80, 36, 76)
        t5, t6 = ch.at(5), ch.at(6, "東京都港区")
        c.ranks(t, [("", n, v, f"{v:.1f}", "か寺", tt, col) for n, v, tt, col in
                    (("東京都港区", 27.4, t6, TEMPLE), ("大阪市中央区", 20.3, ch.at(7), TEMPLE), ("京都市", 18.0, ch.at(4, "京都市"), TEMPLE),
                     ("京都府", 12.1, ch.at(4), TEMPLE), ("全国", 4.2, ch.at(4, "全国平均"), SILVER))],
                y=150, pitch=134, name_x=480, bar=(510, 1230), full=30)
        if t5 - 0.1 < t < t6:
            c.text(960, 868, "京都と並んで多いのは、東京の都心", 84, WHITE, "serif", "mm", ramp(t, t5), 6)
        c.text(960, 868, "港区には、江戸時代からの寺町が残る", 72, WHITE, "bold", "mm", ramp(t, ch.at(6, "芝や高輪")) * (t < ch.at(7) - 0.1))

    def bell_photo(c, t):
        c.photo("chionin_1890", t, ch.cut(8), ch.cut(9) - ch.cut(8), focus=(0.5, 0.45), zoom=(1.0, 1.08), dark=0.92)
        c.shade("b", 480, 0.9)
        c.text(90, 740, "京都 東山 知恩院の大鐘", 120, WHITE, "serif", "la", 1, 6)

    def spec(c, t):
        c.bg(bg)
        c.heading("知恩院の大鐘", 80, 36, 88)
        ts = [ch.at(9, w) for w in ("1636年", "高さ", "口径", "重さ")]
        bx, by, h = 420, 820, 620
        c.bell(bx, by, h, SILVER)
        c.person(790, by - 80, 80, WHITE)
        c.text(790, by + 50, "身長1.7mの人", 56, SILVER, "bold", "mm")
        for i, (lab, v, u, pre) in enumerate((("完成", "1636", "年", ""), ("高さ", "3.3", "m", "約"), ("口径", "2.8", "m", "約"), ("重さ", "70", "トン", "約"))):
            y = 270 + i * 195
            c.text(1050, y, lab, 72, SILVER, "bold", "ls")
            c.quiz(t, ts[i], 1250, y, v, u, 180, pre=pre)

    def monks(c, t):
        c.photo("chionin_monks", t, ch.cut(10), ch.cut(11) - ch.cut(10), focus=(0.5, 0.86), zoom=(1.0, 1.08), dark=0.92)
        c.shade("b", 620, 0.94)
        c.text(90, 560, "知恩院の除夜の鐘を撞く僧侶", 84, WHITE, "serif", "la", 1, 5)
        t1, t2, t3 = ch.at(10, "親綱に"), ch.at(10, "子綱に"), ch.at(10, "17人")
        for i in range(17):
            c.person(130 + i * 66 + (110 if i else 0), 750, 32, INDOOR if i == 0 else SILVER, ramp(t, t1 if i == 0 else t2 + 0.05 * i))
        c.text(56, 850, "親綱1人", 60, INDOOR, "bold", "lm", ramp(t, t1), 4)
        c.text(800, 850, "子綱16人", 60, SILVER, "bold", "mm", ramp(t, t2), 4)
        c.number(1850, 860, "17", "人", 260, WHITE, ramp(t, t3), "r")

    def inscription(c, t):
        c.photo("chionin_1890", t, ch.cut(11), ch.total - ch.cut(11), focus=(0.5, 0.35), zoom=(1.5, 1.62), dark=0.38)
        c.heading("大鐘に刻まれている言葉", 80, 36, 84)
        t1, t2, t3, t4 = ch.at(11, "念仏"), ch.at(11, "鐘を造った職人"), ch.at(11, "鐘を造った由来"), ch.at(12, "「後の論難")
        for x, s, tt, on in ((330, "念仏", t1, True), (960, "造った職人の名前", t2, True), (1590, "造った由来", t3, False)):
            a = ramp(t, tt)
            c.rect(x - 300, 200, x + 300, 460, PANEL, a * 0.95, 16, INDOOR if on else LINE, 4 if on else 2)
            c.text(x, 290, s, 68, WHITE if on else SILVER, "bold", "mm", a)
            c.text(x, 390, "刻まれている" if on else "書かれていない", 60, INDOOR if on else SILVER, "bold", "mm", a)
        a = ramp(t, t4)
        c.text(960, 580, "「後の論難や災いを避けるための", 96, WHITE, "serif", "mm", a, 6)
        c.text(960, 710, "霊巌上人の配慮とされています」", 96, WHITE, "serif", "mm", a, 6)
        c.text(960, 840, "知恩院「除夜の鐘」から引用", 56, SILVER, "bold", "mm", a, 4)

    return [(0, crowd, CREDIT_GSI), (ch.cut(1), sanjo, CREDIT_MAP), (ch.cut(4), ranks, CALC), (ch.cut(8), bell_photo, photo_credit("chionin_1890")),
            (ch.cut(9), spec, CHION), (ch.cut(10), monks, f"{CHION}  |  {photo_credit('chionin_monks')}"),
            (ch.cut(11), inscription, f"{CHION}  |  {photo_credit('chionin_1890')}")]


if __name__ == "__main__":
    run(5, build)
