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
KANKYO = "基準: 環境省「騒音に係る環境基準について」"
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
        c.ripple(420, 560, t, 1500, BELL, 5, 5.0, 0.8, 5)
        c.bell(420, 720, 330, INDOOR)
        c.text(1230, 420, "鐘の音は、", 100, WHITE, "serif", "mm", 1, 6)
        c.text(1230, 560, "どこまで届く？", 130, WHITE, "serif", "mm", ramp(t, ch.at(0, "どこまで")), 7)

    def halve(c, t):
        c.bg(bg)
        c.heading("距離が2倍になるごとに、6デシベル弱くなる", 90, 70, 60)
        x0, y = 230, 500
        t1 = ch.at(1, "距離が2倍")
        c.bell(x0, y + 62, 124, INDOOR)
        for k in range(4):
            r = 200 * 2 ** k
            a = ramp(t, t1 + 0.55 * k)
            pts = [(x0 + r * math.cos(th), y + r * math.sin(th)) for th in [i / 40 * 0.9 - 0.45 for i in range(41)]]
            c.line(pts, BELL, 12 - 3 * k, a * (1 - 0.2 * k))
            c.text(x0 + r - 14, y + 235 + (90 if k % 2 else 0) * 0, ["1", "2倍", "4倍", "8倍"][k], 42, SILVER, "bold", "rm", a, 4)
            if k:
                c.text(x0 + r - 14, y + 300, f"−{6 * k}dB", 56, WHITE, "black", "rm", a, 5)
        c.text(x0 + 186, y + 300, "0dB", 56, WHITE, "black", "rm", ramp(t, t1), 5)
        c.note("dB（デシベル）は音の大きさの単位。屋外で、1 つの点から出た音の場合。", 90)

    def curves(c, t):
        c.bg(bg)
        x0, x1, y0, y1 = 260, 1340, 230, 800
        c.line([(x0, y0 - 20), (x0, y1), (x1 + 20, y1)], LINE, 3)
        c.heading("音の減り方をくらべる", 90, 60, 60)
        for i, s in enumerate(["1", "2倍", "4倍", "8倍", "16倍"]):
            x = x0 + (x1 - x0) * i / 4
            c.text(x, y1 + 34, s, 32, MUTED, "bold", "mm")
        c.text(x1 + 66, y1 + 34, "距離", 32, MUTED, "bold", "lm")
        for db in (0, 6, 12, 18, 24):
            y = y0 + (y1 - y0) * db / 26
            c.line([(x0, y), (x1, y)], CARD, 2)
            c.text(x0 - 20, y, f"−{db}" if db else "0", 30, MUTED, "bold", "rm")
        c.text(x0 - 20, y0 - 50, "dB", 30, MUTED, "bold", "rm")
        t1, t2 = ch.at(2, "幹線道路"), ch.at(2, "3デシベル")
        c.line([(x0, y0), (x1, y0 + (y1 - y0) * 24 / 26)], BELL, 10)
        c.text(x1 + 30, y0 + (y1 - y0) * 24 / 26, "鐘 −6dBずつ", 46, BELL, "bold", "lm")
        u = grow(t, t2 - 0.6, 1.6)
        if u > 0:
            c.line([(x0, y0), (x0 + (x1 - x0) * u, y0 + (y1 - y0) * 12 / 26 * u)], ROAD, 10)
        c.text(x1 + 30, y0 + (y1 - y0) * 12 / 26, "道路 −3dBずつ", 46, ROAD, "bold", "lm", ramp(t, t2 + 0.6))
        c.illust("meiwaku_bike_souon_night", 1610, 385, 165, ramp(t, t1), paper=True)
        t3 = ch.at(3)
        if t > t3:
            c.rect(560, 640, 1160, 760, PANEL, ramp(t, t3), 14, ROAD)
            c.text(860, 700, "道路の騒音は、遠くまで残る", 40, WHITE, "bold", "mm", ramp(t, t3))

    def loud(c, t):
        c.bg(bg)
        c.heading("お寺の鐘は、どれくらいの大きさ？", 90, 70, 66)
        c.ripple(330, 560, t, 1400, BELL, 4, 4.5, 0.4)
        c.bell(330, 760, 420, INDOOR)
        c.text(750, 210, "鐘から1mで測った音", 46, SILVER, alpha=ramp(t, ch.at(5, "鐘から1メートル")))
        for y, who, v, why, tt, tn in ((300, "1996年の報告", "100〜115", "平均的な値", ch.at(5), ch.at(5, "およそ100")),
                                       (560, "2000年の報告", "95〜105", "多くの場合", ch.at(6), ch.at(6, "95"))):
            a = ramp(t, tt)
            c.rect(750, y, 1800, y + 220, PANEL, a, 16, LINE, 3)
            c.text(790, y + 70, who, 44, WHITE, "bold", "lm", a)
            c.text(790, y + 140, why, 36, SILVER, "bold", "lm", a)
            c.number(1770, y + 148, "約" + v, "dB", 104, BELL, ramp(t, tn), "r")
        c.note("大熊恒靖の報告。鐘の大きさや撞き方で変わる。", 90)

    def odawara(c, t):
        c.bg(bg)
        c.heading("小田原の街なかで測ると、急に弱くなる", 90, 60, 62)
        x0, x1, y0, y1 = 430, 1330, 190, 800
        yy = lambda db: y0 + (y1 - y0) * (105 - db) / 75  # noqa: E731
        for db in (100, 80, 60, 40):
            c.line([(x0 - 60, yy(db)), (x1 + 40, yy(db))], CARD, 2)
            c.text(x0 - 80, yy(db), str(db), 34, MUTED, "bold", "rm")
        c.text(x0 - 80, yy(100) - 48, "dB", 32, MUTED, "bold", "rm")
        c.line([(x0 - 60, y1), (x1 + 40, y1)], LINE, 4)
        c.bell(170, y1, 250, INDOOR)
        c.text(170, y1 + 36, "鐘楼", 38, SILVER, "bold", "mm")
        t1, t2, t3, t4 = ch.at(7, "98"), ch.at(8, "40から"), ch.at(9), ch.at(9, "20デシベル")
        c.text(x0, y1 + 36, "10m", 42, WHITE, "black", "mm", ramp(t, ch.at(7, "10メートル")))
        c.text(x1, y1 + 36, "320m", 42, WHITE, "black", "mm", ramp(t, ch.at(8)))
        free = 98 - 20 * math.log10(32)
        u = grow(t, t3, 1.6)
        if u > 0:
            c.line([(x0, yy(98)), (x0 + (x1 - x0) * u, yy(98 + (free - 98) * u))], SILVER, 8)
        v = grow(t, t2 - 0.6, 1.4)
        if v > 0:
            c.line([(x0, yy(98)), (x0 + (x1 - x0) * v, yy(98 + (42.5 - 98) * v))], BELL, 10)
        c.circle(x0, yy(98), 18, BELL, ramp(t, t1))
        c.text(x0 + 34, yy(98) - 46, "98dB", 84, WHITE, "black", "lm", ramp(t, t1), 5)
        a = ramp(t, t2)
        c.rect(x1 - 16, yy(45), x1 + 16, yy(40), BELL, a, 8)
        c.text(x1 + 50, yy(42.5), "40〜45dB", 72, WHITE, "black", "lm", a, 5)
        c.text(x1 + 50, yy(42.5) + 68, "かろうじて聞こえる", 38, BELL, "bold", "lm", ramp(t, ch.at(8, "かろうじて")), 4)
        c.text(x1 + 50, yy(free), "距離だけなら 約68dB", 40, SILVER, "bold", "lm", ramp(t, t3 + 1.2), 4)
        b = ramp(t, t4)
        c.line([(x1, yy(free) + 14), (x1, yy(45) - 10)], RED_HI, 8, b)
        c.text(x1 + 50, (yy(free) + yy(45)) / 2 - 10, "20dB以上も余計に弱い", 46, RED_HI, "black", "lm", b, 6)
        c.note("灰色の線は計算（距離が2倍で6dB）。1993年の論文の値。横の間隔は、倍になるごとに同じ幅。", 90, 896)

    def assume(c, t):
        c.bg(bg)
        c.heading("この動画の計算で使う値（実測ではない）", 90, 60, 62)
        t1, t2, t3 = ch.at(10, "90デシベル"), ch.at(10, "85から"), ch.at(11)
        c.text(450, 220, "鐘から5mでの音", 44, SILVER, "bold", "mm")
        c.bell(450, 560, 260, INDOOR)
        c.number(450, 720, "90", "dB", 170, BELL, ramp(t, t1), "m")
        c.text(450, 800, "幅は 85〜95dB", 48, WHITE, "bold", "mm", ramp(t, t2))
        a = ramp(t, t3)
        c.text(1330, 220, "距離のほかに、余計に弱くなる分", 44, SILVER, "bold", "mm", a)
        ts = (ch.at(11, "農村"), ch.at(11, "郊外"), ch.at(11, "小田原"), ch.at(11, "小田原"))
        for i, (n, (db, why)) in enumerate(zip(NAMES, EXCESS)):
            y, k = 275 + i * 140, ramp(t, t3 + 0.2)
            lit = ramp(t, ts[i])
            c.rect(820, y, 1830, y + 120, PANEL, k, 12, LINE, 2)
            c.text(850, y + 60, n, 42, WHITE, "bold", "lm", k)
            c.number(1430, y + 84, str(db), "dB", 70, WHITE, k, "r")
            c.text(1800, y + 60, why, 36, BELL if i > 1 else SILVER, "bold", "rm", lit)
        c.note("鐘の音は大熊の実測からの見積もり。空気の吸収は 1km で 1.5dB。", 90)

    def low(c, t):
        c.bg(bg)
        k = 1 if t >= ch.at(13) - 0.2 else 0
        c.heading("鐘の音が、遠くへ届きやすい理由", 90, 60, 60)
        c.step(k, 2, "")
        if not k:
            c.ripple(960, 560, t, 900, BELL, 5, 4.0, 0.7, 5)
            c.bell(960, 720, 330, INDOOR)
            return
        t1, t2 = ch.at(13, "高い音"), ch.at(13, "低い音ほど")
        c.text(94, 160, "音の低さ", 84, INDOOR, "serif")
        c.rect(960, 300, 1010, 860, LINE)
        c.text(985, 268, "壁や窓", 34, SILVER, "bold", "mm")
        for y, wl, name, after, tt in ((430, 34, "高い音", 0.10, t1), (710, 150, "低い音（鐘）", 0.72, t2)):
            a = ramp(t, tt)
            col = SILVER if wl < 50 else BELL
            c.text(120, y - 120, name, 46, col, "bold", "lm", a)
            for xa, xb, amp in ((120, 960, 62), (1010, 1780, 62 * after)):
                xe = min(xb, xa + 1500 * max(0.0, t - tt - (0.6 if xa > 900 else 0)))
                if xe > xa + 4:
                    c.line([(x, y + amp * math.sin((x - 700 * t) / wl * 2 * math.pi)) for x in np.arange(xa, xe, max(3, wl / 14))], col, 7, a)
        c.text(1780, 350, "さえぎられやすい", 42, SILVER, "bold", "rm", ramp(t, t1 + 1))
        c.text(1780, 615, "通り抜けやすい", 42, BELL, "bold", "rm", ramp(t, t2 + 1))

    def inversion(c, t):
        c.bg(bg)
        c.heading("冬の夜の空気", 90, 60, 60)
        c.step(2, 2)
        t1, t2, t3 = ch.at(14, "地面の近く"), ch.at(14, "上空に"), ch.at(15, "空気の温度差")
        c.rect(0, 190, W, 440, (88, 78, 82), ramp(t, t2))
        c.rect(0, 440, W, 800, (54, 54, 62), ramp(t, t1))
        c.rect(0, 800, W, 900, (30, 30, 36))
        c.text(1860, 236, "上空: 暖かい空気", 42, WHITE, "bold", "rm", ramp(t, t2), 3)
        c.text(1860, 770, "地面の近く: 冷えた空気", 42, WHITE, "bold", "rm", ramp(t, t1), 3)
        c.bell(260, 800, 170, INDOOR)
        c.illust("window_nijumado_snow", 1500, 700, 170, ramp(t, t3 + 1.0))
        c.text(1500, 480, "遠くの家まで", 38, INDOOR, "bold", "mm", ramp(t, t3 + 1.0), 4)
        t4 = ch.at(15)
        for top in (560, 460, 340):
            u = clamp((t - t4 - 0.2) / 4.0)
            n = int(60 * u) + 1
            bend = t > t4
            if bend and n > 2:
                pts = [(300 + 1090 * s / 60, 720 - (720 - top) * math.sin(math.pi * s / 60)) for s in range(n)]
                c.line(pts, BELL, 7, 0.95)
        c.note("空気の層と音の道すじは模式。", 60, 880)

    def block(c, t):
        c.bg(bg)
        c.heading("それでも、現代の街で聞こえにくい理由", 90, 70, 62)
        c.illust("house_souon", 960, 850, 520)
        c.text(330, 480, "夜の騒音", 84, WHITE, "serif", "mm", ramp(t, ch.at(16, "夜の騒音")), 5)
        c.text(1590, 480, "建物", 84, WHITE, "serif", "mm", ramp(t, ch.at(16, "建物")), 5)

    def standard(c, t):
        c.bg(bg)
        c.heading("夜（22時〜6時）の騒音の環境基準", 90, 70, 60)
        x0, x1, y = 200, 1720, 560
        px = lambda db: x0 + (x1 - x0) * (db - 20) / 100  # noqa: E731
        c.rect(x0, y - 16, x1, y + 16, CARD, 1, 16)
        for db in range(20, 121, 10):
            c.text(px(db), y + 56, str(db), 34, MUTED, "bold", "mm")
        c.text(x1 + 36, y + 56, "dB", 34, MUTED, "bold", "lm")
        t1, t2 = ch.at(17, "45デシベル"), ch.at(17, "40デシベル")
        c.rect(x0, y - 16, x0 + (px(45) - x0) * grow(t, t1 - 0.5), y + 16, ROAD, 1, 16)
        c.number(px(45) + 20, y - 190, "45", "dB以下", 120, WHITE, ramp(t, t1), "l")
        c.text(px(45) + 24, y - 150, "住宅地", 40, SILVER, alpha=ramp(t, t1))
        c.line([(px(45), y - 300), (px(45), y + 20)], WHITE, 4, ramp(t, t1))
        c.line([(px(40), y - 20), (px(40), y + 230)], WHITE, 4, ramp(t, t2))
        c.number(px(40) + 20, y + 230, "40", "dB以下", 90, WHITE, ramp(t, t2), "l")
        c.text(px(40) + 24, y + 260, "とくに静けさを求める地域", 36, SILVER, alpha=ramp(t, t2))
        c.rect(px(95), y - 16, px(115), y + 16, BELL, 1, 16)
        c.text(px(105), y - 60, "鐘から1m 約95〜115dB", 34, BELL, "bold", "mm")

    BLD = [(700, 330, 130), (850, 210, 150), (1020, 380, 120), (1160, 170, 170), (1350, 300, 140), (1510, 230, 160), (1690, 400, 150)]

    def city(c, t):
        c.bg(bg)
        c.heading("大都市では、深夜も街の音が続く", 90, 60, 60)
        for x, y, w in BLD:
            c.rect(x, y, x + w, 830, CARD, 1, 0, LINE)
            for wy in range(y + 24, 800, 46):
                for wx in range(x + 18, x + w - 20, 34):
                    c.rect(wx, wy, wx + 16, wy + 22, (74, 74, 84) if (wx * 7 + wy * 3) % 5 else SILVER, 0.55)
        c.rect(0, 830, W, 900, (30, 30, 36))
        c.bell(260, 830, 200, INDOOR)
        t1 = ch.at(18, "建物が")
        for k in range(4):
            p = ((t / 2.4) + k / 4) % 1
            r = 80 + 420 * p
            pts = [(260 + r * math.cos(th), 730 + r * math.sin(th)) for th in [-1.25 + 1.42 * i / 30 for i in range(31)]]
            c.line([q for q in pts if q[0] < 694 or q[1] < 320], BELL, 7, (1 - p) ** 0.8)
        for k in range(12):
            h = 16 + 26 * abs(math.sin(t * 5 + k * 1.7))
            c.rect(720 + k * 92, 868 - h / 2, 738 + k * 92, 868 + h / 2, ROAD, 0.9, 6)
        c.tag(560, 250, "音がさえぎられる", 38, INDOOR, BELL, ramp(t, t1))
        c.note("建物と音は模式。", 60, 880)

    def reach(c, t):
        c.bg(bg)
        inside = t >= ch.at(24) - 0.2
        c.heading("家の中（窓を閉めた）で聞こえる距離" if inside else "屋外で鐘が聞こえる距離", 90, 60, 62)
        lit = [ch.at(20 + i) for i in range(4)]
        full, x0, x1 = 5000, 470, 1430
        t17, t18 = ch.at(24), ch.at(25, "農村")
        o, n = [REACH[f"out{v}"] for v in (85, 90, 95)], [REACH[f"in{v}"] for v in (85, 90, 95)]
        for i, name in enumerate(NAMES):
            y = 200 + i * 162
            if inside:
                sh = ease((t - t17 - 0.5) / 2.2)
                lo, mid, hi = (a[i] + (b[i] - a[i]) * sh for a, b in zip(o, n))
                lab, al, a2, u = [b[i] for b in n], ramp(t, t18 - 0.6), ramp(t, t18 - 0.6), 1.0
            else:
                lo, mid, hi = (a[i] for a in o)
                lab, al, a2, u = [a[i] for a in o], ramp(t, lit[i] + 0.4), ramp(t, ch.at(20 + i, "幅")), grow(t, lit[i], 1.1)
            on = inside or t > lit[i] - 0.1
            c.text(430, y + 45, name, 44, WHITE if on else MUTED, "bold", "rm")
            c.hbar(x0, y, x1 - x0, 90, lo / full, INDOOR if inside else BELL, u, hi / full)
            xm = x0 + (x1 - x0) * mid / full * u
            c.line([(xm, y - 10), (xm, y + 100)], WHITE, 6, al)
            c.text(1470, y + 34, f"約{dist_label(lab[1])}", 56, WHITE, "black", "lm", al)
            c.text(1470, y + 88, f"幅 {span_label(lab[0], lab[2])}", 32, SILVER, "bold", "lm", a2)
        c.note("白い線が、鐘の音 90dB の場合（鐘から5m）。濃い所までが 85dB、薄い所までが 95dB の場合。", 90, 862)
        c.note("農村と郊外で音が弱くなる分は、実測の裏付けがない仮定。", 90, 896)
        if inside:
            c.tag(1660, 100, "窓と壁で 約20dB 弱くなる", 34, WHITE, INDOOR, ramp(t, t17 + 0.8))

    def cond(c, t):
        c.bg(bg)
        c.heading("人口密度で、街を4つに分けて計算する", 90, 70, 60)
        for i, (p, s) in enumerate(zip(NAMES, ("1平方キロに 1,000人未満", "4,000人未満", "1万人未満", "1万人以上"))):
            x = 270 + i * 460
            a = ramp(t, ch.at(19) + 0.3 + 0.5 * i)
            n = 36 if i == 3 else 14 if i == 2 else 1 + 3 * i
            q = math.ceil(math.sqrt(n))
            for k in range(n):
                c.person(x + (k % q - (q - 1) / 2) * 54, 470 + (k // q - (math.ceil(n / q) - 1) / 2) * 54, 22, SILVER, a)
            c.text(x, 710, p, 44, WHITE, "bold", "mm", a)
            c.text(x, 770, s, 32, MUTED, "bold", "mm", a)

    return [(0, intro, MODEL), (ch.cut(1), halve, SOUMU), (ch.cut(2), curves, f"{SOUMU}  |  {CREDIT_IRA}"),
            (ch.cut(4), loud, OKUMA), (ch.cut(7), odawara, SHIMA), (ch.cut(10), assume, f"{MODEL}  |  鐘の音: 大熊恒靖（1996年、2000年）  |  小田原: Shima, Tamura（1993年）"),
            (ch.cut(12), low, SOUMU),
            (ch.cut(14), inversion, "逆転層と音: アラスカ大学フェアバンクス校「Jets in the Living Room? Blame Inversions」  |  " + CREDIT_IRA),
            (ch.cut(16), block, CREDIT_IRA), (ch.cut(17), standard, f"{KANKYO}  |  {OKUMA}"), (ch.cut(18), city, MODEL),
            (ch.cut(19), cond, CREDIT_POP), (ch.cut(20), reach, MODEL)]


if __name__ == "__main__":
    run(2, build)
