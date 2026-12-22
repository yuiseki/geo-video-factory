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
            c.illust("joyanokane", 960, 830, 400)
            c.text(960, 210, "日本の寺は、どこに、いくつある？", 96, WHITE, "serif", "mm", 1, 6)
            return
        c.text(960, 170, "日本の寺（仏教系寺院）の数", 60, WHITE, "serif", "mm", 1, 5)
        if t > t1 - 0.6:
            c.number(960, 480, f"{int(76484 * grow(t, t1 - 0.6, 1.8)):,}", "か寺", 260, WHITE, 1, "m", 90)
        c.text(960, 560, "文化庁 宗教統計調査 令和6年度", 38, SILVER, "bold", "mm", ramp(t, t1))
        a = ramp(t, t2)
        if a:
            for i, k in enumerate(("26", "27", "13")):
                c.rect(300 + i * 450, 650, 720 + i * 450, 760, CARD, a, 12)
                c.text(330 + i * 450, 705, P[k]["name"], 40, SILVER, "bold", "lm", a)
                c.text(695 + i * 450, 705, f"{P[k]['official']:,}", 52, WHITE, "black", "rm", a)
            c.text(960, 830, "分かるのは県ごとの合計だけ。1つ1つの寺の場所は載っていない", 38, WHITE, "bold", "mm", ramp(t, ch.at(2, "正確な場所")))

    def symbol(c, t):
        c.bg(bg)
        c.heading("地図記号から、寺の場所を拾う", 90, 70, 66)
        c.rect(560, 210, 1000, 650, PAPER, 1, 18)
        c.text(780, 430, "卍", 330, PANEL, "bold", "mm")
        c.text(780, 710, "地図記号「寺院」", 46, WHITE, "bold", "mm")
        a = ramp(t, ch.at(3, "地理院地図"))
        c.text(1100, 370, "国土地理院", 40, SILVER, alpha=a)
        c.text(1100, 430, "地理院地図Vector", 60, WHITE, "black", alpha=a)
        c.text(1100, 520, "地図の中身が、点や線の", 36, SILVER, alpha=ramp(t, ch.at(3, "ベクター")))
        c.text(1100, 570, "データとして公開されている", 36, SILVER, alpha=ramp(t, ch.at(3, "ベクター")))

    def light(c, t):
        c.bg(jp)
        u = clamp((t - ch.at(4)) / 5.6)
        c.dots(north, 1.0, len(north.x) * u, TEMPLE)
        c.heading("地図から拾えた寺", 90, 110, 66)
        c.number(84, 372, f"{int(66285 * u):,}", "か寺", 170, WHITE)
        c.text(94, 420, "青い点の 1 つずつが、寺", 38, TEMPLE)
        c.note("沖縄県は、この図の外にある。", 90)

    def compare(c, t):
        c.bg(bg)
        c.heading("文化庁の統計とくらべる", 90, 60, 62)
        x0, w = 100, 760
        c.text(x0, 200, "文化庁の統計", 38, SILVER)
        c.hbar(x0, 255, w, 80, 1.0, GRAY, grow(t, ch.cut(5) + 0.2))
        c.text(x0 + 24, 295, "76,484", 50, PANEL, "black", "lm")
        c.text(x0, 380, "地理院の地図記号", 38, TEMPLE)
        c.hbar(x0, 435, w, 80, 66285 / 76484, TEMPLE, grow(t, ch.cut(5) + 0.6))
        c.text(x0 + 24, 475, "66,285", 50, PANEL, "black", "lm", ramp(t, ch.cut(5) + 0.9))
        c.number(x0, 760, "86.7", "%", 190, WHITE, ramp(t, ch.at(5, "86.7")))
        c.text(x0 + 4, 800, "を拾えた", 40, SILVER, alpha=ramp(t, ch.at(5, "86.7")))
        t1 = ch.at(5, "都道府県ごと")
        a = ramp(t, t1)
        gx, gy, gw = 1080, 820, 640
        q = lambda n: (math.log10(n) - 1.5) / 2.3  # noqa: E731
        c.line([(gx, gy - gw), (gx, gy), (gx + gw, gy)], LINE, 3, a)
        c.line([(gx, gy), (gx + gw, gy - gw)], LINE, 2, a)
        c.text(gx + gw / 2, gy + 34, "文化庁の統計の数 →", 28, MUTED, "bold", "mm", a)
        c.text(gx + 14, gy - gw + 6, "↑ 地図記号の数", 28, MUTED, alpha=a)
        for i, k in enumerate(sorted(P, key=lambda k: P[k]["official"])):
            c.circle(gx + gw * q(P[k]["official"]), gy - gw * q(P[k]["gsi"]), 9, TEMPLE, ramp(t, t1 + 0.3 + i * 0.03))
        for k, dx in (("47", 20), ("23", -20)):
            c.text(gx + gw * q(P[k]["official"]) + dx, gy - gw * q(P[k]["gsi"]) + (26 if dx > 0 else -26), P[k]["name"], 30, WHITE, "bold",
                   "lm" if dx > 0 else "rm", ramp(t, t1 + 1.8), 3)
        c.tag(gx + gw - 170, gy - 90, "相関係数 0.987", 38, WHITE, TEMPLE, ramp(t, ch.at(5, "0.987")))
        c.note("点は 47 都道府県。両方の軸とも対数。", 1080, 896)

    def osm(c, t):
        c.bg(bg)
        b = t >= ch.at(7) - 0.2
        c.heading("だれでも編集できる地図 OpenStreetMap では", 90, 60, 58)
        if not b:
            for i, (n, v, col, tt) in enumerate((("文化庁の統計", 76484, GRAY, 0), ("地理院の地図記号", 66285, TEMPLE, 0),
                                                 ("OpenStreetMap", 29882, WHITE, ch.at(6, "全国で")))):
                y = 230 + i * 190
                c.text(100, y, n, 38, SILVER, alpha=1 if i < 2 else ramp(t, tt))
                c.hbar(100, y + 54, 1500, 84, v / 76484, col, 1 if i < 2 else grow(t, tt), track=t > tt)
                c.text(124, y + 96, f"{v:,}", 50, PANEL, "black", "lm", 1 if i < 2 else ramp(t, tt + 0.3))
            c.number(760, 740, "39.1", "%", 110, WHITE, ramp(t, ch.at(6, "39.1")))
            return
        c.text(94, 160, "寺が登録されている割合（文化庁の統計を100%として）", 36, SILVER)
        for i, (k, v, w) in enumerate((("05", 98, "秋田県"), ("44", 12, "大分県"), ("45", 11, "宮崎県"))):
            tt = ch.at(7, w)
            y = 270 + i * 190
            c.text(330, y + 50, w, 56, WHITE, "bold", "rm", ramp(t, tt))
            c.hbar(380, y, 1180, 100, v / 100, WHITE, grow(t, tt), track=t > tt)
            c.text(1600, y + 50, f"{v}%", 72, WHITE, "black", "lm", ramp(t, tt + 0.3))

    def tower(c, t):
        c.bg(bg)
        c.heading("鐘のある建物（鐘楼）の登録は？", 90, 60, 62)
        t1, t2 = ch.at(8, "718"), ch.at(8, "1パーセント")
        for i in range(100):
            x, y = 1130 + (i % 10) * 68, 210 + (i // 10) * 64
            c.bell(x, y + 48, 50, INDOOR if i == 0 and t > t2 else CARD)
        c.number(90, 460, "718", "か所", 220, WHITE, ramp(t, t1))
        c.text(94, 520, "全国で登録されている鐘楼、鐘つき堂", 38, SILVER, alpha=ramp(t, t1))
        c.text(94, 640, "寺 100 に 1 つほど", 64, INDOOR, "serif", alpha=ramp(t, t2))
        c.text(94, 760, "少なすぎて、全国の比較には使えない", 40, WHITE, alpha=ramp(t, ch.at(8, "全国比較")))

    def gaps(c, t):
        c.bg(bg)
        c.heading("地図記号にも、取りこぼしがある", 90, 60, 62)
        c.text(94, 160, "地図記号で拾えた割合（文化庁の統計を100%として）", 36, SILVER)
        rows = (("全国", 86.7, 0, SILVER), ("大阪府", 66, ch.at(9, "大阪"), TEMPLE), ("京都府", 74, ch.at(9, "京都"), TEMPLE), ("沖縄県", 52, ch.at(9, "沖縄"), TEMPLE))
        for i, (n, v, tt, col) in enumerate(rows):
            y = 250 + i * 155
            c.text(330, y + 45, n, 52, WHITE, "bold", "rm", 1 if not i else ramp(t, tt))
            c.hbar(380, y, 1180, 90, v / 100, col, 1 if not i else grow(t, tt), track=t > tt)
            c.text(1600, y + 45, f"{v}%", 64, WHITE, "black", "lm", 1 if not i else ramp(t, tt + 0.3))

    def overlay(c, t):
        c.bg(zoom)
        t1, t2, t3 = ch.at(10, "6万6285"), ch.at(10, "250メートル"), ch.at(11)
        c.dots(zpts, 6, len(zpts.x) * grow(t, t1, 1.2), TEMPLE)
        k = vz.px_per_km * 0.25
        c.rect(960, 460, 960 + k, 460 + k, None, ramp(t, t2), 0, WHITE, 5)
        c.tag(960 + k / 2, 460 + k + 44, "1マス 250m", 34, WHITE, WHITE, ramp(t, t2))
        c.shade("t", 260, 0.92)
        c.heading("寺の位置に、人の住むマスを重ねる", 90, 56, 62)
        c.tag(90, 180, "青い点: 寺", 30, TEMPLE, anchor="l")
        c.tag(330, 180, "明るいマスほど人が多い", 30, SILVER, anchor="l")
        c.text(1840, 190, "京都市の中心部", 34, WHITE, "bold", "rm", 1, 4)
        a = ramp(t, t3)
        if a:
            c.rect(240, 640, 1680, 860, PANEL, a * 0.94, 18, LINE)
            c.number(280, 800, f"{int(1164622 * grow(t, t3, 1.6)):,}", "マス", 110, WHITE, a)
            c.number(1640, 800, "1億2614", "万人", 110, WHITE, ramp(t, ch.at(11, "1億2614")), "r", 44)

    return [(0, total, f"{BUNKA}  |  {CREDIT_IRA}"), (ch.cut(3), symbol, CREDIT_GSI), (ch.cut(4), light, f"{CREDIT_GSI}  |  {CREDIT_ADMIN}"),
            (ch.cut(5), compare, f"{BUNKA}  |  {CREDIT_GSI}"), (ch.cut(6), osm, f"{BUNKA}  |  {CREDIT_GSI}  |  {OSM}"),
            (ch.cut(8), tower, OSM), (ch.cut(9), gaps, f"{BUNKA}  |  {CREDIT_GSI}"), (ch.cut(10), overlay, CREDIT_MAP)]


if __name__ == "__main__":
    run(3, build)
