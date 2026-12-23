"""鐘の音は、物理的にどこまで届くのか。"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import *  # noqa: E402,F403

SOUMU = "音の性質: 加来治郎（小林理学研究所）「音響の基礎：音の発生と伝搬」（総務省の公開資料）"
OKUMA = "鐘の音の実測: 大熊恒靖「田園の音と梵鐘の音」騒音制御 20(1)、1996年、および「梵鐘の音」騒音制御 24(3)、2000年"
SHIMA = "小田原の実測: R. Shima, A. Tamura「Survey on sound environment of the central part of Odawara」J. Acoust. Soc. Jpn. (E) 14(3)、1993年"
MODEL = "届く距離: この動画の計算（音の減り方、夜の騒音、建物の仮定から）"
ROAD = SILVER
REACH = stats()["reach_m"]      # trial/bell_model.py の届く距離 (m)


def dist_label(m, unit=True):
    """1 km 以上は 0.1 km、それより短い距離は 10 m で丸める。"""
    return (f"{m / 1000:.1f}" + "km" * unit) if m >= 1000 else (f"{round(m / 10) * 10}" + "m" * unit)


def span_label(lo, hi):
    return f"{dist_label(lo, (lo >= 1000) != (hi >= 1000))}〜{dist_label(hi)}"


NAMES = ("静かな農村", "郊外の住宅地", "密集した住宅地", "都心のビル街")
EXCESS = ((13, "仮定"), (15, "仮定"), (20, "小田原に合わせた"), (25, "小田原に合わせた"))


def build(ch):
    bg = paper_bg()

    def intro(c, t):
        c.bg(bg)
        c.ripple(420, 520, t, 1500, BELL, 5, 5.0, 0.8, 5)
        c.bell(420, 690, 340, INDOOR)
        c.text(1230, 350, "鐘の音は、", 120, WHITE, "serif", "mm", 1, 6)
        c.text(1230, 540, "どこまで届く？", 160, WHITE, "serif", "mm", ramp(t, ch.at(0, "どこまで")), 7)

    def halve(c, t):
        c.bg(bg)
        c.heading("距離が2倍になるごとに、6デシベル弱くなる", 80, 36, 72)
        x0, y = 150, 390
        t1 = ch.at(1, "距離が2倍")
        c.bell(x0, y + 70, 140, INDOOR)
        for k in range(3):
            r = 430 * 2 ** k
            tk = t1 + 0.8 * k if k else ch.cut(1)
            a, half = ramp(t, tk), min(0.45, math.asin(min(1, 215 / r)))
            c.line([(x0 + r * math.cos(th), y + r * math.sin(th)) for th in [i / 40 * 2 * half - half for i in range(41)]], BELL, 14 - 4 * k, a * (1 - 0.2 * k))
            c.text(x0 + r, 700, ("距離1", "距離2倍", "距離4倍")[k], 64, SILVER, "bold", "rm", 1, 4)
            c.text(x0 + r, 880, "？dB" if t < tk else f"−{6 * k}dB" if k else "0dB", 140, MUTED if t < tk else WHITE, "black", "rs", 1 if t < tk else a, 5)

    def curves(c, t):
        c.bg(bg)
        x0, x1, y0, y1 = 210, 1130, 180, 780
        c.line([(x0, y0 - 20), (x0, y1), (x1 + 20, y1)], LINE, 3)
        c.heading("音の減り方をくらべる")
        for i, s in enumerate(["距離1", "2倍", "4倍", "8倍", "16倍"]):
            c.text(x0 + (x1 - x0) * i / 4, y1 + 50, s, 56, SILVER, "bold", "mm")
        for db in (0, 6, 12, 18, 24):
            y = y0 + (y1 - y0) * db / 26
            c.line([(x0, y), (x1, y)], CARD, 2)
            if db % 12 == 0:
                c.text(x0 - 20, y, f"−{db}" if db else "0", 56, SILVER, "bold", "rm")
        t2 = ch.at(2, "3デシベル")
        yb, yr = y0 + (y1 - y0) * 24 / 26, y0 + (y1 - y0) * 12 / 26
        c.line([(x0, y0), (x1, yb)], BELL, 10)
        c.text(x1 + 50, yb - 190, "鐘は、2倍で", 64, BELL, "bold", "lm")
        c.text(x1 + 40, yb + 30, "−6dB", 160, BELL, "black", "ls")
        u = grow(t, ch.at(2, "線状の音"), 1.8)
        if u > 0:
            c.line([(x0, y0), (x0 + (x1 - x0) * u, y0 + (y1 - y0) * 12 / 26 * u)], ROAD, 10)
        c.text(x1 + 50, yr - 190, "道路は、2倍で", 64, ROAD, "bold", "lm", ramp(t, t2 - 0.4))
        c.text(x1 + 40, yr + 30, "−3dB", 160, ROAD, "black", "ls", ramp(t, t2))
        c.illust("meiwaku_bike_souon_night", 1750, 470, 170, ramp(t, ch.at(2, "幹線道路")))

    def loud(c, t):
        c.bg(bg)
        c.heading("お寺の鐘は、どれくらいの大きさ？", 80, 36, 76)
        c.ripple(300, 560, t, 1400, BELL, 4, 4.5, 0.4)
        c.bell(300, 780, 440, INDOOR)
        t4, t5 = ch.cut(4), ch.cut(5)
        if t < t4:
            c.text(1230, 270, "鐘のすぐ近くで", 84, SILVER, "bold", "mm")
            c.number(1230, 660, "？", "dB", 400, BELL, 1, "m", 150)
            return
        if t < t5:
            c.rect(640, 180, 1860, 890, PANEL, 1, 18, LINE, 3)
            c.text(700, 260, "騒音計をつくる会社、リオンの", 68, SILVER, "bold", "lm")
            c.text(694, 390, "大熊恒靖さん", 140, WHITE, "serif", "lm")
            c.text(700, 540, "音を測った鐘の数", 68, SILVER, "bold", "lm")
            c.quiz(t, ch.at(4, "300"), 690, 760, "300", "を超える", 220, BELL)
            c.text(700, 835, "2000年2月の時点で301口", 60, SILVER, "bold", "lm", ramp(t, ch.at(4, "300") + 0.6))
            return
        c.text(640, 190, "鐘から1mで測った音", 64, SILVER, "bold", "lm")
        for y, who, v, tt, tn in ((250, "1996年の報告（平均的な値）", "100〜115", ch.at(5, "1996年"), ch.at(5, "100")),
                                  (570, "2000年の報告（多くの場合）", "95〜105", ch.at(5, "2000年"), ch.at(5, "95から"))):
            a = 1
            c.rect(640, y, 1860, y + 290, PANEL, a, 16, BELL if t >= tt else LINE, 3)
            c.text(680, y + 60, who, 60, WHITE, "bold", "lm", a)
            c.quiz(t, tn, 1820, y + 245, v, "dB", 180, BELL, anchor="r", pre="約")

    def odawara(c, t):
        c.bg(bg)
        c.heading("小田原の街なかでは、急に弱くなる")
        x0, x1, y0, y1 = 420, 1120, 180, 790
        yy = lambda db: y0 + (y1 - y0) * (105 - db) / 75  # noqa: E731
        for db in (100, 70, 40):
            c.line([(x0 - 50, yy(db)), (x1 + 30, yy(db))], CARD, 2)
            c.text(x0 - 65, yy(db), f"{db}dB" if db == 100 else str(db), 56, SILVER, "bold", "rm")
        c.line([(x0 - 50, y1), (x1 + 30, y1)], LINE, 4)
        c.bell(120, y1, 200, INDOOR)
        c.text(120, y1 + 56, "鐘楼", 60, SILVER, "bold", "mm")
        t1, t2, t3 = ch.at(6, "98"), ch.at(7, "40から"), ch.at(8, "距離だけ")
        c.text(x0, y1 + 56, "10m", 72, WHITE, "black", "mm")
        c.text(x1, y1 + 56, "320m", 72, WHITE, "black", "mm")
        free = 98 - 20 * math.log10(32)
        u = grow(t, t3, 1.6)
        if u > 0:
            c.line([(x0, yy(98)), (x0 + (x1 - x0) * u, yy(98 + (free - 98) * u))], SILVER, 8)
        v = grow(t, t2 - 0.6, 1.4)
        if v > 0:
            c.line([(x0, yy(98)), (x0 + (x1 - x0) * v, yy(98 + (42.5 - 98) * v))], BELL, 10)
        c.circle(x0, yy(98), 18, BELL, ramp(t, t1))
        c.quiz(t, t1, x0 + 60, 272, "98", "dB", 170)
        a = ramp(t, t2)
        c.rect(x1 - 16, yy(45), x1 + 16, yy(40), BELL, a, 8)
        c.quiz(t, t2, x1 + 50, 752, "40〜45", "dB", 160)
        c.text(x1 + 120, 836, "かろうじて聞こえる", 64, BELL, "bold", "lm", ramp(t, ch.at(7, "かろうじて")), 4)
        c.text(x1 + 50, yy(free) - 26, "距離だけなら約68dB", 64, SILVER, "bold", "lm", ramp(t, t3 + 1.0), 4)
        b = ramp(t, ch.at(8, "20デシベル"))
        c.line([(x1, yy(free) + 14), (x1, yy(45) - 10)], RED_HI, 8, b)
        c.text(x1 + 50, 570, "20dB以上も余計に弱い", 66, RED_HI, "black", "lm", b, 6)

    def bell5(c, t):
        c.bg(bg)
        c.heading("計算に使う、鐘の音（実測ではない）", 80, 36, 76)
        t1, t2 = ch.at(9, "90デシベル"), ch.at(9, "85から")
        c.bell(430, 760, 480, INDOOR)
        c.text(1290, 200, "鐘から5mでの音", 72, SILVER, "bold", "mm")
        c.quiz(t, t1, 1290, 540, "90", "dB", 320, BELL, anchor="m", unit_size=130)
        c.number(1290, 730, "85〜95", "dB", 160, WHITE, ramp(t, t2), "m", pre="幅")
        c.text(1290, 840, "大熊さんの実測値からの見積もり", 64, WHITE, "bold", "mm", ramp(t, ch.at(9, "大熊さん")))

    def assume(c, t):
        c.bg(bg)
        c.heading("距離のほかに、余計に弱くなる分", 80, 36, 76)
        t0 = ch.cut(10)
        ts = (ch.at(10, "農村"), ch.at(10, "農村"), ch.at(10, "小田原"), ch.at(10, "小田原"))
        for i, (n, (db, why)) in enumerate(zip(NAMES, EXCESS)):
            y, k = 160 + i * 188, ramp(t, t0 + 0.2)
            lit = ramp(t, ts[i])
            c.rect(80, y, 1840, y + 172, PANEL, k, 14, BELL if i > 1 and lit > 0.5 else LINE, 3)
            c.text(120, y + 86, n, 68, WHITE, "bold", "lm", k)
            c.number(1070, y + 144, str(db), "dB", 160, WHITE, k, "r")
            c.text(1800, y + 86, why if i > 1 else "仮定（実測なし）", 68, BELL if i > 1 else SILVER, "bold", "rm", lit)

    def low(c, t):
        c.bg(bg)
        k = 1 if t >= ch.at(12) - 0.2 else 0
        c.heading("鐘の音が、遠くへ届きやすい理由")
        c.step(k, 2)
        if not k:
            c.ripple(960, 540, t, 900, BELL, 5, 4.0, 0.7, 5)
            c.bell(960, 710, 340, INDOOR)
            for x, s in ((370, "特徴 1"), (1550, "特徴 2")):
                c.rect(x - 260, 300, x + 260, 760, PANEL, 0.94, 18, LINE, 3)
                c.text(x, 390, s, 80, SILVER, "bold", "mm")
                c.text(x, 590, "？", 220, MUTED, "black", "mm")
            return
        t1, t2 = ch.at(12, "高い音"), ch.at(12, "低い音ほど")
        c.text(1060, 140, "音の低さ", 110, INDOOR, "serif")
        c.rect(960, 300, 1010, 890, LINE)
        c.text(940, 250, "壁や窓", 60, SILVER, "bold", "rm")
        for y, wl, name, after, tt in ((470, 34, "高い音", 0.10, t1), (800, 150, "低い音（鐘）", 0.72, t2)):
            a = ramp(t, tt)
            col = SILVER if wl < 50 else BELL
            c.text(120, y - 122, name, 68, col, "bold", "lm")
            for xa, xb, amp in ((120, 960, 62), (1010, 1780, 62 * after)):
                xe = xb if xa < 900 else min(xb, xa + 1500 * max(0.0, t - tt - 0.3))    # 壁の手前までは初めから見せる
                if xe > xa + 4:
                    c.line([(x, y + amp * math.sin((x - 700 * t) / wl * 2 * math.pi)) for x in np.arange(xa, xe, max(3, wl / 14))], col, 7, 1 if xa < 900 else a)
        c.text(1820, 370, "さえぎられやすい", 72, SILVER, "bold", "rm", ramp(t, t1 + 1))
        c.text(1820, 678, "通り抜けやすい", 72, BELL, "bold", "rm", ramp(t, t2 + 1))

    def inversion(c, t):
        c.bg(bg)
        c.heading("冬の夜の空気")
        c.step(2, 2)
        t1, t2, t3 = ch.at(13, "地面の近く"), ch.at(13, "上空に"), ch.at(14, "空気の温度差")
        c.rect(0, 160, W, 430, (36, 36, 44))
        c.rect(0, 430, W, 820, (44, 44, 52))
        c.rect(0, 160, W, 430, (88, 78, 82), ramp(t, t2))
        c.rect(0, 430, W, 820, (54, 54, 62), ramp(t, t1))
        c.rect(0, 820, W, 910, (30, 30, 36))
        c.text(1850, 220, "上空: 暖かい空気" if t >= t2 else "上空", 72, WHITE, "bold", "rm", 1, 3)
        c.text(1850, 768, "地面の近く: 冷えた空気" if t >= t1 else "地面の近く", 72, WHITE, "bold", "rm", 1, 3)
        c.bell(260, 820, 180, INDOOR)
        c.illust("window_nijumado_snow", 1500, 690, 160)
        c.text(1840, 500, "遠くの家まで" if t >= t3 + 1 else "遠くの家", 64, INDOOR, "bold", "rm", 1, 4)
        t4 = ch.at(14)
        for top in (560, 460, 340):
            n = int(60 * clamp((t - t4 - 0.2) / 4.0)) + 1
            if t > t4 and n > 2:
                c.line([(300 + 1080 * s / 60, 730 - (730 - top) * math.sin(math.pi * s / 60)) for s in range(n)], BELL, 7, 0.95)

    BLD = [(700, 330, 130), (850, 210, 150), (1020, 380, 120), (1160, 170, 170), (1350, 300, 140), (1510, 230, 160), (1690, 400, 150)]

    def city(c, t):
        c.bg(bg)
        c.heading("現代の街で、鐘が聞こえにくい理由", 80, 36, 76)
        for x, y, w in BLD:
            c.rect(x, y, x + w, 830, CARD, 1, 0, LINE)
            for wy in range(y + 24, 800, 46):
                for wx in range(x + 18, x + w - 20, 34):
                    c.rect(wx, wy, wx + 16, wy + 22, (74, 74, 84) if (wx * 7 + wy * 3) % 5 else SILVER, 0.55)
        c.rect(0, 830, W, 910, (30, 30, 36))
        c.bell(260, 830, 200, INDOOR)
        for k in range(4):
            p = ((t / 2.4) + k / 4) % 1
            r = 80 + 420 * p
            pts = [(260 + r * math.cos(th), 730 + r * math.sin(th)) for th in [-1.25 + 1.42 * i / 30 for i in range(31)]]
            c.line([q for q in pts if q[0] < 694 or q[1] < 320], BELL, 7, (1 - p) ** 0.8)
        for k in range(12):
            h = 16 + 26 * abs(math.sin(t * 5 + k * 1.7))
            c.rect(720 + k * 92, 868 - h / 2, 738 + k * 92, 868 + h / 2, ROAD, 0.9, 6)
        c.tag(1270, 740, "深夜も続く、街の音", 72, WHITE, ROAD, ramp(t, ch.at(15, "深夜")))
        c.tag(80, 260, "建物が、音をさえぎる", 72, INDOOR, BELL, ramp(t, ch.at(15, "建物が")), anchor="l")

    def cond(c, t):
        c.bg(bg)
        c.heading("人口密度で、街を4つに分ける", 80, 36, 76)
        for i, (p, s) in enumerate(zip(NAMES, ("1,000人未満", "4,000人未満", "1万人未満", "1万人以上"))):
            x = 250 + i * 473
            a = ramp(t, ch.at(16) + 0.3 + 0.5 * i)
            n = 36 if i == 3 else 14 if i == 2 else 1 + 3 * i
            q = math.ceil(math.sqrt(n))
            for k in range(n):
                c.person(x + (k % q - (q - 1) / 2) * 60, 360 + (k // q - (math.ceil(n / q) - 1) / 2) * 60, 25, SILVER, a)
            c.text(x, 620, p, 62, WHITE, "bold", "mm", a)
            c.text(x, 710, s, 62, SILVER, "bold", "mm", a)
        c.note("人の数は、1平方キロに住む人", 960, 850, anchor="mm", alpha=ramp(t, ch.at(16) + 0.6))

    def reach(c, t):
        c.bg(bg)
        inside = t >= ch.at(21) - 0.2
        c.heading("窓を閉めた家の中では" if inside else "屋外で、鐘が聞こえる距離", 80, 36, 76)
        lit = [ch.at(17 + i) for i in range(4)]
        full, x0, x1 = 5000, 550, 1190
        o, n = [REACH[f"out{v}"] for v in (85, 90, 95)], [REACH[f"in{v}"] for v in (85, 90, 95)]
        for i, name in enumerate(NAMES):
            y = 146 + i * 178
            if inside:
                sh = ease((t - ch.at(21) - 0.5) / 2.2)
                lo, mid, hi = (a[i] + (b[i] - a[i]) * sh for a, b in zip(o, n))
                lab, u = [b[i] for b in n], 1.0
                al = a2 = ramp(t, ch.at(22, "農村") - 0.6)
            else:
                lo, mid, hi = (a[i] for a in o)
                lab, u = [a[i] for a in o], grow(t, lit[i], 1.1)
                al, a2 = ramp(t, lit[i] + 0.4), ramp(t, ch.at(20, "90メートル") if i == 3 else lit[i] + 1.2)
            on = inside or t > lit[i] - 0.1
            c.text(520, y + 52, name, 64, WHITE if on else MUTED, "bold", "rm")
            c.hbar(x0, y + 14, x1 - x0, 76, lo / full, INDOOR if inside else BELL, u, hi / full)
            xm = x0 + (x1 - x0) * mid / full * u
            c.line([(xm, y + 4), (xm, y + 100)], WHITE, 7, al)
            v = dist_label(lab[1], False)
            c.quiz(t, ch.at(22, "農村") - 0.6 if inside else lit[i] + 0.4, 1215, y + 132, v, "km" if lab[1] >= 1000 else "m", 160, pre="約")
            c.text(x0, y + 132, f"幅 {span_label(lab[0], lab[2])}", 56, SILVER, "bold", "lm", a2)
        c.note("白い線は鐘の音90dB、幅は85〜95dB。農村と郊外は仮定を含む", 80, 884)
        if inside:
            c.tag(1430, 84, "音が約20dB 弱くなる", 64, WHITE, INDOOR, ramp(t, ch.at(21, "20デシベル") - 0.4))

    return [(0, intro, MODEL), (ch.cut(1), halve, SOUMU), (ch.cut(2), curves, f"{SOUMU}  |  {CREDIT_IRA}"),
            (ch.cut(3), loud, OKUMA), (ch.cut(6), odawara, SHIMA + "  |  灰色の線は計算（距離が2倍で6dB）"),
            (ch.cut(9), bell5, f"{MODEL}  |  鐘の音: 大熊恒靖（1996年、2000年）"),
            (ch.cut(10), assume, f"{MODEL}  |  小田原: Shima, Tamura（1993年）  |  空気の吸収は1kmで1.5dBとした"),
            (ch.cut(11), low, SOUMU),
            (ch.cut(13), inversion, "逆転層と音: アラスカ大学フェアバンクス校「Jets in the Living Room? Blame Inversions」  |  図は模式  |  " + CREDIT_IRA),
            (ch.cut(15), city, MODEL + "  |  図は模式"), (ch.cut(16), cond, CREDIT_POP), (ch.cut(17), reach, MODEL)]


if __name__ == "__main__":
    run(2, build)
