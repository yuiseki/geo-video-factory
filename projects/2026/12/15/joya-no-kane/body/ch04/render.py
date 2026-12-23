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
        c.heading("まず、いちばん近い寺までの距離だけで測る", 90, 70, 60)
        c.illust("kotatsu_couple", 420, 720, 330)
        c.illust("joyanokane", 1500, 720, 330)
        u = grow(t, ch.at(0, "いちばん近い"), 1.4)
        if u > 0:
            c.line([(660, 560), (660 + 590 * u, 560)], TEMPLE, 10)
        c.text(955, 510, "直線距離", 56, TEMPLE, "bold", "mm", ramp(t, ch.at(0, "直線距離")), 4)
        c.text(960, 820, "夜の騒音と建物は、まだ考えない", 44, SILVER, "bold", "mm", ramp(t, ch.at(0) + 0.6))

    def curve(c, t):
        c.bg(bg)
        c.heading("寺までの距離と、その中に住む人の割合", 90, 60, 58)
        x0, x1, y0, y1 = 240, 1700, 190, 800
        px, py = (lambda m: x0 + (x1 - x0) * m / 2000), (lambda s: y1 - (y1 - y0) * s)
        for s in (0.5, 1.0):
            c.line([(x0, py(s)), (x1, py(s))], CARD, 2)
            c.text(x0 - 18, py(s), f"{int(s * 100)}%", 32, MUTED, "bold", "rm")
        for k in range(0, 2001, 500):
            c.text(px(k), y1 + 36, f"{k:,}m" if k else "0", 32, MUTED, "bold", "mm")
        c.line([(x0, y0), (x0, y1), (x1, y1)], LINE, 3)
        t1, t2, t3 = ch.at(1, "中央値"), ch.at(1, "494"), ch.at(2, "日本人の9割")
        u = ease((t - ch.cut(1) - 0.3) / 4.2) * 0.62 + ease((t - t3) / 1.6) * 0.38
        pts = [(px(m), py(s)) for m, s in cdf if m <= 2000 * u]
        if len(pts) > 1:
            c.line(pts, TEMPLE, 9)
        for m, s, tt, lab, big in ((494, 0.5, t2, "半分の人が", "494m"), (1256, 0.9, t3 + 1.0, "9割の人が", "1,256m")):
            a = ramp(t, tt)
            c.line([(px(m), py(s)), (px(m), y1)], WHITE, 3, a)
            c.circle(px(m), py(s), 15 * max(0.01, pop(t, tt)), WHITE)
            c.text(px(m) + 34, py(s) + 74, lab, 38, SILVER, "bold", "lm", a, 4)
            c.text(px(m) + 30, py(s) + 146, big, 92, WHITE, "black", "lm", a, 5)
        c.tag(px(494) + 210, py(0.5) + 228, "歩いて6〜7分", 36, WHITE, LINE, ramp(t, ch.at(2, "6分か7分")))

    def people(c, t):
        c.bg(bg)
        c.heading("日本人を100人とすると", 90, 60, 62)
        t1, t2, t3, t4 = ch.at(3), ch.at(4), ch.at(5), ch.at(5, "裏を返すと")
        if t < t2 - 0.1:
            n, km, pop_, pct, tt = 51, "500m以内", "6390万人", "50.7", t1
        elif t < t3 - 0.1 or t >= t4 - 0.1:
            n, km, pop_, pct, tt = 83, "1km以内", "1億521万人", "83.4", t2
        else:
            n, km, pop_, pct, tt = 97, "2km以内", "1億2211万人", "96.8", t3
        base = 0 if tt == t1 else 51 if tt == t2 else 83
        on = n if t >= t4 else base + (n - base) * grow(t, tt, 1.2)
        for i in range(100):
            col = TEMPLE if i < on else (RED_HI if t >= t4 else SILENT_LO)
            c.person(170 + (i % 10) * 74, 250 + (i // 10) * 66, 29, col)
        if t < t4:
            c.text(1000, 220, "寺から", 48, SILVER)
            c.text(1000, 285, km, 110, WHITE, "black")
            c.number(994, 640, pct, "%", 200, TEMPLE)
            c.text(1000, 690, pop_, 64, WHITE)
        else:
            a = ramp(t, t4)
            c.text(1000, 250, "1km以内に、寺が1つもない人", 52, WHITE, alpha=a)
            c.number(994, 540, "16.6", "%", 200, RED_HI, a)
            c.text(1000, 590, "2094万人", 64, WHITE, alpha=a)

    def rank(c, t):
        c.bg(bg)
        c.heading("1km以内に寺がある人の割合", 90, 56, 62)
        rows = [("27", ch.at(6, "大阪府")), ("26", ch.at(6, "京都府")), ("25", ch.at(7, "滋賀県")), ("29", ch.at(7, "奈良県")),
                ("19", ch.at(7, "山梨県")), ("13", ch.at(8, "東京都"))]
        for i, (k, tt) in enumerate(rows):
            y, v = 180 + i * 116, P[k]["w1000"]
            tk = k == "13"
            a = ramp(t, tt)
            c.text(150, y + 42, f"{i + 1}位", 44, WHITE if tk else SILVER, "black", "mm", a)
            c.text(420, y + 42, P[k]["name"], 52, WHITE, "bold", "rm", a)
            c.hbar(460, y, 1140, 84, v, TEMPLE if not tk else WHITE, grow(t, tt), track=t > tt)
            c.text(1640, y + 42, f"{v * 100:.1f}%", 60, WHITE, "black", "lm", a)
        c.note("地理院の地図記号の寺から数えた割合。", 90)

    def b108(c, t):
        c.bg(bg)
        t1, t2 = ch.at(9, "108回"), ch.at(9, "煩悩")
        c.illust("joyanokane_obousan", 480, 800, 560)
        n = int(108 * grow(t, t1 - 0.3, 3.0))
        for i in range(108):
            c.circle(930 + (i % 12) * 74, 370 + (i // 12) * 52, 15, INDOOR if i < n else CARD)
        c.number(910, 280, str(n), "回", 190, WHITE, ramp(t, t1 - 0.3))
        c.text(1790, 270, "人の煩悩の数", 56, WHITE, "serif", "rs", ramp(t, t2), 5)

    def yearend(c, t):
        c.photo("joya_kumagaya", t, ch.cut(10), ch.cut(11) - ch.cut(10), focus=(0.55, 0.62), zoom=(1.0, 1.07), dark=0.9)
        c.shade("t", 330, 0.8)
        c.text(90, 80, "大みそかの除夜の鐘は、昔からの習慣？", 68, WHITE, "serif", "la", 1, 6)
        c.tag(90, 850, "2023年の大みそか、埼玉県熊谷市の寺", 30, anchor="l")

    def radio(c, t):
        c.bg(jp)
        t1, t2, t3 = ch.at(11, "昭和"), ch.at(11, "NHK"), ch.at(12, "ラジオ")
        x, y = vj.p(35.7, 139.7)
        c.ripple(x, y, t - t3, 900, BELL, 5, 4.0, 0.9 * ramp(t, t3), 5)
        c.shade("l", 860, 0.94)
        c.illust("radio", 330, 830, 280, ramp(t, t2))
        c.illust("radio_happy_man", 680, 830, 280, ramp(t, t3))
        c.heading("除夜の鐘が全国に広まったのは", 90, 90, 52)
        c.text(90, 180, "昭和に入ってから", 84, INDOOR, "serif", "la", ramp(t, t1), 6)
        c.text(94, 300, "きっかけは NHK のラジオ放送", 44, WHITE, alpha=ramp(t, t2), stroke=4)
        c.text(94, 370, "宗教学者 島田裕巳さんの説", 34, SILVER, alpha=ramp(t, ch.at(11)), stroke=4)

    return [(0, rule, f"{CALC}  |  {CREDIT_IRA}"), (ch.cut(1), curve, CALC), (ch.cut(3), people, CALC), (ch.cut(6), rank, CREDIT_MAP),
            (ch.cut(9), b108, f"{CHION}  |  {CREDIT_IRA}"), (ch.cut(10), yearend, photo_credit("joya_kumagaya")),
            (ch.cut(11), radio, f"{SHIMADA}  |  {CREDIT_IRA}  |  {CREDIT_ADMIN}")]


if __name__ == "__main__":
    run(4, build)
