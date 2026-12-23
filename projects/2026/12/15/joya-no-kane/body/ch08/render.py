"""音を加えると、順位がひっくり返る。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import *  # noqa: E402,F403

MODEL = "この動画の計算（寺の位置、人口、夜の騒音、建物の仮定から）"
NIKKEI = "日本経済新聞「昼間に響く「除夜の鐘」 参拝者減や「騒音」苦情で」（2018年12月27日）"
CASES = (("東京都小金井市 千手院", "2014年から、除夜の鐘を中止", "工事で鐘を移したあと、近隣から苦情"),
         ("静岡県牧之原市 大澤寺", "2014年から、昼間に鐘を撞く", "いったんやめて、昼に再開。多い年は300人近くが集まる"),
         ("沖縄県那覇市", "2018年に、中止や時間短縮", "人手不足による中止、小さな鐘への切り替えも"))


def build(ch):
    bg = paper_bg()
    P = stats()["pref"]
    vt = MapView(35.70, 139.62, 92, cx=1230, cy=460)
    near, loud = dist_map(vt), sound_map(vt)
    vj = japan_view(1230)
    japan = sound_map(vj, "low")

    def sealed(c, t):
        c.bg(bg)
        c.rect(420, 200, 1500, 760, PANEL, 1, 22, WHITE, 4)
        c.text(960, 330, "除夜の鐘が聞こえる人の割合", 50, SILVER, "bold", "mm")
        c.text(700, 560, "東京都は 全国", 72, WHITE, "serif", "mm")
        c.rect(1010, 460, 1260, 660, SILVER, 1, 12)
        c.text(1135, 560, "？", 150, PANEL, "black", "mm")
        c.text(1350, 560, "位", 72, WHITE, "serif", "mm")

    def model(c, t):
        c.bg(bg)
        c.heading("計算し直す条件", 90, 64, 66)
        for x, s, sub, tt in ((400, "人口密度", "街を4つに分ける", ch.at(1, "人口密度")), (960, "夜の騒音", "街ごとに変える", ch.at(1, "夜の騒音")),
                              (1520, "建物の遮音", "街ごとに変える", ch.at(1, "建物の遮音"))):
            a = ramp(t, tt)
            c.text(x, 640, s, 60, WHITE, "serif", "mm", a)
            c.text(x, 715, sub, 34, SILVER, "bold", "mm", a)
        for k in range(16):
            c.person(400 + (k % 4 - 1.5) * 74, 340 + (k // 4 - 1.5) * 74, 30, SILVER, ramp(t, ch.at(1, "人口密度")))
        c.illust("meiwaku_bike_souon_night", 960, 500, 240, ramp(t, ch.at(1, "夜の騒音")))
        c.illust("window_nijumado_snow", 1520, 500, 240, ramp(t, ch.at(1, "建物の遮音")))

    def hear(c, t):
        c.bg(bg)
        q = t >= ch.at(4) - 0.2
        c.heading("鐘を撞く寺が 4分の1 だけなら" if q else "すべての寺が鐘を撞くなら", 90, 60, 66)
        L = 5 if q else 2
        t1 = ch.at(5, "屋外") if q else ch.at(2, "屋外")
        t2 = ch.at(5, "家の中") if q else ch.at(3)
        for x, lab, lo, hi, col, tt in ((230, "屋外で聞こえる", *((28.9, 47.1) if q else (49.4, 70.2)), BELL, t1),
                                        (1080, "家の中で聞こえる", *((8.5, 23.0) if q else (25.3, 52.7)), INDOOR, t2)):
            u = grow(t, tt, 1.4)
            c.waffle(x, 170, 44, round(lo * u), col, round(hi * u))
            c.text(x + 470, 230, lab, 40, SILVER, alpha=ramp(t, tt), stroke=0)
            c.text(x + 470, 300, f"{lo:.1f}%", 84, WHITE, "black", "la", ramp(t, tt))
            c.text(x + 490, 415, "から", 36, SILVER, alpha=ramp(t, tt))
            c.text(x + 470, 465, f"{hi:.1f}%", 84, WHITE, "black", "la", ramp(t, tt))
        if q:
            c.text(960, 740, "鐘つき堂のない寺、大みそかに撞かない寺もある", 48, WHITE, "bold", "mm", ramp(t, ch.at(4)))
        c.text(960, 820, "日本人を100人とすると。濃い色は鐘の音 80dB、薄い色は 86dB の場合に聞こえる人。", 30, MUTED, "bold", "mm")

    def sens(c, t):
        c.bg(bg)
        c.heading("仮定を変えると、全国の割合はどれだけ動く？", 90, 60, 60)
        x0, w = 260, 1400
        c.text(x0, 200, "屋外で除夜の鐘が聞こえる日本人の割合", 38, SILVER)
        for k in range(0, 101, 20):
            x = x0 + w * k / 100
            c.line([(x, 290), (x, 640)], CARD, 3)
            c.text(x, 680, f"{k}%", 34, MUTED, "bold", "mm")
        t1 = ch.at(6, "屋外で")
        u = grow(t, t1, 1.6)
        for y, lab, lo, hi in ((320, "鐘の音 80dB", 32, 72), (490, "鐘の音 86dB", 53, 88)):
            mid = (lo + hi) / 2
            a, b = mid - (mid - lo) * u, mid + (hi - mid) * u
            c.rect(x0 + w * a / 100, y, x0 + w * b / 100, y + 110, BELL, ramp(t, t1), 14)
            c.text(x0 + w * mid / 100, y + 55, lab, 40, PANEL, "black", "mm", ramp(t, t1 + 0.5))
        c.text(960, 790, "3割台から8割台まで動く。1つの数字には言い切れない", 48, WHITE, "bold", "mm", ramp(t, ch.at(6, "1つの数字")))

    def robust(c, t):
        c.bg(bg)
        c.text(960, 350, "仮定を変えても、ほとんど動かないもの", 56, SILVER, "bold", "mm")
        c.text(960, 530, "都道府県の順位", 150, WHITE, "serif", "mm", ramp(t, ch.at(7, "都道府県の順位")), 6)

    def tokyo(c, t):
        t1, t2, t3, t4 = ch.at(8, "夜の騒音"), ch.at(8, "20.0"), ch.at(9), ch.at(9, "全国46位")
        c.wipe(near, loud, W * ease((t - t1) / 2.2))
        c.shade("l", 860, 0.95)
        after = t > t1 + 0.6
        c.heading("東京都", 90, 60, 100)
        c.text(94, 215, "1km以内に寺がある人", 36, SILVER)
        c.number(88, 354, "93.0", "%", 110, TEMPLE)
        c.text(470, 340, "全国6位", 56, WHITE, "black", "ls")
        c.text(94, 434, "屋外で除夜の鐘が聞こえる人", 36, SILVER, alpha=ramp(t, t2 - 0.4))
        if t > t2 - 0.4:
            v = 93 + (20 - 93) * grow(t, t2 - 0.4, 1.4)
            c.number(88, 610, f"{v:.1f}", "%", 160, BELL)
        c.text(94, 636, "東京23区に限ると 18.2%", 38, WHITE, alpha=ramp(t, t3))
        a = ramp(t, t4)
        c.rect(90, 700, 640, 860, RED, a, 14)
        c.text(365, 780, "全国46位", 104, WHITE, "black", "mm", a)
        c.legend(LEGEND_SOUND if after else LEGEND_DIST, 1480, 60, 24)

    def bottom(c, t):
        c.bg(bg)
        c.heading("屋外で除夜の鐘が聞こえる人の割合（下位）", 90, 56, 60)
        for i, (k, rk, w) in enumerate((("11", 42, "埼玉"), ("12", 43, "千葉"), ("27", 44, "大阪"), ("14", 45, "神奈川"), ("13", 46, ""))):
            tt = ch.at(10, w) if w else 0
            row(c, t, 180 + i * 134, rk, k, tt, WHITE if k == "13" else BELL)

    def top(c, t):
        c.bg(bg)
        c.heading("屋外で除夜の鐘が聞こえる人の割合（上位）", 90, 56, 60)
        for i, (k, w, j) in enumerate((("19", "1位", 11), ("16", "2位", 11), ("32", "3位", 11), ("41", "佐賀", 12), ("18", "福井", 12))):
            row(c, t, 180 + i * 134, i + 1, k, ch.at(j, w), BELL)

    def row(c, t, y, rk, k, tt, col):
        a = ramp(t, tt)
        v = P[k]["out80"]
        c.text(150, y + 46, f"{rk}位", 46, SILVER, "black", "mm", a)
        c.text(460, y + 46, P[k]["name"], 54, WHITE, "bold", "rm", a)
        c.hbar(500, y, 1080, 92, v, col, grow(t, tt), track=t > tt)
        c.text(1610, y + 46, f"{v * 100:.1f}%", 60, WHITE, "black", "lm", a)

    def flip(c, t):
        c.bg(bg)
        c.heading("東京都と鹿児島県を、くらべる", 90, 56, 62)
        inn = t >= ch.at(16) - 0.2
        xs = (380, 940, 1500)
        ts = (ch.at(14), ch.at(14, "屋外で"), ch.at(16, "東京が"))
        for x, s, tt in zip(xs, ("1km以内に寺がある", "屋外で鐘が聞こえる", "家の中で鐘が聞こえる"), ts):
            c.text(x, 190, s, 40, SILVER, "bold", "mm", 1 if tt == ts[0] else ramp(t, tt))
        y0, y1 = 810, 300
        yy = lambda v: y0 - (y0 - y1) * v  # noqa: E731
        for k, col, vals in (("13", SILVER, (0.930, 0.200, 0.155)), ("46", BELL, (0.484, 0.496, 0.139))):
            for i in range(3):
                a = ramp(t, ts[i] + (0.2 if k == "13" else 0))
                up = (vals[i] > ({"13": (0.484, 0.496, 0.139), "46": (0.930, 0.200, 0.155)}[k][i]))
                if i:
                    u = grow(t, ts[i], 1.2)
                    if u > 0:
                        c.line([(xs[i - 1], yy(vals[i - 1])), (xs[i - 1] + (xs[i] - xs[i - 1]) * u, yy(vals[i - 1] + (vals[i] - vals[i - 1]) * u))], col, 10)
                c.circle(xs[i], yy(vals[i]), 17, col, a)
                lab = f"{'東京都' if k == '13' else '鹿児島県'} {vals[i] * 100:.1f}%"
                if i == 2:
                    c.text(xs[i] + 34, yy(vals[i]) + (-28 if up else 28), lab, 40, col, "black", "lm", a, 6)
                else:
                    c.text(xs[i], yy(vals[i]) + (-46 if up else 48), lab, 44, col, "black", "mm", a, 6)
        if not inn:
            c.tag(940, yy(0.496) - 118, "鹿児島県が、東京都を追い抜く", 40, WHITE, RED, ramp(t, ch.at(14, "追い抜く")))
        else:
            c.tag(1690, yy(0.155) - 124, "ほとんど並ぶ", 40, WHITE, LINE, ramp(t, ch.at(16, "ほぼ並びます")))
        c.note("音の計算は、鐘の音が 80dB の場合。", 90)

    def cases(c, t):
        ts = (ch.at(19, "東京都小金井市"), ch.at(20), ch.at(21, "沖縄県"))
        n = sum(t > x for x in ts)
        c.bg(bg)
        c.heading("鐘そのものを止める動き", 90, 60, 66)
        if n:
            c.step(n, 3)
        else:
            c.illust("joyanokane_obousan", 960, 820, 520)
            return
        for i, (who, what, whyy) in enumerate(CASES):
            y, a = 180 + i * 226, ramp(t, ts[i])
            c.rect(120, y, 1800, y + 200, PANEL, a, 16, WHITE if i == n - 1 else LINE, 3)
            c.text(170, y + 16, who, 38, SILVER, alpha=a)
            c.text(170, y + 62, what, 54, WHITE, "black", alpha=a)
            c.text(170, y + 138, whyy, 34, SILVER, alpha=a)
            c.bell(1680, y + 166, 130, SILVER if i else CARD, a)
            if i == 0:
                c.line([(1625, y + 40), (1735, y + 170)], RED_HI, 10, a)

    return [(0, sealed, MODEL), (ch.cut(1), model, f"{MODEL}  |  {CREDIT_IRA}"), (ch.cut(2), hear, MODEL), (ch.cut(6), sens, MODEL),
            (ch.cut(7), robust, MODEL), (ch.cut(8), tokyo, CREDIT_MAP), (ch.cut(10), bottom, MODEL), (ch.cut(11), top, MODEL),
            (ch.cut(13), flip, MODEL), (ch.cut(18), cases, CREDIT_IRA),
            (ch.cut(19), cases, f"{NIKKEI}  |  弁護士ドットコム「近所からの苦情で「除夜の鐘」を自粛する寺も…」（2017年12月31日）"),
            (ch.cut(20), cases, NIKKEI), (ch.cut(21), cases, "琉球新報「減りゆく除夜の鐘 沖縄県内 人手不足や騒音で」（2018年12月30日）")]


if __name__ == "__main__":
    run(8, build)
