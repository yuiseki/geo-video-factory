"""寺が消えた県、鹿児島。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import *  # noqa: E402,F403

REIMEI = "鹿児島県歴史・美術センター黎明館 調査研究報告 小水流一樹「鹿児島における廃仏毀釈の思想的原動力」"
ROUDOU = "廃寺と還俗の数: 鹿児島県労働委員会コラム「廃仏毀釈について」が引く、名越護『鹿児島藩の廃仏毀釈』"
BUNKA = "寺の数: 文化庁 宗教統計調査（令和6年度）"


def build(ch):
    bg = paper_bg()
    P = stats()["pref"]
    vq = MapView(31.9, 130.75, 520, cx=1290, cy=470)
    kyushu = dist_map(vq)
    grid = Points([1020 + (i % 41) * 20 for i in range(1066)], [160 + (i // 41) * 22 for i in range(1066)])

    def where(c, t):
        c.bg(kyushu)
        c.shade("l", 1000, 0.95)
        t1, t2, t3 = ch.at(1, "鹿児島県"), ch.at(2, "48.4"), ch.at(2, "1038")
        x, y = vq.p(31.55, 130.6)
        c.circle(x, y, 205, WHITE, ramp(t, t1), 6)
        c.tag(x, y - 256, "鹿児島県", 64, WHITE, WHITE, ramp(t, t1))
        c.heading("寺が極端に少ない県", 90, 40, 84)
        c.text(94, 170, "1km以内に寺がある人", 64, SILVER)
        c.quiz(t, t2, 86, 450, "48.4", "%", 240, unit_size=90)
        c.text(726, 400, "全国46位", 64, SILVER, "bold", "ls", ramp(t, t2))
        c.text(94, 520, "いちばん近い寺まで（中央値）", 60, SILVER)
        c.quiz(t, t3, 86, 760, "1,038", "m", 200)
        c.text(94, 810, "全国の中央値は 494m", 68, SILVER, alpha=ramp(t, ch.at(2, "全国の中央値")))
        c.legend(LEGEND_DIST, 1430, 600, DIST_TITLE)

    def why(c, t):
        c.bg(bg)
        c.illust("job_obousan", 440, 810, 520)
        c.text(1310, 330, "鹿児島県に、", 110, WHITE, "serif", "mm", 1, 6)
        c.text(1310, 500, "なぜ寺が少ない？", 128, WHITE, "serif", "mm", 1, 6)
        if t > ch.cut(4):
            c.bg(bg)
            c.photo("haibutsu_bell", t, ch.cut(4), ch.cut(5) - ch.cut(4), box=(80, 80, 1100, 773), dark=0.95)
            c.note("鐘を壊す人たちの絵（1907年）", 80, 840)
            c.text(1160, 200, "およそ150年前、", 92, WHITE, "serif", "la", 1, 6)
            c.text(1160, 350, "明治の初めに", 108, WHITE, "serif", "la", ramp(t, ch.at(4, "明治初め")), 6)
            c.text(1160, 510, "起きた出来事", 108, WHITE, "serif", "la", ramp(t, ch.at(4, "出来事")), 6)

    def haibutsu(c, t):
        c.photo("haibutsu_burn", t, ch.cut(5), ch.cut(7) - ch.cut(5), zoom=(1.0, 1.08), dark=0.36)
        t1, t2, t3, t4 = ch.at(5, "1868年"), ch.at(5, "明治2年"), ch.at(5, "廃仏毀釈"), ch.at(6)
        if t < t3:
            c.text(94, 60, "鹿児島県歴史・美術センター黎明館の研究報告", 72, WHITE, stroke=5)
        c.heading("廃仏毀釈", 90, 36, 120, ramp(t, t3))
        c.text(620, 110, "（はいぶつきしゃく）", 60, SILVER, "bold", "lm", ramp(t, t3), 4)
        c.text(94, 200, "寺や仏像を壊し、仏教を退けた動き", 68, WHITE, alpha=ramp(t, t3 + 0.3), stroke=5)
        c.line([(80, 500), (1840, 500)], SILVER, 6)
        for x, a1, a2, tt, col in ((330, "1868年", "寺の廃合が始まる", t1, WHITE), (960, "1869年", "島津家が神道へ改宗", t2, WHITE),
                                   (1590, "同じ年の11月", "すべての寺を廃止", t4, RED_HI)):
            a = ramp(t, tt)
            c.circle(x, 500, 22, col, a)
            c.text(x, 410, a1, 100 if x < 1500 else 88, col, "black", "mm", a, 6)
            c.text(x, 590, a2, 64, WHITE, "bold", "mm", a, 5)
        c.text(960, 720, "藩内の寺が、すべて廃止された", 104, WHITE, "serif", "mm", ramp(t, ch.at(6, "すべての寺")), 7)
        c.tag(960, 856, "明治6〜7年の本の挿絵（鹿児島とは限らない）", 56)

    def ban(c, t):
        c.bg(bg)
        c.heading("江戸時代の薩摩藩", 80, 40, 92)
        c.illust("job_obousan", 440, 820, 470)
        if t < ch.at(7, "一向宗"):
            c.text(1270, 380, "何を禁じた？", 136, MUTED, "serif", "mm", 1, 6)
        c.text(1270, 380, "浄土真宗を禁止", 136, WHITE, "serif", "mm", ramp(t, ch.at(7, "浄土真宗")), 6)
        c.text(1270, 560, "当時の呼び名は、一向宗", 80, SILVER, "bold", "mm", ramp(t, ch.at(7, "一向宗")))

    def lost(c, t):
        c.bg(bg)
        t1, t2, t3 = ch.at(8, "1066"), ch.at(8, "2964"), ch.at(10, "478")
        now = t > ch.at(9) - 0.1
        n = 1066 * grow(t, t1 - 0.3, 2.0)
        c.dots(grid, 8, None, TEMPLE)
        c.dots(grid, 8, n, mix(BG, RED, 0.75))
        c.text(94, 40, "失われた寺", 68, SILVER)
        c.quiz(t, t1 - 0.3, 86, 290, f"{int(n):,}", "寺", 190, RED_HI)
        c.text(94, 330, "僧侶をやめた人", 68, SILVER)
        c.quiz(t, t2, 86, 570, "2,964", "人", 190)
        if now:
            c.dots(grid, 8, 478 * grow(t, t3 - 0.4, 1.4), TEMPLE)
            c.text(94, 610, "いまの寺（令和6年度）", 68, SILVER)
            c.quiz(t, t3 - 0.2, 86, 860, "478", "か寺", 190, TEMPLE)
        c.text(1010, 80, "青: ある寺", 60, TEMPLE, "bold", "lm")
        c.text(1840, 80, "赤: 失われた寺", 60, RED_HI, "bold", "rm")
        c.note("点1つが寺1つ。並びに意味はない", 1010, 800)

    def share(c, t):
        c.bg(bg)
        c.heading("全国に占める鹿児島県の割合", 80, 40, 84)
        for i, (n, v, tt, col) in enumerate((("人口", 1.3, ch.at(11, "1.3"), SILVER), ("寺の数", 0.6, ch.at(11, "0.6"), TEMPLE))):
            y = 270 + i * 280
            c.text(400, y + 80, n, 92, WHITE, "serif", "rm")
            c.hbar(450, y, 860, 160, v / 1.5, col, grow(t, tt))
            c.quiz(t, tt, 1350, y + 165, str(v), "%", 230)

    def twist(c, t):
        c.bg(kyushu)
        c.shade("l", 1150, 0.95)
        c.heading("距離だけなら、", 90, 90, 100)
        c.heading("除夜の鐘から遠い県", 90, 230, 100)
        t1 = ch.at(12, "音の条件")
        c.rect(90, 450, 1030, 780, PANEL, ramp(t, t1), 16, BELL, 4)
        c.text(560, 540, "音の条件を加えると", 72, BELL, "bold", "mm", ramp(t, t1))
        c.text(560, 675, "思わぬ逆転が起きる", 96, WHITE, "serif", "mm", ramp(t, ch.at(12, "思わぬ")))

    return [(0, where, CREDIT_MAP), (ch.cut(3), why, f"{CREDIT_IRA}  |  {photo_credit('haibutsu_bell')}"), (ch.cut(5), haibutsu, f"{REIMEI}  |  {photo_credit('haibutsu_burn')}"),
            (ch.cut(7), ban, f"{REIMEI}  |  {CREDIT_IRA}"), (ch.cut(8), lost, f"{ROUDOU}  |  {BUNKA}"),
            (ch.cut(11), share, f"{BUNKA}  |  人口: 令和2年国勢調査（総務省統計局）"), (ch.cut(12), twist, CREDIT_MAP)]


if __name__ == "__main__":
    run(6, build)
