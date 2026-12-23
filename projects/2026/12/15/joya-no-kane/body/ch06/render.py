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
    grid = Points([1010 + (i % 41) * 20 for i in range(1066)], [240 + (i // 41) * 22 for i in range(1066)])

    def where(c, t):
        c.bg(kyushu)
        c.shade("l", 800, 0.95)
        t1, t2, t3 = ch.at(1, "鹿児島県"), ch.at(2, "48.4"), ch.at(2, "1038")
        x, y = vq.p(31.55, 130.6)
        c.circle(x, y, 205, WHITE, ramp(t, t1), 5)
        c.tag(x, y - 235, "鹿児島県", 38, WHITE, WHITE, ramp(t, t1))
        c.heading("寺が極端に少ない県", 90, 64, 66)
        c.text(94, 190, "1km以内に寺がある人の割合", 36, SILVER, alpha=ramp(t, t2 - 0.4))
        c.number(88, 374, "48.4", "%", 160, WHITE, ramp(t, t2))
        c.text(560, 340, "全国46位", 44, SILVER, "bold", "ls", ramp(t, t2))
        c.text(94, 440, "最寄りの寺までの距離（中央値）", 36, SILVER, alpha=ramp(t, t3 - 0.4))
        for i, (n, v, tt, col) in enumerate((("鹿児島県", 1038, t3, WHITE), ("全国", 494, ch.at(2, "全国の中央値"), SILVER))):
            yy = 510 + i * 90
            c.text(250, yy + 32, n, 36, WHITE, "bold", "rm", ramp(t, tt))
            c.hbar(270, yy, 340, 64, v / 1038, TEMPLE if not i else SILVER, grow(t, tt), track=t > tt)
            c.text(630, yy + 32, f"{v:,}m", 44, WHITE, "black", "lm", ramp(t, tt))
        c.legend(LEGEND_DIST, 90, 710, 24)

    def why(c, t):
        c.bg(bg)
        c.illust("job_obousan", 460, 820, 520)
        c.text(1220, 330, "鹿児島県に、", 84, WHITE, "serif", "mm", 1, 6)
        c.text(1220, 450, "なぜ寺が少ない？", 104, WHITE, "serif", "mm", 1, 6)
        if t > ch.cut(4):
            c.bg(bg)
            c.photo("haibutsu_bell", t, ch.cut(4), ch.cut(5) - ch.cut(4), box=(90, 110, 1070, 776), dark=0.95)
            c.tag(90, 830, "明治の廃仏毀釈で、寺の鐘を壊す人たちの絵（1907年）", 28, anchor="l")
            c.text(1140, 300, "およそ150年前、", 72, WHITE, "serif", "la", 1, 6)
            c.text(1140, 410, "明治の初めに", 72, WHITE, "serif", "la", ramp(t, ch.at(4, "明治初め")), 6)
            c.text(1140, 520, "起きた出来事", 72, WHITE, "serif", "la", ramp(t, ch.at(4, "出来事")), 6)

    def haibutsu(c, t):
        c.photo("haibutsu_burn", t, ch.cut(5), ch.cut(7) - ch.cut(5), zoom=(1.0, 1.08), dark=0.42)
        t1, t2, t3, t4 = ch.at(5, "1868年"), ch.at(5, "明治2年"), ch.at(5, "廃仏毀釈"), ch.at(6)
        c.heading("廃仏毀釈（はいぶつきしゃく）", 90, 64, 72, ramp(t, t3))
        c.text(94, 172, "寺や仏像を壊し、仏教を退けた動き", 38, SILVER, alpha=ramp(t, t3 + 0.3), stroke=4)
        c.line([(240, 470), (1680, 470)], SILVER, 6)
        for x, a1, a2, tt, col in ((380, "1868年", "寺の廃合が始まる", t1, WHITE), (960, "1869年（明治2年）", "島津家が神道へ改宗", t2, WHITE),
                                   (1540, "同じ年の11月まで", "藩内のすべての寺が廃止", t4, RED_HI)):
            a = ramp(t, tt)
            c.circle(x, 470, 18, col, a)
            c.text(x, 400, a1, 46, col, "black", "mm", a, 5)
            c.text(x, 545, a2, 44, WHITE, "bold", "mm", a, 5)
        c.text(960, 720, "藩内の寺が、すべてなくなった", 80, WHITE, "serif", "mm", ramp(t, ch.at(6, "すべての寺")), 7)
        c.tag(90, 850, "廃仏毀釈を描いた明治6〜7年の本の挿絵（場所は鹿児島とは限らない）", 28, anchor="l")

    def ban(c, t):
        c.bg(bg)
        c.heading("江戸時代の薩摩藩", 90, 70, 66)
        c.illust("job_obousan", 500, 800, 470)
        a = ramp(t, ch.at(7, "浄土真宗"))
        c.text(1220, 380, "浄土真宗を禁止", 100, WHITE, "serif", "mm", a, 6)
        c.text(1220, 540, "当時の呼び名は、一向宗", 50, SILVER, "bold", "mm", ramp(t, ch.at(7, "一向宗")))

    def lost(c, t):
        c.bg(bg)
        t1, t2, t3 = ch.at(8, "1066"), ch.at(8, "2964"), ch.at(10, "478")
        now = t > ch.at(9) - 0.1
        c.heading("失われた寺と、いまの寺", 90, 60, 66)
        n = 1066 * grow(t, t1 - 0.3, 2.0)
        c.dots(grid, 8, None, TEMPLE)
        c.dots(grid, 8, n, mix(BG, RED, 0.75))
        c.text(94, 200, "廃仏毀釈で失われた寺", 38, SILVER, alpha=ramp(t, t1 - 0.3))
        c.number(88, 384, f"{int(n):,}", "寺", 160, RED_HI, ramp(t, t1 - 0.3))
        c.text(94, 448, "僧侶をやめて、一般の暮らしに戻った人", 38, SILVER, alpha=ramp(t, t2))
        c.number(88, 606, "2,964", "人", 130, WHITE, ramp(t, t2))
        if now:
            c.dots(grid, 8, 478 * grow(t, t3 - 0.4, 1.4), TEMPLE)
            c.text(94, 670, "令和6年度の鹿児島県の寺", 38, SILVER, alpha=ramp(t, t3 - 0.3))
            c.number(88, 836, "478", "か寺", 140, TEMPLE, ramp(t, t3 - 0.2))
        c.note("点 1 つが寺 1 つ。青はある寺、赤は失われた寺。点の並びに位置の意味はない。", 1010, 866)

    def share(c, t):
        c.bg(bg)
        c.heading("全国に占める鹿児島県の割合", 90, 70, 66)
        for i, (n, v, tt, col) in enumerate((("人口", 1.3, ch.at(11, "1.3"), SILVER), ("寺の数", 0.6, ch.at(11, "0.6"), TEMPLE))):
            y = 290 + i * 250
            c.text(400, y + 70, n, 72, WHITE, "serif", "rm")
            c.hbar(450, y, 1000, 140, v / 1.5, col, grow(t, tt))
            c.text(1490, y + 70, f"{v}%", 110, WHITE, "black", "lm", ramp(t, tt))

    def twist(c, t):
        c.bg(kyushu)
        c.shade("l", 1000, 0.95)
        c.heading("距離だけなら、", 90, 150, 76)
        c.heading("除夜の鐘から遠い県", 90, 260, 76)
        t1 = ch.at(12, "音の条件")
        c.rect(90, 480, 830, 720, PANEL, ramp(t, t1), 16, BELL, 4)
        c.text(460, 550, "音の条件を加えると", 50, BELL, "bold", "mm", ramp(t, t1))
        c.text(460, 640, "思わぬ逆転が起きる", 66, WHITE, "serif", "mm", ramp(t, ch.at(12, "思わぬ")))

    return [(0, where, CREDIT_MAP), (ch.cut(3), why, f"{CREDIT_IRA}  |  {photo_credit('haibutsu_bell')}"), (ch.cut(5), haibutsu, f"{REIMEI}  |  {photo_credit('haibutsu_burn')}"),
            (ch.cut(7), ban, f"{REIMEI}  |  {CREDIT_IRA}"), (ch.cut(8), lost, f"{ROUDOU}  |  {BUNKA}"),
            (ch.cut(11), share, f"{BUNKA}  |  人口: 令和2年国勢調査（総務省統計局）"), (ch.cut(12), twist, CREDIT_MAP)]


if __name__ == "__main__":
    run(6, build)
