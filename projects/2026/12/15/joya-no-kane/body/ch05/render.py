"""寺がひしめく、いちばん多い所。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import *  # noqa: E402,F403

CHION = "知恩院の大鐘: 浄土宗総本山 知恩院「除夜の鐘」"
CALC = f"{CREDIT_GSI}  |  {CREDIT_POP}"
SANJO = (35.0052, 135.7766)


def build(ch):
    bg = paper_bg()
    vk = MapView(*SANJO, 5.4, cx=1300, cy=465)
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
        c.shade("l", 860, 0.94)
        c.heading("半径1kmの中に、", 90, 190, 76)
        c.heading("寺がいちばん多い場所は？", 90, 300, 76)

    def sanjo(c, t):
        c.bg(kyoto)
        c.dots(around, 5, None, mix(BG, TEMPLE, 0.55))
        t0 = ch.at(1, "京都市")
        t1, t2 = ch.at(2, "106"), ch.at(3, "108回")
        n = int(106 * grow(t, t1 - 0.8, 2.2))
        c.circle(1300, 465, R, TEMPLE, ramp(t, t0), 5)
        c.dots(inside, 7, n, WHITE)
        if t > t2:
            for k in (0, 17, 38, 61, 84, 99):
                c.ripple(float(inside.x[k]), float(inside.y[k]), t + k * 0.31, 110, BELL, 2, 2.4, 0.8 * ramp(t, t2), 3)
        c.shade("l", 860, 0.95)
        c.heading("京都市", 90, 70, 88, ramp(t, t0))
        c.heading("三条大橋の東側", 90, 180, 72, ramp(t, ch.at(1, "三条大橋")))
        c.text(94, 330, "半径1kmの円の中にある寺", 38, SILVER, alpha=ramp(t, t1 - 0.8))
        if t > t1 - 0.8:
            c.number(86, 542, str(n), "か寺", 190, WHITE)
        t3 = ch.at(3, "1万1448")
        c.text(94, 618, "すべての寺が 108回ずつ撞くと", 38, SILVER, alpha=ramp(t, t2))
        if t > t3 - 0.5:
            c.number(88, 784, f"{int(11448 * grow(t, t3 - 0.5, 1.6)):,}", "回", 130, BELL)
        c.tag(1300, 465 + R + 34 if R < 380 else 850, "半径 1km", 30, WHITE, TEMPLE, ramp(t, t0))

    def ranks(c, t):
        c.bg(bg)
        c.heading("家から1km以内にある寺の数（平均）", 90, 56, 60)
        rows = [("港区", "東京都", 27.4, ch.at(6, "東京都港区")), ("大阪市中央区", "大阪府", 20.3, ch.at(7)),
                ("京都市", "", 18.0, ch.at(4, "京都市")), ("京都府", "", 12.1, ch.at(4)), ("全国", "", 4.2, ch.at(4, "全国平均"))]
        for i, (n, p, v, tt) in enumerate(rows):
            y = 176 + i * 132
            a = ramp(t, tt)
            c.text(500, y + 48, n, 54, WHITE, "bold", "rm", a)
            c.hbar(540, y, 1000, 96, v / 30, SILVER if n == "全国" else TEMPLE, grow(t, tt), track=t > tt)
            c.text(1580, y + 48, f"{v}か寺", 58, WHITE, "black", "lm", a)
        t5 = ch.at(5)
        if t5 - 0.1 < t < ch.at(6, "東京都港区"):
            c.text(960, 300, "京都と並んで密集しているのは、東京の都心", 60, WHITE, "serif", "mm", ramp(t, t5), 6)
        c.tag(1300, 862, "江戸時代からの寺町が残る（芝、高輪など）", 34, WHITE, TEMPLE, ramp(t, ch.at(6, "芝や高輪")))

    def bell_photo(c, t):
        c.photo("chionin_1890", t, ch.cut(8), ch.cut(9) - ch.cut(8), focus=(0.5, 0.45), zoom=(1.0, 1.08), dark=0.92)
        c.shade("b", 420, 0.85)
        c.text(90, 740, "京都 東山 知恩院の大鐘", 84, WHITE, "serif", "la", 1, 6)

    def spec(c, t):
        c.bg(bg)
        c.heading("知恩院の大鐘", 90, 64, 72)
        ts = [ch.at(9, w) for w in ("1636年", "高さ", "口径", "重さ")]
        bx, by, h = 560, 850, 640
        c.bell(bx, by, h, SILVER)
        c.person(880, by - 82, 82, WHITE)
        c.text(880, by + 28, "身長1.7mの人", 28, MUTED, "bold", "mm")
        for i, (lab, v, u) in enumerate((("完成", "1636", "年（寛永13年）"), ("高さ", "約3.3", "m"), ("口径", "約2.8", "m"), ("重さ", "約70", "トン"))):
            y = 330 + i * 165
            a = ramp(t, ts[i])
            c.text(1040, y - 20, lab, 42, SILVER, "bold", "ls", a)
            c.number(1150, y, v, u, 130, WHITE, a)
        c.note("鐘の形は模式。人の大きさは鐘の高さに合わせた。", 1840, 896, anchor="rs")

    def monks(c, t):
        c.photo("chionin_monks", t, ch.cut(10), ch.cut(11) - ch.cut(10), focus=(0.5, 0.86), zoom=(1.0, 1.08), dark=0.92)
        c.shade("b", 470, 0.93)
        c.text(90, 640, "知恩院の除夜の鐘を撞く僧侶", 48, WHITE, "serif", "la", 1, 5)
        t1, t2, t3 = ch.at(10, "親綱に"), ch.at(10, "子綱に"), ch.at(10, "17人")
        n = 1 if t < t2 else 17
        for i in range(17):
            c.person(130 + i * 62 + (40 if i else 0), 790, 27, INDOOR if i == 0 else SILVER, ramp(t, t1 if i == 0 else t2 + 0.05 * i))
        c.text(130, 850, "親綱 1人", 32, INDOOR, "bold", "mm", ramp(t, t1), 4)
        c.text(720, 850, "子綱 16人", 32, SILVER, "bold", "mm", ramp(t, t2), 4)
        c.number(1840, 830, "17", "人", 170, WHITE, ramp(t, t3), "r")

    def inscription(c, t):
        c.photo("chionin_1890", t, ch.cut(11), ch.total - ch.cut(11), focus=(0.5, 0.35), zoom=(1.5, 1.62), dark=0.38)
        c.heading("大鐘に刻まれている言葉", 90, 70, 66)
        t1, t2, t3, t4 = ch.at(11, "念仏"), ch.at(11, "鐘を造った職人"), ch.at(11, "鐘を造った由来"), ch.at(12, "論難")
        for x, s, tt, on in ((400, "念仏", t1, True), (960, "造った職人の名前", t2, True), (1520, "造った由来", t3, False)):
            a = ramp(t, tt)
            c.rect(x - 250, 280, x + 250, 480, PANEL, a * 0.95, 16, INDOOR if on else LINE, 4 if on else 2)
            c.text(x, 350, s, 48, WHITE if on else MUTED, "bold", "mm", a)
            c.text(x, 425, "刻まれている" if on else "書かれていない", 36, INDOOR if on else MUTED, "bold", "mm", a)
        c.text(960, 640, "「後の論難や災いを避けるための霊巌上人の配慮とされています」", 50, WHITE, "serif", "mm", ramp(t, t4), 5)
        c.text(960, 740, "知恩院「除夜の鐘」から引用", 34, SILVER, "bold", "mm", ramp(t, t4 + 0.4), 4)

    return [(0, crowd, CREDIT_GSI), (ch.cut(1), sanjo, CREDIT_MAP), (ch.cut(4), ranks, CALC), (ch.cut(8), bell_photo, photo_credit("chionin_1890")),
            (ch.cut(9), spec, CHION), (ch.cut(10), monks, f"{CHION}  |  {photo_credit('chionin_monks')}"),
            (ch.cut(11), inscription, f"{CHION}  |  {photo_credit('chionin_1890')}")]


if __name__ == "__main__":
    run(5, build)
