"""日本で最も寺から遠い場所。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import *  # noqa: E402,F403

BUNKA = "寺の数: 文化庁 宗教統計調査（令和6年度）"
CALC = f"{CREDIT_GSI}  |  {CREDIT_POP}"
CITIES = [("うるま市", 112357, 26.379, 127.858, "うるま市"), ("浦添市", 82954, 26.246, 127.722, "浦添市"), ("宜野湾市", 78656, 26.282, 127.778, "宜野湾市"),
          ("沖縄市", 73874, 26.334, 127.806, "沖縄市"), ("江東区", 60004, 35.65, 139.80, "")]


def build(ch):
    bg = paper_bg()
    vo = MapView(26.42, 127.86, 200, cx=1330, cy=470)
    okinawa = dist_map(vo, min_px=2)
    vc = MapView(26.3125, 127.79, 62, cx=1610, cy=470)
    central = dist_map(vc)
    vb = MapView(35.665, 139.815, 16, cx=1240, cy=440)
    koto = dist_map(vb)
    kpts = temple_points(vb)
    vt = MapView(35.655, 139.93, 46, cx=1160, cy=420)
    bay = dist_map(vt)
    tpts = temple_points(vt)
    vi = MapView(39.76, 141.10, 46, cx=1300, cy=450)
    iwate = dist_map(vi)
    ipts = temple_points(vi)
    vf = MapView(34.9, 136.4, 5100, cx=1230, cy=450)
    far = base_map(vf, "low")

    def okinawa_pref(c, t):
        c.bg(okinawa)
        c.shade("l", 1000, 0.95)
        t1, t2, t3 = ch.at(1, "87か寺"), ch.at(2, "27.8"), ch.at(2, "1754")
        c.heading("最も寺から遠い県は", 90, 60, 68)
        if t < ch.at(0, "沖縄県"):
            c.heading("？", 720, 30, 104, color=MUTED)
        c.heading("沖縄県", 720, 30, 104, ramp(t, ch.at(0, "沖縄県")))
        for lab, v, u, tt, y in (("県内の寺の数", "87", "か寺", t1, 190), ("1km以内に寺がある人", "27.8", "%", t2, 440), ("いちばん近い寺まで（中央値）", "1,754", "m", t3, 684)):
            c.text(94, y, lab, 56, SILVER)
            c.quiz(t, tt, 88, y + 194, v, u, 160)
        c.text(520, 384, "全国の約0.1%", 60, SILVER, "bold", "ls", ramp(t, ch.at(1, "0.1")))
        c.legend(LEGEND_DIST, 1430, 600, DIST_TITLE)

    def ranking(c, t):
        tt = [ch.at(3, "1位"), ch.at(4), ch.at(4, "3位"), ch.at(4, "4位"), ch.at(5, "江東区")]
        c.bg(central)
        c.shade("l", 1400, 0.96)
        c.heading("寺から2km以上離れて暮らす人", 80, 36, 72)
        c.step(sum(t > x for x in tt), 5)
        for i, (name, v, la, lo, _) in enumerate(CITIES):
            if i < 4:
                x, yy = vc.p(la, lo)
                c.tag(x + (-80 if i == 0 else 0), yy, name, 56, WHITE, LINE, ramp(t, tt[i]))
        c.ranks(t, [(f"{i + 1}位", name, v, f"{v / 10000:.1f}", "万人", tt[i], WHITE if i == 4 else SILVER) for i, (name, v, *_) in enumerate(CITIES)],
                y=150, pitch=148, bar=(490, 760), full=112357, rank_x=120)
        c.tag(1590, 850, "5位は、東京都", 72, WHITE, RED_HI, ramp(t, tt[4]))

    def koto_ku(c, t):
        t7 = ch.at(7)
        if t < t7 - 0.2:
            c.photo("toyosu", t, ch.cut(6), t7 - ch.cut(6), zoom=(1.0, 1.06), dark=0.72)
            c.shade("l", 1250, 0.88)
            c.heading("東京都江東区", 90, 50, 120)
            c.text(94, 230, "寺から2km以上離れて暮らす人", 72, WHITE, alpha=ramp(t, ch.at(6, "およそ6万人")), stroke=5)
            c.number(86, 555, "6万", "人", 260, WHITE, ramp(t, ch.at(6, "およそ6万人")), pre="約")
            a = ramp(t, ch.at(6, "11.5"))
            c.text(94, 610, "区民に占める割合", 64, SILVER, alpha=a, stroke=5)
            c.number(86, 860, "11.5", "%", 200, WHITE, a)
            return
        c.bg(koto)
        c.dots(kpts, 7, None, WHITE)
        for n, la, lo in (("豊洲", 35.6535, 139.797), ("有明", 35.634, 139.793), ("東雲", 35.6445, 139.808)):
            x, y = vb.p(la, lo)
            c.tag(x, y, n, 60, WHITE, WHITE, ramp(t, ch.at(7, n)))
        c.shade("l", 700, 0.93)
        c.heading("江東区の", 90, 50, 80)
        c.heading("寺から遠い所は", 90, 160, 72)
        c.heading("湾岸の埋立地", 90, 270, 92, ramp(t, ch.at(7, "埋立地")))
        c.text(94, 480, "白い点: 寺", 60, WHITE, "bold", "lm", 1, 4)
        c.legend(LEGEND_DIST, 90, 560, DIST_TITLE)

    def bay_(c, t):
        c.bg(bay)
        c.dots(tpts, 3.2, None, WHITE)
        for n, v, la, lo, tt, cx in (("千葉市美浜区", "14.6", 35.638, 140.063, ch.at(8, "千葉市"), 1610), ("浦安市", "67.1", 35.647, 139.905, ch.at(9), 1010)):
            x, y = vt.p(la, lo)
            a = ramp(t, tt)
            c.line([(x, y), (cx, 570)], WHITE, 5, a)
            c.circle(x, y, 15, WHITE, a)
            c.rect(cx - 285, 560, cx + 285, 870, PANEL, a * 0.95, 14, WHITE, 3)
            c.text(cx, 625, n, 68, WHITE, "bold", "mm", a)
            c.number(cx, 830, v, "%", 190, WHITE, a, "m")
        c.shade("t", 300, 0.94)
        c.heading("東京湾岸で、1km以内に寺がある人", 80, 36, 80)
        c.text(90, 190, "白い点: 寺", 60, WHITE, "bold", "lm", 1, 4)
        c.legend(LEGEND_DIST, 60, 560, DIST_TITLE)

    def takizawa(c, t):
        c.bg(iwate)
        c.dots(ipts, 5, None, WHITE)
        x, y = vi.p(39.735, 141.077)
        c.tag(x, y - 60, "滝沢市", 64, WHITE, WHITE, ramp(t, ch.at(10, "滝沢市")))
        x2, y2 = vi.p(39.70, 141.152)
        c.tag(x2 + 40, y2 + 70, "盛岡市", 60, SILVER, LINE)
        c.shade("l", 1000, 0.95)
        c.heading("岩手県滝沢市", 90, 40, 104)
        c.text(94, 190, "盛岡市のベッドタウン", 64, SILVER)
        t1, t2 = ch.at(10, "4万4000人"), ch.at(10, "78.5")
        c.text(94, 310, "寺から2km以上離れて暮らす人", 60, SILVER)
        c.quiz(t, t1, 86, 570, "4.4万", "人", 220)
        c.text(94, 630, "市民に占める割合", 60, SILVER)
        c.quiz(t, t2, 86, 870, "78.5", "%", 200)
        c.legend(LEGEND_DIST, 1430, 30, DIST_TITLE)

    def why(c, t):
        c.photo("toyosu_wide", t, ch.cut(11), ch.cut(12) - ch.cut(11), zoom=(1.0, 1.08), dark=0.62)
        a, b = ramp(t, ch.at(11, "江戸時代以前")), ramp(t, ch.at(11, "海を埋め立てて"))
        c.rect(70, 180, 930, 620, PANEL, a * 0.92, 18, TEMPLE, 4)
        c.text(500, 290, "江戸時代以前からの街", 72, WHITE, "bold", "mm", a)
        c.text(500, 470, "寺が多い", 150, TEMPLE, "serif", "mm", a)
        c.rect(990, 180, 1850, 620, PANEL, b * 0.92, 18, LINE, 4)
        c.text(1420, 290, "埋立地と新しい住宅地", 72, WHITE, "bold", "mm", b)
        c.text(1420, 470, "寺がほとんどない", 100, WHITE, "serif", "mm", ramp(t, ch.at(11, "寺がほとんど")))
        c.tag(90, 850, "写真は、東京都江東区の豊洲", 56, anchor="l")

    FAR = [("沖縄県 南大東村", "306", 25.82, 131.245), ("東京都 小笠原村", "223", 24.778, 141.32), ("鹿児島県 十島村", "120", 29.455, 129.598)]

    def farthest(c, t):
        c.bg(far)
        tt = [ch.at(12, "沖縄県"), ch.at(13, "東京都"), ch.at(13, "鹿児島県"), ch.at(14, "北海道の新得町")]
        t4 = ch.cut(14)
        last = t >= t4
        marks = [(name.split()[1], la, lo, tt[i]) for i, (name, _, la, lo) in enumerate(FAR)] + [("新得町", 43.509, 143.148, tt[3])]
        for name, la, lo, ta in marks:
            x, y = vf.p(la, lo)
            c.circle(x, y, 15, WHITE, ramp(t, ta))
            c.text(x + 28, y + (30 if name == "新得町" else 0), name, 60, WHITE, "bold", "lm", ramp(t, ta), 5)
        c.shade("l", 960, 0.95)
        if last:
            c.heading("本土4島に限ると", 90, 90, 84)
            c.text(94, 260, "寺から最も遠いのは", 72, SILVER)
            a = ramp(t, tt[3])
            if t < tt[3]:
                c.text(90, 380, "？", 116, MUTED, "serif", "la", 1, 5)
            c.text(90, 380, "北海道 新得町", 116, WHITE, "serif", "la", a, 5)
            c.quiz(t, ch.at(14, "およそ31"), 86, 760, "31", "km", 280, pre="約")
            return
        c.heading("寺から最も遠い、人の住む所", 90, 36, 64)
        c.step(sum(t > x for x in tt[:3]), 3)
        for i, (name, km, *_) in enumerate(FAR):
            y = 150 + i * 252
            c.text(94, y, name if t >= tt[i] else f"{i + 1}番目に遠い所", 68, SILVER)
            c.quiz(t, tt[i], 86, y + 228, km, "km", 190, pre="約")

    return [(0, okinawa_pref, f"{CREDIT_MAP}  |  {BUNKA}"), (ch.cut(3), ranking, CREDIT_MAP),
            (ch.cut(6), koto_ku, f"{photo_credit('toyosu')}  |  {CREDIT_MAP}"), (ch.cut(8), bay_, CREDIT_MAP), (ch.cut(10), takizawa, CREDIT_MAP),
            (ch.cut(11), why, photo_credit("toyosu_wide")), (ch.cut(12), farthest, CREDIT_MAP)]


if __name__ == "__main__":
    run(7, build)
