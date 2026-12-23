"""江戸の「聞こえる範囲」と、現代の違和感。"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import *  # noqa: E402,F403

CHUO = "石町時の鐘: 東京都中央区「銅鐘 石町時の鐘」"


def towns(cx, cy, step=30):
    """410 の町を、鐘に近い順に並べた升目 (町の数だけが正しく、並びは模式)。"""
    pts = [(cx + i * step, cy + j * step) for i in range(-20, 21) for j in range(-13, 14)]
    pts = [p for p in pts if math.hypot(p[0] - cx, p[1] - cy) > 74]
    return sorted(pts, key=lambda p: math.hypot((p[0] - cx) / 1.35, p[1] - cy))[:410]


def build(ch):
    bg = paper_bg()
    TOWNS = towns(1230, 450)
    v23 = MapView(35.69, 139.72, 62, cx=1130)
    plain = base_map(v23)
    pts = temple_points(v23, order="north")
    vk = MapView(35.70, 139.66, 150, cx=1080)
    kanto = sound_map(vk)

    def edo(c, t):
        c.photo("nihonbashi_snow", t, 0, ch.cut(1), focus=(0.5, 0.62), zoom=(1.0, 1.06), dark=0.72)
        c.shade("t", 430, 0.85)
        c.text(90, 90, "江戸の町では、", 64, WHITE, "serif", "la", ramp(t, 0.3), 5)
        c.text(90, 180, "鐘の音の届く範囲が", 92, WHITE, "serif", "la", ramp(t, ch.at(0, "鐘の音")), 6)
        c.text(90, 300, "街の区切りだった", 92, INDOOR, "serif", "la", ramp(t, ch.at(0, "街の区切り")), 6)

    def fee(c, t):
        c.bg(bg)
        t1 = ch.at(2, "音が届く")
        n = int(410 * grow(t, t1, 2.6))
        for i, (x, y) in enumerate(TOWNS):
            c.rect(x - 11, y - 11, x + 11, y + 11, BELL if i < n else CARD, 1)
        c.bell(1230, 512, 118, INDOOR)
        c.heading("石町時の鐘", 90, 150, 88, ramp(t, ch.at(1, "石町時の鐘")))
        c.text(94, 268, "（こくちょう ときのかね）", 32, SILVER, alpha=ramp(t, ch.at(1, "石町時の鐘")))
        c.text(94, 330, "いまの日本橋本町と日本橋室町のあたりにあった", 32, SILVER, alpha=ramp(t, ch.at(1, "日本橋")))
        c.text(94, 378, "江戸の町に時刻を知らせる鐘", 32, SILVER, alpha=ramp(t, ch.at(1, "江戸の町")))
        if t > t1:
            c.text(94, 520, "鐘の音が届く町の数", 38, WHITE, alpha=ramp(t, t1))
            c.number(90, 714, str(n), "町", 170, BELL)
            c.text(94, 750, "この町から、鐘の維持費を集めた", 34, SILVER, alpha=ramp(t, t1 + 0.5))
        c.note("四角 1 つが 1 つの町。町の数は記録のとおり、並びは模式。", 1230, 880, anchor="ms")

    def pay(c, t):
        c.bg(bg)
        c.heading("音の届く範囲が、お金を払う範囲", 90, 70, 66)
        c.illust("edojidai_man", 300, 700, 330)
        c.illust("edojidai_woman", 640, 700, 330)
        c.text(470, 790, "自分の家を持つ町人", 40, WHITE, "bold", "mm")
        t1 = ch.at(3, "毎月4文")
        for i in range(4):
            u = grow(t, t1 + 0.18 * i, 0.9)
            if u > 0:
                x = 950 + i * 76 * u + 20 * u
                c.circle(x, 470, 31, SILVER)
                c.rect(x - 9, 461, x + 9, 479, BG)
        c.text(1085, 590, "1軒につき 毎月4文", 46, WHITE, "bold", "mm", ramp(t, t1))
        c.text(1085, 652, "鐘撞銭（かねつきせん）", 32, SILVER, "bold", "mm", ramp(t, t1 + 0.4))
        c.line([(960, 540), (1230, 540)], SILVER, 4, ramp(t, t1))
        c.poly([(1230, 526), (1258, 540), (1230, 554)], SILVER, ramp(t, t1))
        t2 = ch.at(3, "音の届く範囲")
        c.ripple(1560, 480, t - t2, 250, alpha=0.8 * ramp(t, t2))
        c.bell(1560, 620, 270, INDOOR)

    def size(c, t):
        c.bg(bg)
        c.heading("いま残っている 石町時の鐘", 90, 70, 66)
        c.text(94, 166, "日本橋の十思公園に保存されている", 32, SILVER)
        t0, t1, t2 = ch.at(4, "1711年"), ch.at(4, "高さ"), ch.at(4, "口径")
        c.text(94, 330, "1711年", 130, WHITE, "black", "la", ramp(t, t0))
        c.text(98, 490, "宝永8年に造り直された", 40, SILVER, alpha=ramp(t, t0 + 0.4))
        bx, by, h = 1240, 850, 620
        c.bell(bx, by, h, SILVER)
        a = ramp(t, t1)
        c.line([(930, by), (930, by - h)], WHITE, 4, a)
        c.line([(910, by), (950, by)], WHITE, 4, a)
        c.line([(910, by - h), (950, by - h)], WHITE, 4, a)
        c.text(905, by - h / 2, "高さ 約1.7m", 48, WHITE, "bold", "rm", a)
        a = ramp(t, t2)
        r = 0.31 * h
        c.line([(bx - r, by + 26), (bx + r, by + 26)], WHITE, 4, a)
        c.text(bx + r + 40, by - 20, "口径 約93cm", 48, WHITE, "bold", "lm", a)
        c.note("鐘の形は模式。", 1840, 896, anchor="rs")

    def clock(c, t):
        c.photo("nihonbashi_snow", t, ch.cut(5), ch.cut(6) - ch.cut(5), focus=(0.55, 0.42), to=(0.75, 0.42), zoom=(1.7, 1.75), dark=0.8)
        c.shade("t", 330, 0.85)
        c.ripple(960, 1000, t, 1050, INDOOR, 3, 4.0, 0.55, 5)
        c.text(90, 90, "江戸の人たちは、鐘の音で時刻を知った", 68, WHITE, "serif", "la", ramp(t, ch.at(5) + 0.2), 6)

    def now(c, t):
        c.bg(bg)
        c.illust("toshikoshi_soba_family", 960, 840, 560)
        c.text(960, 140, "では、現代の大みそかは？", 84, WHITE, "serif", "mm", 1, 5)

    def tokyo(c, t):
        t1 = ch.at(7, "歩いて数分")
        if t < t1 - 0.2:
            c.photo("bell_tokyo", t, ch.cut(7), t1 - ch.cut(7), zoom=(1.0, 1.05), dark=0.85)
            c.shade("t", 300, 0.8)
            c.text(90, 80, "東京にも、寺はたくさん残っている", 70, WHITE, "serif", "la", 1, 6)
            c.tag(90, 850, "東京都武蔵野市 安養寺の鐘楼", 30, anchor="l")
            return
        c.bg(plain)
        c.dots(pts, 2.4, len(pts.x) * grow(t, t1 - 0.2, 1.8), TEMPLE)
        c.shade("l", 760, 0.92)
        c.heading("東京の寺", 90, 130, 92)
        c.text(94, 260, "青い点の 1 つずつが、寺", 40, TEMPLE)
        c.text(94, 330, "歩いて数分の所に寺がある", 38, WHITE, alpha=ramp(t, t1))
        c.text(94, 384, "住宅地も珍しくない", 38, WHITE, alpha=ramp(t, t1))

    def dark(c, t):
        c.bg(kanto)
        c.shade("l", 760, 0.92)
        c.heading("東京の街に、", 90, 130, 84)
        c.heading("鐘の届かない場所", 90, 240, 84, ramp(t, ch.at(8, "鐘の届かない")), RED_HI)
        x, y = vk.p(35.69, 139.72)
        t1 = ch.at(8, "東京の街")
        c.circle(x, y, 200 * max(0.01, pop(t, t1)), RED, 1, 7)
        c.tag(x, y - 248, "東京23区のあたり", 36, alpha=ramp(t, t1 + 0.3))
        c.legend(LEGEND_SOUND, 90, 560)
        c.note("計算の条件は、このあと説明する。", 90, 780)

    def plan(c, t):
        c.bg(bg)
        c.heading("この動画で確かめること", 90, 70, 66)
        a = [ch.at(9, "6万6千"), ch.at(9, "1億2600万人"), ch.at(9, "音の広がり")]
        c.text(400, 330, "寺の位置", 40, TEMPLE, "bold", "mm", ramp(t, a[0]))
        c.number(400, 480, "6万6千", "か寺", 100, WHITE, ramp(t, a[0]), "m")
        c.text(1010, 330, "日本人の住む場所", 40, SILVER, "bold", "mm", ramp(t, a[1]))
        c.number(1010, 480, "1億2600", "万人", 100, WHITE, ramp(t, a[1]), "m", 44)
        c.text(1580, 330, "音の広がり", 40, BELL, "bold", "mm", ramp(t, a[2]))
        c.ripple(1580, 455, t - a[2], 150, alpha=ramp(t, a[2]), width=5)
        c.bell(1580, 500, 100, INDOOR, ramp(t, a[2]))
        for x, k in ((705, 1), (1345, 2)):
            c.text(x, 450, "＋", 80, SILVER, "bold", "mm", ramp(t, a[k]))
        t3 = ch.at(9, "本当に届く")
        c.rect(300, 640, 1620, 810, BELL, ramp(t, t3), 16)
        c.text(960, 725, "除夜の鐘が、本当に届く範囲", 78, WHITE, "serif", "mm", ramp(t, t3))

    return [(0, edo, photo_credit("nihonbashi_snow")),
            (ch.cut(1), fee, CHUO), (ch.cut(3), pay, f"{CHUO}  |  {CREDIT_IRA}"), (ch.cut(4), size, CHUO),
            (ch.cut(5), clock, photo_credit("nihonbashi_snow")), (ch.cut(6), now, CREDIT_IRA),
            (ch.cut(7), tokyo, f"{photo_credit('bell_tokyo')}  |  {CREDIT_GSI}  |  {CREDIT_ADMIN}"),
            (ch.cut(8), dark, CREDIT_MAP), (ch.cut(9), plan, CREDIT_MAP)]


if __name__ == "__main__":
    run(1, build)
