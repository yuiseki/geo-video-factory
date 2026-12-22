"""全国 8 万の神社と、地図データの偏り。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402
from common import W, ImageDraw  # noqa: E402

ch = C.Chapter(1)
jp = C.japan()
NEN = {k: int(r["jinja"]) for k, r in C.table("shukyo_nenkan_r07_jinja_by_pref.csv").items()}
COV = {k: float(r["cov_pct"]) for k, r in C.table("coverage_by_pref.csv").items()}
OVER = [47, 5, 14, 1, 4, 13, 27]                     # 網羅率が 100% を超える都道府県
s = C.shrines()
NAMED = s["name"] != ""


def grey(v: float) -> tuple:                          # 系統の色を使う前なので、数の大小は白の濃さだけで見せる
    v = C.clamp(v)
    return tuple(int(C.lerp(a, b, v)) for a, b in zip((62, 62, 72), (236, 238, 244)))


count_map = jp.paint({k: grey(v / 4657) for k, v in NEN.items()})
cov_map = jp.paint({k: grey(v / 200) for k, v in COV.items()})
over_map = jp.paint({k: grey(v / 200) for k, v in COV.items()}, OVER)
niigata_map = jp.paint({k: grey(v / 200) for k, v in COV.items()}, [15])
base = jp.paint()
dots_all = jp.dots(~NAMED, C.MUTED, 1.2, 0)
dots_named = jp.dots(NAMED, C.WHITE, 1.2, 0)


def intro(t):
    im = C.photo("hikawa", t / ch.at(1), focus=(0.5, 0.5))
    C.shade(im, "b", 0.75, 0.9)
    d = ImageDraw.Draw(im, "RGBA")
    C.caption(d, "2025 年の正月、武蔵一宮 氷川神社 (さいたま市)")
    C.text(d, (W / 2, 800), "日本に、神社はいくつある？", 104, kind="serif", anchor="mm", a=C.ramp(t, 0.5), stroke=8)
    return im


def totals(t):
    im = C.plain().copy()
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "日本の神社の数")
    a1 = ch.at(1, "全国の神社")
    C.number(d, (72, 330), "80,570", "社", 210, a=C.ramp(t, a1))
    C.text(d, (900, 330), "うち宗教法人 80,486", 44, C.SOFT, anchor="ls", a=C.ramp(t, ch.at(1, "そのうち")))
    C.bars(d, [("神社", 80570, C.WHITE, C.WHITE, ch.at(2)), ("お寺", 76390, C.MUTED, C.SOFT, ch.at(2, "お寺")),
               ("コンビニ", 56235, C.MUTED, C.SOFT, ch.at(2, "2026年"))], 60, 430, 1180, 80570, t, bar_h=92, pitch=134, label_w=230, unit="")
    a = C.ramp(t, ch.at(2, "1.43倍"))
    C.text(d, (W - 80, 744), "1.43 倍", 84, C.WHITE, "black", "rm", a)
    return im


def ranking(t):
    im = count_map.copy()
    C.shade(im, "l", 0.42)
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "神社が多い都道府県と、少ない都道府県")
    for k, (name, code) in enumerate([("新潟県", 15), ("兵庫県", 28), ("福岡県", 40)]):
        a = C.ramp(t, ch.at(3, name))
        C.text(d, (72, 250 + k * 92), f"{k + 1}位", 42, C.SOFT, anchor="ls", a=a)
        C.text(d, (170, 250 + k * 92), name, 58, kind="serif", anchor="ls", a=a)
        C.text(d, (590, 250 + k * 92), f"{NEN[code]:,}", 66, kind="black", anchor="rs", a=a)
        C.tag(d, jp.center(code), *((-150, -110), (-120, -150), (-110, -100))[k], name, f"{NEN[code]:,}", C.WHITE, a)
    C.text(d, (72, 520), "少ない県", 42, C.SOFT, a=C.ramp(t, ch.at(4)))
    for k, (name, code) in enumerate([("沖縄県", 47), ("和歌山県", 30), ("宮崎県", 45), ("大阪府", 27)]):
        a = C.ramp(t, ch.at(4, name))
        C.text(d, (170, 640 + k * 76), name, 50, kind="serif", anchor="ls", a=a)
        C.text(d, (590, 640 + k * 76), f"{NEN[code]:,}", 56, kind="black", anchor="rs", a=a)
        C.tag(d, jp.center(code), *((-150, 90), (120, 130), (-180, 50), (-60, 225))[k], name, f"{NEN[code]:,}", C.MUTED, a)
    return im


def osm(t):
    im = base.copy()
    a0, a1 = ch.at(5, "オープンストリートマップ"), ch.at(6, "3万9703社")
    a2 = ch.at(6, "2万9277社")
    C.lay(im, dots_all, C.ramp(t, a0, 1.2) * (1 - 0.7 * C.ramp(t, a2)))
    C.lay(im, dots_named, C.lerp(0.75, 1, C.ramp(t, a2)) * C.ramp(t, a0, 1.2))
    C.shade(im, "l", 0.45)
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "神社の名前を、地図データで数える")
    C.text(d, (72, 170), "オープンストリートマップ (2026年8月末)", 36, C.SOFT, a=C.ramp(t, a0))
    C.text(d, (72, 330), "地図にある神社", 42, C.SOFT, anchor="ls", a=C.ramp(t, a1))
    C.number(d, (72, 450), "39,703", "社", 118, a=C.ramp(t, a1))
    C.text(d, (72, 590), "うち名前が付いた神社", 42, C.SOFT, anchor="ls", a=C.ramp(t, a2))
    C.number(d, (72, 710), "29,277", "社", 118, a=C.ramp(t, a2))
    return im


def half(t):
    im = C.plain().copy()
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "地図データに載っている神社は、半分ほど")
    a1, a2 = ch.at(8, "宗教年鑑"), ch.at(8, "49.3")
    d.rectangle((72, 350, 72 + 1776, 520), outline=C.rgba(C.SOFT, C.ramp(t, a1)), width=4)
    d.rectangle((72, 350, 72 + 1776 * 0.493 * C.ease((t - ch.at(8)) / 1.2), 520), fill=C.WHITE)
    C.text(d, (72, 330), "オープンストリートマップ 39,703", 46, C.WHITE, anchor="ls", a=C.ramp(t, ch.at(8)))
    C.text(d, (1848, 330), "宗教年鑑 80,570", 46, C.SOFT, anchor="rs", a=C.ramp(t, a1))
    C.text(d, (72 + 1776 * 0.493, 730), "49.3%", 190, C.WHITE, "black", "ms", C.ramp(t, a2))
    return im


def coverage(t):
    t7, tn = ch.at(10), ch.at(11)
    im = C.steps(t, [(0, cov_map), (t7, over_map), (tn, niigata_map)])
    C.shade(im, "l", 0.42)
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "地図データの網羅率")
    C.text(d, (72, 150), "地図にある神社 ÷ 宗教年鑑の神社", 34, C.SOFT)
    if t < t7:
        for k, (name, code, w, off) in enumerate([("大分県", 44, "大分県", (-150, 90)), ("秋田県", 5, "秋田県", (-190, -50))]):
            C.tag(d, jp.center(code), *off, name, f"{COV[code]}%", C.WHITE, C.ramp(t, ch.at(9, w)), 38)
        C.number(d, (72, 560), "25", "倍の開き", 190, a=C.ramp(t, ch.at(9, "25倍")))
        C.text(d, (72, 640), "沖縄県を除く", 34, C.SOFT, a=C.ramp(t, ch.at(9, "25倍")))
    elif t < tn:
        for k, code in enumerate(OVER):
            name = ("沖縄", "秋田", "神奈川", "北海道", "宮城", "東京", "大阪")[k]
            a, y = C.ramp(t, ch.at(10, name)), 226 + k * 84
            C.text(d, (230, y + 30), name, 44, kind="serif", anchor="rm", a=a, stroke=4)
            d.rectangle((250, y + 4, 250 + COV[code], y + 56), fill=C.rgba(C.WHITE, a))
            C.text(d, (262 + COV[code], y + 30), f"{COV[code]:.0f}%", 40, kind="black", anchor="lm", a=a, stroke=4)
        d.line((350, 214, 350, 800), fill=C.rgba(C.BG, 1), width=4)
        C.text(d, (350, 806), "100%", 30, C.SOFT, anchor="ma", stroke=4)
    else:
        a = C.ramp(t, ch.at(11, "20.4"))
        C.tag(d, jp.center(15), -190, -110, "新潟県", "20.4%", C.WHITE, a, 42)
        C.text(d, (72, 330), "新潟県の神社", 42, C.SOFT, anchor="ls")
        C.text(d, (72, 430), "宗教年鑑", 40, C.SOFT, anchor="ls")
        C.number(d, (640, 430), "4,657", "社", 84, anchor="rs")
        C.text(d, (72, 550), "地図データ", 40, C.SOFT, anchor="ls", a=C.ramp(t, ch.at(11, "952社")))
        C.number(d, (640, 550), "952", "社", 84, anchor="rs", a=C.ramp(t, ch.at(11, "952社")))
    return im


def method(t):
    im = C.plain().copy()
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "数ではなく、割合で比べる")
    r = C.table("pref_top_lineage.csv")
    t2 = ch.at(12, "それぞれの県")
    for k, (code, name, parts) in enumerate([(13, "東京都", (("稲荷", 371), ("八幡", 121))), (35, "山口県", (("八幡", 68), ("稲荷", 17)))]):
        a, y, den = C.ramp(t, t2 + 0.8 * k), 270 + 250 * k, int(r[code]["denom"])
        C.text(d, (72, y - 16), f"{name}の、名前が付いた神社 {den:,} 社", 42, C.SOFT, anchor="ls", a=a)
        d.rectangle((72, y, 1848, y + 110), fill=C.rgba(C.LAND, a))
        x = 72.0
        for key, n in parts:
            w = 1776 * n / den * C.ease((t - ch.at(12, "何割")) / 1.0)
            d.rectangle((x, y, x + w, y + 110), fill=C.rgba(C.FILL[key], a))
            if w > 220:
                C.text(d, (x + 20, y + 55), f"{key} {n / den:.1%}", 40, anchor="lm", a=a)
            x += w
    keys = ["稲荷", "八幡", "天神 (天満)", "神明 (伊勢)", "諏訪", "鹿島・香取", "三島・大山祇"]
    x = 72
    for key in keys:
        a = C.ramp(t, ch.at(12, "割合の地図"))
        d.rounded_rectangle((x, 730, x + 44, 774), 6, fill=C.rgba(C.FILL[key], a))
        C.text(d, (x + 58, 752), C.SHORT.get(key, key), 38, anchor="lm", a=a)
        x += int(C.length(C.SHORT.get(key, key), 38)) + 106
    C.text(d, (72, 690), "これから地図に出てくる色", 34, C.SOFT, anchor="ls", a=C.ramp(t, ch.at(12, "割合の地図")))
    return im


N = C.NENKAN
C.run(ch, [
    (0, intro, "写真: Nori Norisa / Wikimedia Commons (CC BY 2.0)、切り抜き"),
    (ch.at(1) - 0.2, totals, f"{N} p.34、日本フランチャイズチェーン協会 コンビニエンスストア統計調査月報 (2026年10月度)"),
    (ch.at(3) - 0.2, ranking, f"{N} p.36  |  {C.GSI}"),
    (ch.at(5) - 0.2, osm, f"{C.OSM}  |  {C.GSI}"),
    (ch.at(8) - 0.2, half, f"{N}  |  {C.OSM}"),
    (ch.at(9) - 0.2, coverage, f"{N}  |  {C.OSM}  |  {C.GSI}"),
    (ch.at(12) - 0.2, method, C.OSM),
])
