"""音を加えると、順位がひっくり返る。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import *  # noqa: E402,F403

MODEL = "この動画の計算（寺の位置、人口、夜の騒音、建物の仮定から）"
NIKKEI = "日本経済新聞「昼間に響く「除夜の鐘」 参拝者減や「騒音」苦情で」（2018年12月27日）"
CASES = (("東京都小金井市 千手院", "2014年から、除夜の鐘を中止", "工事で鐘を移したあと、", "近隣から苦情"),
         ("静岡県牧之原市 大澤寺", "2014年から、昼間に撞く", "いったんやめて、昼に再開。", "多い年は、300人近くが集まる"),
         ("沖縄県那覇市", "2018年に、中止や短縮", "人手不足による中止や、", "小さな鐘への切り替えも"))


def build(ch):
    bg = paper_bg()
    P, J, tokyo23 = stats()["pref"], stats()["japan"], stats()["muni"]["東京23区"]
    # 語りで言う数と、描くデータが食い違ったら止める
    said = {2: [J["out90"], J["out85"], J["out95"]], 3: [J["in90"], J["in85"], J["in95"]], 8: [P["13"]["w1000"], P["13"]["out90"]],
            9: [tokyo23["out90"]], 11: [P[k]["out90"] for k in ("14", "27", "12", "11")], 12: [P[k]["out90"] for k in ("19", "16", "32")],
            13: [P[k]["out90"] for k in ("18", "41")], 15: [P["46"]["out90"]], 17: [P["13"]["in90"], P["46"]["in90"]]}
    for i, vs in said.items():
        for v in vs:
            ch.at(i, f"{v * 100:.1f}パーセント")
    assert [P[k]["rank_out90"] for k in ("13", "46", "19", "16", "32", "18", "41", "14", "27", "12", "11")] == [46, 38, 1, 2, 3, 4, 5, 45, 44, 43, 42]
    vt = MapView(35.70, 139.62, 92, cx=1230, cy=460)
    near, loud = dist_map(vt), sound_map(vt)
    vj = japan_view(1230)
    japan = sound_map(vj, "low")

    def sealed(c, t):
        c.bg(bg)
        c.rect(260, 150, 1660, 820, PANEL, 1, 22, WHITE, 4)
        c.text(960, 270, "除夜の鐘が聞こえる人の割合", 84, SILVER, "bold", "mm")
        c.text(700, 560, "東京都は 全国", 110, WHITE, "serif", "mm")
        c.rect(1110, 430, 1390, 690, SILVER, 1, 14)
        c.text(1250, 560, "？", 220, PANEL, "black", "mm")
        c.text(1480, 560, "位", 110, WHITE, "serif", "mm")

    def model(c, t):
        c.bg(bg)
        c.heading("計算し直す条件", 80, 40, 88)
        a = [ch.at(1, w) for w in ("人口密度", "夜の騒音", "建物の遮音")]
        for x, s, sub, tt in ((330, "人口密度", "街を4つに分ける", a[0]), (960, "夜の騒音", "街ごとに変える", a[1]), (1590, "建物の遮音", "街ごとに変える", a[2])):
            c.text(x, 700, s, 104, WHITE, "serif", "mm", ramp(t, tt))
            c.text(x, 820, sub, 68, SILVER, "bold", "mm", ramp(t, tt))
        for k in range(16):
            c.person(330 + (k % 4 - 1.5) * 88, 390 + (k // 4 - 1.5) * 88, 36, SILVER, ramp(t, a[0]))
        c.illust("meiwaku_bike_souon_night", 960, 530, 270, ramp(t, a[1]))
        c.illust("window_nijumado_snow", 1590, 530, 270, ramp(t, a[2]))

    def hear(c, t):
        """屋外と家の中を 1 つずつ。数を 2 つ並べると字が小さくなるので、分けて出す。"""
        c.bg(bg)
        q = t >= ch.at(4) - 0.2
        t5 = ch.at(5, "真ん中の値")
        if q and t < t5 - 0.1:
            u = ramp(t, ch.at(5, "4分の1"))
            c.heading("鐘を撞く寺が、4分の1だけなら" if t >= ch.at(5) - 0.2 else "鐘つき堂のない寺も、撞かない寺もある", 80, 40, 88)
            for i in range(4):
                c.bell(300 + i * 440, 790, 480, mix(INDOOR, CARD, u if i else 0))
            return
        ins = t >= (ch.at(5, "家の中") if q else ch.at(3)) - 0.2
        c.heading("4分の1の寺だけが撞くなら" if q else "すべての寺が鐘を撞くなら", 80, 36, 80)
        J_ = [[J[f"{k}{v}"] * 100 for v in (90, 85, 95)] for k in ("out", "in")]
        # 4 分の 1 の寺だけが撞く場合は trial/03_distance.py の値 (trial/out/gsi_summary.json)
        mid, lo, hi = (((27.4, 16.5, 41.7), (8.2, 3.3, 18.8)) if q else J_)[ins]
        col = INDOOR if ins else BELL
        tt = (ch.at(5, "家の中だと") if ins else ch.at(5, "屋外で")) if q else (ch.at(3, "真ん中") if ins else ch.at(2, "真ん中"))
        ts = tt + 1.2 if q else (ch.at(3, "11.2") if ins else ch.at(2, "33.4"))
        u, w = grow(t, tt, 1.4), grow(t, ts, 1.0)
        c.waffle(90, 160, 68, round(mid * u), col, round(mid * u + (hi - mid) * w))
        c.text(850, 215, "家の中で聞こえる日本人" if ins else "屋外で聞こえる日本人", 84, WHITE, "bold", "lm")
        c.quiz(t, tt, 836, 560, f"{mid:.1f}", "%", 320, col, unit_size=130)
        c.number(846, 800, f"{lo:.1f}〜{hi:.1f}", "%", 160, WHITE, ramp(t, ts), pre="幅")
        c.note("日本人を100人とした図。薄い色は、幅の上の端まで", 90, 880)

    def sens(c, t):
        c.bg(bg)
        c.heading("仮定を変えると、全国の割合は？", 80, 36, 80)
        x0, w = 230, 1460
        c.text(90, 180, "屋外で除夜の鐘が聞こえる日本人", 60, SILVER, "bold", "lm")
        for k in range(0, 101, 20):
            x = x0 + w * k / 100
            c.line([(x, 230), (x, 580)], CARD, 3)
            c.text(x, 620, f"{k}%", 56, SILVER, "bold", "mm")
        t1 = ch.at(6, "屋外で")
        u = grow(t, t1, 1.6)
        for y, lab, lo, hi in ((236, "鐘85dB", 20, 54), (352, "鐘90dB", 31, 71), (468, "鐘95dB", 47, 85)):  # trial/08_sensitivity.py
            mid = (lo + hi) / 2
            if t < t1:
                c.rect(x0, y, x0 + w, y + 104, CARD, 1, 14)
                c.text(x0 + w / 2, y + 52, f"{lab}  ？", 68, SILVER, "black", "mm")
            a, b = mid - (mid - lo) * u, mid + (hi - mid) * u
            c.rect(x0 + w * a / 100, y, x0 + w * b / 100, y + 104, BELL, ramp(t, t1), 14)
            c.text(x0 + w * mid / 100, y + 52, lab, 68, PANEL, "black", "mm", ramp(t, t1 + 0.5))
        if t < ch.at(6, "2割台"):
            c.text(960, 750, "？割台〜？割台", 170, MUTED, "black", "mm", 1, 5)
        c.text(960, 750, "2割台〜8割台", 170, WHITE, "black", "mm", ramp(t, ch.at(6, "2割台")), 5)
        c.note("街を分ける人口密度の区切りを、半分から2倍まで変えた計算", 960, 880, anchor="mm")

    def robust(c, t):
        c.bg(bg)
        c.heading("仮定を変えると、動く物と動かない物", 80, 36, 84)
        c.rect(70, 200, 930, 830, PANEL, 1, 18, LINE, 3)
        c.text(500, 300, "大きく動く", 76, SILVER, "bold", "mm")
        c.text(500, 480, "全国の割合", 120, WHITE, "serif", "mm")
        c.hbar(140, 600, 720, 90, 0.85, BELL)
        c.rect(140, 600, 140 + 720 * 0.2, 690, CARD, 1, 6)
        c.text(500, 760, "2割台〜8割台", 84, BELL, "black", "mm")
        t1 = ch.at(7, "東京都の順位")
        c.rect(990, 200, 1850, 830, PANEL, 1, 18, WHITE, 5)
        c.text(1420, 300, "ほとんど動かない", 76, SILVER, "bold", "mm")
        if t < t1:
            c.text(1420, 570, "？", 340, MUTED, "black", "mm")
        c.text(1420, 520, "東京都の", 120, WHITE, "serif", "mm", ramp(t, t1))
        c.text(1420, 680, "順位", 170, WHITE, "serif", "mm", ramp(t, t1))

    def tokyo(c, t):
        t1, t2, t3, t4 = ch.at(8, "夜の騒音"), ch.at(8, "19.4"), ch.at(9), ch.at(9, "全国46位")
        c.wipe(near, loud, W * ease((t - t1) / 2.2))
        c.shade("l", 1100, 0.95)
        c.heading("東京都", 90, 36, 120)
        after = t > t1 + 0.6
        out_ = f"{P['13']['out90'] * 100:.1f}"
        if t < t2 - 0.4:
            c.text(94, 230, "1km以内に寺がある人", 72, SILVER)
            c.number(84, 560, "93.0", "%", 280, TEMPLE, unit_size=110)
            c.text(90, 700, "全国6位", 160, WHITE, "black", "lm", ramp(t, ch.at(8, "全国6位")))
        elif t < t3 - 0.2:
            v = 93 + (P["13"]["out90"] * 100 - 93) * grow(t, t2 - 0.4, 1.2)
            c.text(94, 230, "屋外で鐘が聞こえる人", 72, SILVER)
            c.number(84, 560, f"{v:.1f}", "%", 280, BELL, unit_size=110)
            c.text(90, 700, "5人に1人", 160, WHITE, "black", "lm", ramp(t, ch.at(8, "およそ5人")))
        else:
            c.text(94, 215, f"屋外で聞こえる人 {out_}%", 72, WHITE, "bold")
            c.text(94, 318, "東京23区だけなら", 64, SILVER)
            c.number(86, 556, f"{tokyo23['out90'] * 100:.1f}", "%", 190, BELL, ramp(t, ch.at(9, "17.6")))
            a = ramp(t, t4)
            c.rect(80, 592, 830, 784, RED, a, 16)
            c.text(455, 688, "全国46位", 164, WHITE, "black", "mm", a)
            c.text(94, 850, "仮定を変えても 45〜47位", 72, WHITE, "bold", "lm", ramp(t, ch.at(10, "45位")), 4)
        c.legend(LEGEND_SOUND if after else LEGEND_DIST, 1230 if after else 1430, 30, "" if after else DIST_TITLE)

    def order(c, t, head, rows):
        c.bg(bg)
        c.heading(head, 80, 36, 72)
        c.ranks(t, [(f"{rk}位", P[k]["name"], P[k]["out90"], f"{P[k]['out90'] * 100:.1f}", "%", tt, WHITE if k == "13" else BELL) for rk, k, tt in rows], y=140, pitch=152)

    def bottom(c, t):
        order(c, t, "屋外で除夜の鐘が聞こえる人（下位）", [(rk, k, ch.at(11, w) if w else 0) for k, rk, w in
              (("11", 42, "埼玉"), ("12", 43, "千葉"), ("27", 44, "大阪"), ("14", 45, "神奈川"), ("13", 46, ""))])

    def top(c, t):
        order(c, t, "屋外で除夜の鐘が聞こえる人（上位）", [(i + 1, k, ch.at(j, w)) for i, (k, w, j) in
              enumerate((("19", "1位", 12), ("16", "2位", 12), ("32", "3位", 12), ("18", "福井", 13), ("41", "佐賀", 13)))])

    def flip(c, t):
        c.bg(bg)
        inn = t >= ch.at(17) - 0.2
        names = {"13": "東京都", "46": "鹿児島県"}
        cols = {"13": SILVER, "46": BELL}
        if inn:
            c.heading("窓を閉めた家の中で聞こえる人", 80, 36, 84)
            for i, k in enumerate(("13", "46")):
                y, v, tt = 190 + i * 250, P[k]["in90"], ch.at(17, names[k])
                c.text(420, y + 90, names[k], 84, WHITE, "bold", "rm")
                c.hbar(460, y + 15, 760, 150, v / 0.2, cols[k], grow(t, tt))
                c.quiz(t, tt, 1260, y + 170, f"{v * 100:.1f}", "%", 230)
            c.tag(960, 765, "この順番は、仮定しだいで入れ替わる", 80, WHITE, RED_HI, ramp(t, ch.at(18)))
            return
        c.heading("東京都と鹿児島県を、くらべる", 80, 36, 76)
        xs, ts = (590, 1230), (0, ch.at(15, "屋外で"))
        c.text(xs[0], 165, "1km以内に寺がある", 64, SILVER, "bold", "mm")
        c.text(1500, 165, "屋外で鐘が聞こえる", 64, SILVER, "bold", "mm")
        if t < ts[1]:
            c.text(1500, 480, "？", 340, MUTED, "black", "mm")
        yy = lambda v: 790 - 470 * v  # noqa: E731
        for k in ("13", "46"):
            v0, v1, u = P[k]["w1000"], P[k]["out90"], grow(t, ts[1], 1.2)
            a0, a1 = 1, ramp(t, ts[1] + 0.3)
            if u > 0:
                c.line([(xs[0], yy(v0)), (xs[0] + (xs[1] - xs[0]) * u, yy(v0 + (v1 - v0) * u))], cols[k], 12)
            c.circle(xs[0], yy(v0), 20, cols[k], a0)
            c.circle(xs[1], yy(v1), 20, cols[k], a1)
            c.text(540, yy(v0) - 84, names[k], 72, cols[k], "bold", "rm", a0)
            c.number(540, yy(v0) + 62, f"{v0 * 100:.1f}", "%", 130, WHITE, a0, "r", 64)
            if k == "46":
                c.text(1290, yy(v1) - 146, names[k], 72, cols[k], "bold", "lm", a1)
                c.number(1280, yy(v1) + 50, f"{v1 * 100:.1f}", "%", 190, WHITE, a1)
            else:
                c.text(1290, yy(v1) + 10, names[k], 72, cols[k], "bold", "lm", a1)
                c.number(1530, yy(v1) + 55, f"{v1 * 100:.1f}", "%", 110, WHITE, a1, unit_size=56)
        c.tag(960, 852, "鹿児島県が、東京都を追い抜く", 76, WHITE, RED_HI, ramp(t, ch.at(15, "追い抜く")))

    def cases(c, t):
        ts = (ch.cut(20), ch.cut(21), ch.cut(22))
        n = sum(t >= x for x in ts)
        c.bg(bg)
        c.heading("鐘そのものを止める動き", 80, 40, 84)
        if not n:
            c.illust("joyanokane_obousan", 960, 840, 520)
            return
        c.step(n, 3)
        who, what, why1, why2 = CASES[n - 1]
        t0 = ts[n - 1]
        c.rect(80, 180, 1840, 890, PANEL, 1, 18, LINE, 3)
        c.text(140, 270, who, 76, SILVER, "bold", "lm")
        c.text(130, 430, what, 108, WHITE, "black", "lm", ramp(t, t0 + 1.0))
        c.text(140, 620, why1, 76, WHITE, "bold", "lm", ramp(t, t0 + 1.8))
        c.text(140, 740, why2, 76, WHITE, "bold", "lm", ramp(t, t0 + 2.4))
        c.bell(1660, 850, 290, SILVER if n > 1 else CARD)
        if n == 1:
            c.line([(1530, 580), (1790, 850)], RED_HI, 16)

    return [(0, sealed, MODEL), (ch.cut(1), model, f"{MODEL}  |  {CREDIT_IRA}"), (ch.cut(2), hear, MODEL + "  |  真ん中は、鐘の音が鐘から5mで90dBの場合。幅は85〜95dB"), (ch.cut(6), sens, MODEL),
            (ch.cut(7), robust, MODEL), (ch.cut(8), tokyo, CREDIT_MAP), (ch.cut(11), bottom, MODEL), (ch.cut(12), top, MODEL),
            (ch.cut(14), flip, MODEL), (ch.cut(19), cases, CREDIT_IRA),
            (ch.cut(20), cases, f"{NIKKEI}  |  弁護士ドットコム「近所からの苦情で「除夜の鐘」を自粛する寺も…」（2017年12月31日）"),
            (ch.cut(21), cases, NIKKEI), (ch.cut(22), cases, "琉球新報「減りゆく除夜の鐘 沖縄県内 人手不足や騒音で」（2018年12月30日）")]


if __name__ == "__main__":
    run(8, build)
