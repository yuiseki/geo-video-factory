"""稲荷が 1 位の資料と八幡が 1 位の資料。食い違いを、神社の広さで解く。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402
from common import H, W, Image, ImageDraw  # noqa: E402

ch = C.Chapter(2)
s = C.shrines()
jp = C.japan()
base = jp.paint()
d_ina = jp.dots(s["kei"] == "稲荷", C.INARI, 2.0, 0.12)
d_hac = jp.dots(s["kei"] == "八幡", C.HACHIMAN, 2.0, 0.12)
KEYS = ["稲荷", "八幡", "神明 (伊勢)", "天神 (天満)"]


def book(d, x, t, head, sub, rows, t0):
    """資料 1 つ分の札。rows = [(系統, 値, 表示, 秒)]"""
    C.panel(d, (x, 160, x + 870, 850), C.LINE, C.ramp(t, t0))
    C.text(d, (x + 36, 186), head, 44, kind="serif", a=C.ramp(t, t0))
    C.text(d, (x + 36, 246), sub, 30, C.SOFT, a=C.ramp(t, t0))
    for k, (key, v, label, t1) in enumerate(rows):
        a, y = C.ramp(t, t1), 326 + k * 128
        d.rounded_rectangle((x + 36, y + 6, x + 640, y + 74), 8, fill=C.rgba(C.LAND, 1 - a))      # 開くまでは伏せておく
        C.text(d, (x + 36, y + 40), C.SHORT.get(key, key), 46, C.TEXT[key], "serif", "lm", a)
        d.rectangle((x + 160, y, x + 160 + 400 * v / 32000 * C.ease((t - t1) / 0.8), y + 80), fill=C.rgba(C.FILL[key], a))
        C.text(d, (x + 180 + 400 * v / 32000, y + 40), label, 50, C.WHITE, "black", "lm", a)


def sources(t):
    im = C.plain().copy()
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "いちばん多い神社は、稲荷か、八幡か")
    t2, t4 = ch.at(2), ch.at(4)
    book(d, 60, t, "文化庁『宗教年鑑』", "本文にある、およその社数",
         [("稲荷", 32000, "約 32,000", ch.at(1, "3万2000")), ("八幡", 25000, "約 25,000", t2), ("神明 (伊勢)", 18000, "約 18,000", ch.at(2, "神明")),
          ("天神 (天満)", 10500, "約 10,500", ch.at(2, "天神"))], -1)
    book(d, 990, t, "神社本庁の全国調査", "神社の名前で分類した社数",
         [("八幡", 7817, "7,817", t4), ("神明 (伊勢)", 4425, "4,425", ch.at(4, "2位は")), ("天神 (天満)", 3953, "3,953", ch.at(4, "3位は")),
          ("稲荷", 2970, "2,970", ch.at(4, "稲荷は"))], -1)
    C.text(d, (96, 868), "伏見稲荷大社の公式サイトでは、全国に 3 万社", 32, C.SOFT, a=C.ramp(t, ch.at(2, "京都の")))
    a = C.ramp(t, ch.at(5))
    for x, key in ((60, "稲荷"), (990, "八幡")):                      # 1 位の行だけを囲む
        d.rounded_rectangle((x + 16, 312, x + 854, 420), 10, outline=C.rgba(C.WHITE, a), width=5)
    return im


def photos(t):
    im, u = Image.new("RGB", (W, H), C.BG), (t - ch.at(6)) / (ch.at(7) - ch.at(6))
    im.paste(C.photo("inari_street2", u, (956, H)), (0, 0))
    im.paste(C.photo("iwashimizu", u, (956, H)), (964, 0))
    C.shade(im, "t", 0.35)
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "手がかりは、神社の広さ")
    C.caption(d, "出世稲荷神社 (東京都千代田区)", x=48, y=850, anchor="la")
    C.caption(d, "石清水八幡宮の楼門 (京都府八幡市)", x=1000, y=850, anchor="la")
    return im


def total(t):
    im = base.copy()
    t1, t2 = ch.at(7, "1位は稲荷"), ch.at(7, "2位が八幡")
    C.lay(im, d_hac, C.ramp(t, t2, 0.8))
    C.lay(im, d_ina, C.ramp(t, t1, 0.8))
    C.shade(im, "l", 0.48)
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "地図データにある、名前が付いた社の数")
    C.bars(d, [("稲荷", 2675, C.INARI, C.INARI_T, t1), ("八幡", 2463, C.HACHIMAN, C.HACHIMAN_T, t2)], 60, 260, 420, 2675, t, bar_h=120, pitch=190, label_w=160, size=56)
    return im


BANDS = [("30㎡ 未満", "小さな祠ほど", 485, 110, 9), ("30〜150㎡", "中くらいの社", 513, 514, 10), ("150㎡ 以上", "大きな社殿や境内", 301, 636, 11)]


def bands(t):
    im = C.plain().copy()
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "広さで 3 つに分けると、1 位が入れ替わる")
    d.line((90, 770, W - 90, 770), fill=C.rgba(C.LINE, 1), width=3)
    for k, (name, note, ina, hac, ln) in enumerate(BANDS):
        x, a = 120 + k * 600, C.ramp(t, ch.at(8, "3つ") + 0.3 * k)
        C.text(d, (x + 240, 784), name, 46, kind="serif", anchor="ma", a=a)
        C.text(d, (x + 240, 846), note, 32, C.SOFT, anchor="ma", a=a)
        for j, (key, v, w) in enumerate([("稲荷", ina, "稲荷"), ("八幡", hac, "八幡")]):
            t1 = ch.at(ln, w)
            aa, h = C.ramp(t, t1), 430 * v / 636 * C.ease((t - t1) / 0.9)
            x0 = x + 30 + j * 220
            d.rectangle((x0, 770 - h, x0 + 200, 770), fill=C.rgba(C.FILL[key], aa))
            C.text(d, (x0 + 100, 770 - h - 14), str(v), 68, C.TEXT[key], "black", "ms", aa)
            C.text(d, (x0 + 100, 740), key, 40, C.WHITE, "serif", "ms", aa)
    g = 1 - C.ramp(t, ch.at(9, "稲荷"))                                  # 棒が出るまでは、境目の広さを同じ縮尺の正方形で見せる
    for x, v in ((660, 30), (1260, 150)):
        side = 24 * v ** 0.5
        d.rectangle((x - side / 2, 620 - side, x + side / 2, 620), fill=C.rgba(C.MUTED, g))
        C.text(d, (x, 640), f"{v}㎡", 48, C.WHITE, "serif", "ma", g)
    b = C.ramp(t, ch.at(12))
    for x, s0, ink, w in ((120, "稲荷が 1 位", C.INARI_T, "小さな祠"), (1320, "八幡が 1 位", C.HACHIMAN_T, "大きな社")):
        C.text(d, (x + 240, 210), s0, 54, ink, "serif", "ms", b * C.ramp(t, ch.at(12, w)))
    return im


def answer(t):
    im = C.plain().copy()
    d = ImageDraw.Draw(im, "RGBA")
    for x, head, key, n in ((60, "文化庁『宗教年鑑』", "稲荷", "約 32,000 社"), (990, "神社本庁の社名の集計", "八幡", "7,817 社")):
        C.panel(d, (x, 170, x + 870, 510), C.FILL[key])
        C.text(d, (x + 435, 206), head, 44, C.SOFT, "serif", "ma")
        C.text(d, (x + 435, 350), f"{C.SHORT.get(key, key)}が 1 位", 96, C.TEXT[key], "serif", "mm")
        C.text(d, (x + 435, 456), n, 50, C.WHITE, "black", "mm")
    C.text(d, (W / 2, 690), "何を「1 社」と数えるかが違う", 92, kind="serif", anchor="mm", a=C.ramp(t, ch.at(13, "何を1社")))
    return im


C.run(ch, [
    (0, sources, f"{C.NENKAN} 本文  |  {C.YATA}  |  伏見稲荷大社 公式サイト"),
    (ch.at(6) - 0.2, photos, "写真: Wikimedia Commons  出世稲荷神社 Higa4 (CC0)、石清水八幡宮 C2revenge (CC0)"),
    (ch.at(7) - 0.2, total, f"{C.OSM}  |  {C.GSI}"),
    (ch.at(8, "輪郭の面積") - 0.2, bands, f"{C.OSM}。面積は、建物または境内の輪郭から計算"),
    (ch.at(13) - 0.2, answer, f"{C.NENKAN} 本文  |  {C.YATA}"),
])
