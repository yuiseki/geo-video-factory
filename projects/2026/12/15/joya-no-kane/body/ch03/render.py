"""日本に寺はいくつあるのか。"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import *  # noqa: E402,F403

BUNKA = "寺の数: 文化庁 宗教統計調査（令和6年度）"
OSM = "© OpenStreetMap contributors"
GRAY = SILVER


def build(ch):
    bg = paper_bg()
    P = stats()["pref"]
    vj = japan_view(1230)
    jp = base_map(vj, "low")
    north = temple_points(vj, order="north")
    vz = MapView(35.0040, 135.7700, 5.4, cx=960, cy=460)
    m = mesh()
    p = m["pop"]
    code = np.where(p >= 1200, 4, np.where(p >= 600, 3, np.where(p >= 200, 2, np.where(p > 0, 1, 0)))).astype(np.uint8)
    shades = [mix(BG, SILVER, u) for u in (0.14, 0.26, 0.40, 0.56)]
    zoom = mesh_map(base_map(vz), vz, code, shades)
    zpts = temple_points(vz)

    def total(c, t):
        c.bg(bg)
        t1, t2 = ch.at(1, "7万6484"), ch.at(2, "県ごと")
        if t < ch.cut(1):
            c.illust("joyanokane", 960, 840, 400)
            c.text(960, 180, "日本の寺は、どこに、いくつある？", 108, WHITE, "serif", "mm", 1, 6)
            return
        c.text(960, 110, "日本の寺（仏教系寺院）の数", 80, WHITE, "serif", "mm", 1, 5)
        if t > t1 - 0.6:
            c.number(960, 430, f"{int(76484 * grow(t, t1 - 0.6, 1.8)):,}", "か寺", 300, WHITE, 1, "m", 100)
        c.text(960, 545, "文化庁 宗教統計調査 令和6年度", 56, SILVER, "bold", "mm")
        a = ramp(t, t2)
        if a:
            for i, k in enumerate(("26", "27", "13")):
                x = 80 + i * 600
                c.rect(x, 610, x + 560, 750, CARD, a, 12)
                c.text(x + 30, 680, P[k]["name"], 68, SILVER, "bold", "lm", a)
                c.text(x + 530, 680, f"{P[k]['official']:,}", 100, WHITE, "black", "rm", a)
            c.text(960, 830, "分かるのは、県ごとの合計だけ", 72, WHITE, "bold", "mm", ramp(t, ch.at(2, "1つ1つ")))

    def symbol(c, t):
        c.bg(bg)
        c.heading("地図記号から、寺の場所を拾う", 80, 36, 76)
        c.rect(110, 200, 610, 700, PAPER, 1, 18)
        c.text(360, 450, "卍", 370, PANEL, "bold", "mm")
        c.text(360, 790, "地図記号「寺院」", 68, WHITE, "bold", "mm")
        a, b = ramp(t, ch.at(3, "国土地理院")), ramp(t, ch.at(3, "地理院地図"))
        c.text(740, 270, "国土地理院の", 72, SILVER, alpha=a)
        c.text(740, 380, "地理院地図Vector", 116, WHITE, "black", alpha=b)
        c.text(740, 580, "点や線のデータで", 72, SILVER, alpha=b)
        c.text(740, 680, "公開されている地図", 72, SILVER, alpha=b)

    def light(c, t):
        c.bg(jp)
        u = clamp((t - ch.at(4)) / 5.6)
        c.dots(north, 1.0, len(north.x) * u, TEMPLE)
        c.heading("地図から拾えた寺", 90, 130, 84)
        c.number(84, 450, f"{int(66285 * u):,}", "か寺", 190, WHITE)
        c.text(94, 510, "青い点1つが、寺1つ", 64, TEMPLE)
        c.note("沖縄県は、この図の外", 94)

    def compare(c, t):
        c.bg(bg)
        c.heading("文化庁の統計とくらべる", 80, 36, 76)
        x0, w, t0 = 90, 800, ch.cut(5)
        c.text(x0, 150, "文化庁の統計", 60, SILVER)
        c.hbar(x0, 240, w, 100, 1.0, GRAY, grow(t, t0 + 0.2))
        c.text(x0 + 24, 290, "76,484", 84, PANEL, "black", "lm")
        c.text(x0, 370, "地理院の地図記号", 60, TEMPLE)
        c.hbar(x0, 460, w, 100, 66285 / 76484, TEMPLE, grow(t, t0 + 0.6))
        c.text(x0 + 24, 510, "66,285", 84, PANEL, "black", "lm", ramp(t, t0 + 0.9))
        a = ramp(t, ch.at(5, "86.7"))
        c.number(x0, 800, "86.7", "%", 240, WHITE, a)
        c.text(x0 + 4, 830, "の寺を拾えた", 60, SILVER, alpha=a)
        t1 = ch.at(5, "都道府県ごと")
        a = ramp(t, t1)
        gx, gy, gw = 1090, 800, 640
        q = lambda n: (math.log10(n) - 1.5) / 2.3  # noqa: E731
        c.line([(gx, gy - gw), (gx, gy), (gx + gw, gy)], LINE, 3, a)
        c.line([(gx, gy), (gx + gw, gy - gw)], LINE, 2, a)
        c.text(gx + gw / 2, gy + 50, "文化庁の統計の数 →", 56, SILVER, "bold", "mm", a)
        c.text(gx + 24, gy - gw + 40, "↑ 地図記号の数", 56, SILVER, "bold", "lm", a)
        c.text(gx + 24, gy - gw + 120, "点1つが1県", 56, TEMPLE, "bold", "lm", a)
        for i, k in enumerate(sorted(P, key=lambda k: P[k]["official"])):
            c.circle(gx + gw * q(P[k]["official"]), gy - gw * q(P[k]["gsi"]), 11, TEMPLE, ramp(t, t1 + 0.3 + i * 0.03))
        a = ramp(t, ch.at(5, "0.987"))
        c.text(gx + gw + 120, gy - 230, "相関係数", 64, SILVER, "bold", "rm", a, 5)
        c.text(gx + gw + 120, gy - 40, "0.987", 160, WHITE, "black", "rs", a, 6)

    def osm(c, t):
        c.bg(bg)
        b = t >= ch.at(7) - 0.2
        if not b:
            c.heading("だれでも編集できる地図では？", 80, 36, 76)
            for i, (n, v, col, tt) in enumerate((("文化庁の統計", 76484, GRAY, 0), ("地理院の地図記号", 66285, TEMPLE, 0),
                                                 ("OpenStreetMap", 29882, WHITE, ch.at(6, "全国で")))):
                y = 150 + i * 245
                c.text(90, y, n, 60, SILVER, alpha=1 if i < 2 else ramp(t, tt))
                c.hbar(90, y + 88, 1740, 120, v / 76484, col, 1 if i < 2 else grow(t, tt), track=t > tt)
                c.text(120, y + 148, f"{v:,}", 100, PANEL, "black", "lm", 1 if i < 2 else ramp(t, tt + 0.3))
            c.number(850, 862, "39.1", "%", 170, WHITE, ramp(t, ch.at(6, "39.1")))
            return
        c.heading("OpenStreetMapに登録された寺の割合", 80, 36, 72)
        for i, (k, v, w) in enumerate((("05", 98, "秋田県"), ("45", 11, "宮崎県"), ("44", 12, "大分県"))):
            tt = ch.at(7, w)
            y = 180 + i * 210
            c.text(370, y + 75, w, 84, WHITE, "bold", "rm", ramp(t, tt))
            c.hbar(410, y + 10, 1010, 130, v / 100, WHITE, grow(t, tt), track=t > tt)
            c.number(1450, y + 140, str(v), "%", 180, WHITE, ramp(t, tt + 0.3))
        c.note("文化庁の統計を100%とした割合", 960, 860, anchor="mm")

    def tower(c, t):
        c.bg(bg)
        c.heading("鐘のある建物（鐘楼）の登録は？", 80, 36, 76)
        t1, t2 = ch.at(8, "718"), ch.at(8, "1パーセント")
        for i in range(100):
            x, y = 1190 + (i % 10) * 68, 200 + (i // 10) * 68
            c.bell(x, y + 48, 52, INDOOR if i == 0 and t > t2 else CARD)
        c.text(94, 180, "全国で登録された鐘楼など", 64, SILVER, alpha=ramp(t, t1))
        c.number(84, 520, "718", "か所", 300, WHITE, ramp(t, t1))
        c.text(94, 610, "寺100に1つほど", 100, INDOOR, "serif", alpha=ramp(t, t2))
        c.text(94, 790, "全国の比較には使えない", 72, WHITE, alpha=ramp(t, ch.at(8, "全国比較")))

    def gaps(c, t):
        c.bg(bg)
        c.heading("地図記号にも、取りこぼしがある", 80, 36, 76)
        rows = (("全国", "86.7", 0, SILVER), ("大阪府", "66", ch.at(9, "大阪"), TEMPLE), ("京都府", "74", ch.at(9, "京都"), TEMPLE), ("沖縄県", "52", ch.at(9, "沖縄"), TEMPLE))
        for i, (n, v, tt, col) in enumerate(rows):
            y = 150 + i * 168
            c.text(370, y + 75, n, 80, WHITE, "bold", "rm", 1 if not i else ramp(t, tt))
            c.hbar(410, y + 20, 910, 110, float(v) / 100, col, 1 if not i else grow(t, tt), track=t > tt)
            c.number(1350, y + 134, v, "%", 160, WHITE, 1 if not i else ramp(t, tt + 0.3))
        c.note("文化庁の統計を100%とした割合", 960, 868, anchor="mm")

    def overlay(c, t):
        c.bg(zoom)
        t1, t2, t3 = ch.at(10, "6万6285"), ch.at(10, "250メートル"), ch.at(11)
        c.dots(zpts, 6, len(zpts.x) * grow(t, t1, 1.2), TEMPLE)
        k = vz.px_per_km * 0.25
        c.rect(960, 460, 960 + k, 460 + k, None, ramp(t, t2), 0, WHITE, 6)
        if t < t3:
            c.tag(960 + k / 2, 460 + k + 66, "1マス 250m", 72, WHITE, WHITE, ramp(t, t2))
        c.shade("t", 330, 0.94)
        c.heading("寺の位置に、人の住むマスを重ねる", 80, 36, 76)
        c.text(90, 180, "青い点: 寺", 56, TEMPLE, "bold", "lm", 1, 4)
        c.text(460, 180, "明るいマスほど人が多い", 56, WHITE, "bold", "lm", 1, 4)
        c.text(1850, 180, "京都市の中心部", 56, WHITE, "bold", "rm", 1, 4)
        a = ramp(t, t3)
        if a:
            c.rect(180, 400, 1740, 900, PANEL, a * 0.95, 18, LINE)
            c.number(960, 610, f"{int(1164622 * grow(t, t3, 1.6)):,}", "マス", 200, WHITE, a, "m")
            c.number(960, 850, "1億2614万", "人", 200, WHITE, ramp(t, ch.at(11, "1億2614")), "m")

    return [(0, total, f"{BUNKA}  |  {CREDIT_IRA}"), (ch.cut(3), symbol, CREDIT_GSI), (ch.cut(4), light, f"{CREDIT_GSI}  |  {CREDIT_ADMIN}"),
            (ch.cut(5), compare, f"{BUNKA}  |  {CREDIT_GSI}"), (ch.cut(6), osm, f"{BUNKA}  |  {CREDIT_GSI}  |  {OSM}"),
            (ch.cut(8), tower, OSM), (ch.cut(9), gaps, f"{BUNKA}  |  {CREDIT_GSI}"), (ch.cut(10), overlay, CREDIT_MAP)]


if __name__ == "__main__":
    run(3, build)
