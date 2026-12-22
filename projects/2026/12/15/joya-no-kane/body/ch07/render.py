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
    vc = MapView(26.31, 127.80, 52, cx=1420, cy=470)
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
        c.shade("l", 860, 0.95)
        t1, t2, t3 = ch.at(1, "87か寺"), ch.at(2, "27.8"), ch.at(2, "1754")
        c.heading("日本で最も寺から遠い県", 90, 64, 60)
        c.heading("沖縄県", 90, 150, 110, ramp(t, ch.at(0, "沖縄県")))
        c.text(94, 330, "県内の寺の数", 36, SILVER, alpha=ramp(t, t1))
        c.number(88, 476, "87", "か寺", 120, WHITE, ramp(t, t1))
        c.text(420, 456, "全国の約0.1%", 38, SILVER, "bold", "ls", ramp(t, ch.at(1, "0.1")))
        c.text(94, 520, "1km以内に寺がある人", 36, SILVER, alpha=ramp(t, t2))
        c.number(88, 666, "27.8", "%", 120, WHITE, ramp(t, t2))
        c.text(94, 708, "最寄りの寺までの距離（中央値）", 36, SILVER, alpha=ramp(t, t3))
        c.number(88, 854, "1,754", "m", 120, WHITE, ramp(t, t3))
        c.legend(LEGEND_DIST, 1430, 660, 24)

    def ranking(c, t):
        tt = [ch.at(3, "1位"), ch.at(4), ch.at(4, "3位"), ch.at(4, "4位"), ch.at(5, "江東区")]
        c.bg(central)
        c.shade("l", 1130, 0.96)
        n = sum(t > x for x in tt)
        c.heading("寺から2km以上離れて暮らす人", 90, 60, 58)
        c.step(n, 5, "市区町村")
        for i, (name, v, la, lo, _) in enumerate(CITIES):
            y, a = 180 + i * 134, ramp(t, tt[i])
            koto_ = i == 4
            c.text(120, y + 45, f"{i + 1}位", 42, SILVER, "black", "mm", a)
            c.text(400, y + 45, name, 50, WHITE, "bold", "rm", a)
            c.hbar(430, y, 420, 90, v / 112357, WHITE if koto_ else SILVER, grow(t, tt[i]), track=t > tt[i])
            c.text(875, y + 45, f"{v / 10000:.1f}万人", 46, WHITE, "black", "lm", a, 5)
            if not koto_:
                x, yy = vc.p(la, lo)
                c.tag(x, yy, name, 28, WHITE, LINE, a)
        if t > tt[4]:
            c.text(1500, 780, "5位は、東京の自治体", 50, WHITE, "serif", "mm", ramp(t, tt[4]), 6)

    def koto_ku(c, t):
        t7 = ch.at(7)
        if t < t7 - 0.2:
            c.photo("toyosu", t, ch.cut(6), t7 - ch.cut(6), zoom=(1.0, 1.06), dark=0.8)
            c.shade("l", 1000, 0.85)
            c.heading("東京都江東区", 90, 110, 96)
            c.text(94, 270, "寺から2km以上離れて暮らす人", 42, WHITE, alpha=ramp(t, ch.at(6, "およそ6万人")), stroke=5)
            c.number(86, 502, "約6万", "人", 180, WHITE, ramp(t, ch.at(6, "およそ6万人")))
            c.text(94, 556, "区民の11.5%", 60, SILVER, alpha=ramp(t, ch.at(6, "11.5")), stroke=5)
            return
        c.bg(koto)
        c.dots(kpts, 6, None, WHITE)
        for n, la, lo in (("豊洲", 35.6535, 139.797), ("有明", 35.634, 139.793), ("東雲", 35.6445, 139.808)):
            x, y = vb.p(la, lo)
            c.tag(x, y, n, 36, WHITE, WHITE, ramp(t, ch.at(7, n)))
        c.shade("l", 560, 0.9)
        c.heading("江東区の", 90, 80, 66)
        c.heading("寺から遠い場所は、", 90, 170, 56)
        c.heading("湾岸の埋立地", 90, 250, 66, ramp(t, ch.at(7, "埋立地")))
        c.tag(90, 420, "白い点: 寺", 30, WHITE, anchor="l")
        c.legend(LEGEND_DIST, 90, 480, 24)

    def bay_(c, t):
        c.bg(bay)
        c.dots(tpts, 3.2, None, WHITE)
        for n, v, la, lo, tt, dx, dy in (("千葉市美浜区", "14.6%", 35.638, 140.063, ch.at(8, "千葉市"), 30, 175), ("浦安市", "67.1%", 35.647, 139.905, ch.at(9), 0, 200)):
            x, y = vt.p(la, lo)
            a = ramp(t, tt)
            c.line([(x, y), (x + dx, y + dy - 60)], WHITE, 4, a)
            c.circle(x, y, 13, WHITE, a)
            c.rect(x + dx - 190, y + dy - 62, x + dx + 190, y + dy + 96, PANEL, a * 0.95, 14, WHITE, 3)
            c.text(x + dx, y + dy - 26, n, 36, WHITE, "bold", "mm", a)
            c.text(x + dx, y + dy + 44, v, 84, WHITE, "black", "mm", a)
        c.shade("t", 250, 0.92)
        c.heading("東京湾岸で、1km以内に寺がある人の割合", 90, 56, 60)
        c.tag(90, 180, "白い点: 寺", 30, WHITE, anchor="l")
        c.legend(LEGEND_DIST, 90, 660, 24)

    def takizawa(c, t):
        c.bg(iwate)
        c.dots(ipts, 5, None, WHITE)
        x, y = vi.p(39.735, 141.077)
        a = ramp(t, ch.at(10, "滝沢市"))
        c.tag(x - 40, y - 60, "滝沢市", 38, WHITE, WHITE, a)
        x2, y2 = vi.p(39.70, 141.152)
        c.tag(x2 + 60, y2 + 50, "盛岡市", 34, SILVER, LINE)
        c.shade("l", 820, 0.95)
        c.heading("岩手県滝沢市", 90, 90, 84)
        c.text(94, 215, "盛岡市のベッドタウン", 40, SILVER)
        t1 = ch.at(10, "寺から2キロ")
        c.text(94, 330, "寺から2km以上離れて暮らす人", 38, SILVER, alpha=ramp(t, t1))
        c.number(88, 526, "4.4万", "人", 150, WHITE, ramp(t, t1))
        c.text(94, 578, "市民の78.5%", 60, WHITE, alpha=ramp(t, ch.at(10, "78.5")))
        c.legend(LEGEND_DIST, 90, 710, 24)

    def why(c, t):
        c.photo("toyosu_wide", t, ch.cut(11), ch.cut(12) - ch.cut(11), zoom=(1.0, 1.08), dark=0.62)
        a, b = ramp(t, ch.at(11, "江戸時代以前")), ramp(t, ch.at(11, "海を埋め立てて"))
        c.rect(110, 230, 910, 560, PANEL, a * 0.92, 18, TEMPLE, 4)
        c.text(510, 320, "江戸時代以前からの街や集落", 48, WHITE, "bold", "mm", a)
        c.text(510, 450, "寺が多い", 100, TEMPLE, "serif", "mm", a)
        c.rect(1010, 230, 1810, 560, PANEL, b * 0.92, 18, LINE, 4)
        c.text(1410, 320, "埋立地と、新しい住宅地", 48, WHITE, "bold", "mm", b)
        c.text(1410, 450, "寺がほとんどない", 88, WHITE, "serif", "mm", ramp(t, ch.at(11, "寺がほとんど")))
        c.tag(90, 850, "東京都江東区の豊洲", 28, anchor="l")

    FAR = [("沖縄県 南大東村", "約306", 25.82, 131.245, (250, 40)), ("東京都 小笠原村", "約223", 24.778, 141.32, (-60, -110)),
           ("鹿児島県 十島村", "約120", 29.455, 129.598, (300, -50))]

    def farthest(c, t):
        c.bg(far)
        tt = [ch.at(12, "沖縄県"), ch.at(13, "東京都"), ch.at(13, "鹿児島県"), ch.at(14, "北海道の新得町")]
        n = sum(t > x for x in tt[:3])
        for i, (name, km, la, lo, (dx, dy)) in enumerate(FAR):
            x, y = vf.p(la, lo)
            c.circle(x, y, 13, WHITE, ramp(t, tt[i]))
            c.text(x + (24 if dx > 0 else -24), y + 4, name.split()[1], 32, WHITE, "bold", "lm" if dx > 0 else "rm", ramp(t, tt[i]), 5)
        x, y = vf.p(43.509, 143.148)
        c.circle(x, y, 13, WHITE, ramp(t, tt[3]))
        c.text(x + 24, y + 30, "新得町", 32, WHITE, "bold", "lm", ramp(t, tt[3]), 5)
        c.shade("l", 860, 0.95)
        c.heading("人が住む所で、最も寺から遠い", 90, 60, 54)
        if t < tt[3] - 0.2:
            c.step(n, 3)
        for i, (name, km, *_) in enumerate(FAR):
            y, a = 180 + i * 165, ramp(t, tt[i])
            c.text(94, y, name, 40, SILVER, alpha=a)
            c.number(90, y + 143, km, "km", 96, WHITE, a)
        a = ramp(t, tt[3])
        c.line([(94, 676), (720, 676)], LINE, 3, a)
        c.text(94, 694, "本土4島に限ると、北海道 新得町", 38, SILVER, alpha=a)
        c.number(90, 840, "約31", "km", 96, WHITE, a)

    return [(0, okinawa_pref, f"{CREDIT_MAP}  |  {BUNKA}"), (ch.cut(3), ranking, CREDIT_MAP),
            (ch.cut(6), koto_ku, f"{photo_credit('toyosu')}  |  {CREDIT_MAP}"), (ch.cut(8), bay_, CREDIT_MAP), (ch.cut(10), takizawa, CREDIT_MAP),
            (ch.cut(11), why, photo_credit("toyosu_wide")), (ch.cut(12), farthest, CREDIT_MAP)]


if __name__ == "__main__":
    run(7, build)
