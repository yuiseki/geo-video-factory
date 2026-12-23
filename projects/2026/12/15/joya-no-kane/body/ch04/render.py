"""距離だけで測った最初の答え。"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import *  # noqa: E402,F403

CALC = f"{CREDIT_GSI}  |  {CREDIT_POP}"
CHION = "108の意味: 浄土宗総本山 知恩院「除夜の鐘」"
SHIMADA = "普及の時期: 島田裕巳「NHKが大復活させた「大晦日のしきたり」の正体」（プレジデントオンライン）"


def build(ch):
    bg = paper_bg()
    P = stats()["pref"]
    cdf = stats()["cdf"]
    vj = japan_view(1230)
    jp = base_map(vj, "low")

    def rule(c, t):
        c.bg(bg)
        c.heading("まず、いちばん近い寺までの距離だけで測る", 80, 36, 76)
        c.illust("kotatsu_couple", 380, 690, 340)
        c.illust("joyanokane", 1540, 690, 340)
        u = grow(t, ch.at(0, "いちばん近い"), 1.4)
        if u > 0:
            c.line([(630, 540), (630 + 660 * u, 540)], TEMPLE, 12)
        c.text(960, 460, "直線距離", 110, TEMPLE, "bold", "mm", ramp(t, ch.at(0, "直線距離")), 4)
        c.text(960, 850, "夜の騒音と建物は、まだ考えない", 72, WHITE, "bold", "mm", ramp(t, ch.at(0) + 0.6))

    def curve(c, t):
        c.bg(bg)
        c.heading("寺までの距離と、人の割合", 80, 36, 76)
        x0, x1, y0, y1 = 240, 1780, 170, 800
        px, py = (lambda m: x0 + (x1 - x0) * m / 2000), (lambda s: y1 - (y1 - y0) * s)
        for s in (0.5, 1.0):
            c.line([(x0, py(s)), (x1, py(s))], CARD, 2)
            c.text(x0 - 18, py(s), f"{int(s * 100)}%", 60, SILVER, "bold", "rm")
        for k in range(0, 2001, 500):
            c.text(px(k), y1 + 54, f"{k:,}m" if k else "0", 60, SILVER, "bold", "mm")
        c.line([(x0, y0), (x0, y1), (x1, y1)], LINE, 3)
        t2, t3 = ch.at(1, "494"), ch.at(2, "日本人の9割")
        if t < t2:
            c.text(1330, 430, "日本人のちょうど真ん中の人は", 60, SILVER, "bold", "mm")
            c.text(1330, 515, "寺まで", 72, WHITE, "bold", "mm")
            c.number(1330, 740, "？", "m", 220, MUTED, 1, "m")
        u = ease((t - ch.cut(1) + 0.5) / 4.2) * 0.62 + ease((t - t3) / 1.6) * 0.38
        pts = [(px(m), py(s)) for m, s in cdf if m <= 2000 * u]
        if len(pts) > 1:
            c.line(pts, TEMPLE, 9)
        for m, s, tt, lab, v, dy in ((494, 0.5, t2, "半分の人が", "494", 0), (1256, 0.9, t3 + 1.0, "9割の人が", "1,256", 0)):
            a = ramp(t, tt)
            c.line([(px(m), py(s)), (px(m), y1)], WHITE, 3, a)
            c.circle(px(m), py(s), 17 * max(0.01, pop(t, tt)), WHITE)
            c.text(px(m) + 34, py(s) + 62, lab, 64, SILVER, "bold", "lm", a, 4)
            c.number(px(m) + 28, py(s) + 230, v, "m", 170, WHITE, a)
        c.text(px(494) + 34, 764, "歩いて6〜7分", 60, WHITE, "bold", "lm", ramp(t, ch.at(2, "6分か7分")), 4)

    def people(c, t):
        c.bg(bg)
        c.heading("日本人を100人とすると", 80, 36, 76)
        t1, t2, t3, t4 = ch.at(3), ch.at(4), ch.at(5), ch.at(5, "裏を返すと")
        if t < t2 - 0.1:
            n, km, pop_, pct, tt = 51, "500m以内", ("6390万", "人"), "50.7", t1
        elif t < t3 - 0.1 or t >= t4 - 0.1:
            n, km, pop_, pct, tt = 83, "1km以内", ("1億521万", "人"), "83.4", t2
        else:
            n, km, pop_, pct, tt = 97, "2km以内", ("1億2211万", "人"), "96.8", t3
        base = 0 if tt == t1 else 51 if tt == t2 else 83
        on = n if t >= t4 else base + (n - base) * grow(t, tt, 1.2)
        for i in range(100):
            col = TEMPLE if i < on else (RED_HI if t >= t4 else SILENT_LO)
            c.person(120 + (i % 10) * 68, 210 + (i // 10) * 72, 28, col)
        bad = t >= t4
        a = ramp(t, t4) if bad else 1
        c.text(850, 210, "1km以内に寺がない人" if bad else f"寺から{km}に住む人", 84, WHITE, "bold", "lm", a)
        c.number(836, 560, "16.6" if bad else pct, "%", 320, RED_HI if bad else TEMPLE, a, unit_size=130)
        v, unit = ("2094万", "人") if bad else pop_
        c.number(846, 790, v, unit, 170, WHITE, a)

    def rank(c, t):
        c.bg(bg)
        c.heading("1km以内に寺がある人の割合", 80, 36, 76)
        rows = [("27", ch.at(6, "大阪府")), ("26", ch.at(6, "京都府")), ("25", ch.at(7, "滋賀県")), ("29", ch.at(7, "奈良県")),
                ("19", ch.at(7, "山梨県")), ("13", ch.at(8, "東京都"))]
        c.ranks(t, [(f"{i + 1}位", P[k]["name"], P[k]["w1000"], f"{P[k]['w1000'] * 100:.1f}", "%", tt, WHITE if k == "13" else TEMPLE)
                    for i, (k, tt) in enumerate(rows)], y=140, pitch=128)

    def b108(c, t):
        c.bg(bg)
        t1, t2 = ch.at(9, "108回"), ch.at(9, "煩悩")
        c.illust("joyanokane_obousan", 450, 790, 560)
        n = int(108 * grow(t, t1 - 0.3, 3.0))
        for i in range(108):
            c.circle(930 + (i % 12) * 78, 440 + (i // 12) * 54, 17, INDOOR if i < n else CARD)
        c.number(900, 340, str(n), "回", 300, WHITE, ramp(t, t1 - 0.3), unit_size=100)
        c.text(1860, 210, "煩悩の数", 72, WHITE, "serif", "rs", ramp(t, t2), 5)

    def yearend(c, t):
        c.photo("joya_kumagaya", t, ch.cut(10), ch.cut(11) - ch.cut(10), focus=(0.55, 0.62), zoom=(1.0, 1.07), dark=0.9)
        c.shade("t", 380, 0.85)
        c.text(90, 60, "除夜の鐘は、昔からの習慣？", 120, WHITE, "serif", "la", 1, 6)
        c.tag(90, 858, "2023年の大みそか、埼玉県熊谷市の寺", 56, anchor="l")

    def radio(c, t):
        c.bg(jp)
        t1, t2, t3 = ch.at(11, "昭和"), ch.at(11, "NHK"), ch.at(12, "ラジオ")
        x, y = vj.p(35.7, 139.7)
        c.ripple(x, y, t - t3, 900, BELL, 5, 4.0, 0.9 * ramp(t, t3), 5)
        c.shade("l", 1000, 0.95)
        c.illust("radio", 280, 850, 240, ramp(t, t2))
        c.illust("radio_happy_man", 640, 850, 240, ramp(t, t3))
        c.heading("除夜の鐘が全国に広まったのは", 90, 40, 64)
        c.text(90, 130, "昭和に入ってから", 110, INDOOR, "serif", "la", ramp(t, t1), 6)
        if t < t1:
            c.text(90, 130, "いつから？", 110, MUTED, "serif", "la", 1, 6)
        c.text(94, 310, "きっかけは、NHKのラジオ放送", 64, WHITE, alpha=ramp(t, t2), stroke=4)
        c.text(94, 410, "宗教学者 島田裕巳さんの説", 56, SILVER, alpha=ramp(t, ch.at(11)), stroke=4)

    return [(0, rule, f"{CALC}  |  {CREDIT_IRA}"), (ch.cut(1), curve, CALC), (ch.cut(3), people, CALC), (ch.cut(6), rank, CREDIT_MAP),
            (ch.cut(9), b108, f"{CHION}  |  {CREDIT_IRA}"), (ch.cut(10), yearend, photo_credit("joya_kumagaya")),
            (ch.cut(11), radio, f"{SHIMADA}  |  {CREDIT_IRA}  |  {CREDIT_ADMIN}")]


if __name__ == "__main__":
    run(4, build)
