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


def source(t, head, rows, vmax, pre=""):
    """資料 1 つ分の 4 つの棒。rows = [(系統, 値, 秒)]。読み上げるまでは伏せておく。"""
    im = C.plain().copy()
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, head)
    for k, (key, v, t1) in enumerate(rows):
        y, a = 160 + k * 178, 1 - C.ramp(t, t1)
        d.rounded_rectangle((72, y + 20, 1200, y + 110), 10, fill=C.rgba(C.LAND, a))
        C.text(d, (100, y + 65), f"{k + 1}位", 64, C.SOFT, "serif", "lm", a)
    C.bars(d, [(C.SHORT.get(key, key), v, C.FILL[key], C.TEXT[key], t1) for key, v, t1 in rows],
           72, 160, 740, vmax, t, bar_h=130, pitch=178, label_w=230, size=80, pre=lambda v: pre)
    return im, d


def nenkan(t):
    t2 = ch.at(2)
    im, d = source(t, "文化庁『宗教年鑑』の本文: およその社数",
                   [("稲荷", 32000, ch.at(1, "3万2000")), ("八幡", 25000, t2), ("神明 (伊勢)", 18000, ch.at(2, "神明")), ("天神 (天満)", 10500, ch.at(2, "天神"))], 32000, "約")
    C.text(d, (1848, 846), "伏見稲荷大社の公式サイト: 全国に 3 万社", 56, C.SOFT, anchor="ra", a=C.ramp(t, ch.at(2, "京都の")))
    return im


def honcho(t):
    return source(t, "神社本庁の全国調査: 神社の名前で分類した社数",
                  [("八幡", 7817, ch.at(4)), ("神明 (伊勢)", 4425, ch.at(4, "2位は")), ("天神 (天満)", 3953, ch.at(4, "3位は")), ("稲荷", 2970, ch.at(4, "稲荷は"))], 7817)[0]


def opened(t):
    """数を開く前の 2 つの資料。"""
    im = C.plain().copy()
    d = ImageDraw.Draw(im, "RGBA")
    for x, head in ((60, "文化庁『宗教年鑑』"), (990, "神社本庁の社名の集計")):
        C.panel(d, (x, 160, x + 870, 760), C.LINE)
        C.text(d, (x + 435, 230), head, 72, C.WHITE, "serif", "ma")
        C.text(d, (x + 435, 540), "1 位は？", 180, C.SOFT, "serif", "mm")
    return im


def versus(t, line, a):
    im = C.plain().copy()
    d = ImageDraw.Draw(im, "RGBA")
    for x, head, key, n, pre in ((60, "文化庁『宗教年鑑』", "稲荷", "32,000", "約"), (990, "神社本庁の社名の集計", "八幡", "7,817", "")):
        C.panel(d, (x, 60, x + 870, 600), C.FILL[key])
        C.text(d, (x + 435, 96), head, 64, C.SOFT, "serif", "ma")
        C.text(d, (x + 435, 280), f"{key}が 1 位", 116, C.TEXT[key], "serif", "mm")
        C.number(d, (x + 435, 530), n, "社", 170, a=1, anchor="ms", pre=pre)
    C.text(d, (W / 2, 760), line, 108, kind="serif", anchor="mm", a=a)
    return im


def clash(t):
    return versus(t, "なぜ、1 位が食い違う？", C.ramp(t, ch.at(5, "なぜ")))


def answer(t):
    return versus(t, "何を「1 社」と数えるかが違う", C.ramp(t, ch.at(13, "何を1社")))


def photos(t):
    im, u = Image.new("RGB", (W, H), C.BG), (t - ch.at(6)) / (ch.at(7) - ch.at(6))
    im.paste(C.photo("inari_street2", u, (956, H)), (0, 0))
    im.paste(C.photo("iwashimizu", u, (956, H)), (964, 0))
    C.shade(im, "t", 0.35)
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "手がかりは、神社の広さ", size=84)
    C.caption(d, "出世稲荷神社 (東京都千代田区)", x=40, y=832, anchor="la")
    C.caption(d, "石清水八幡宮 (京都府八幡市)", x=1004, y=832, anchor="la")
    return im


def total(t):
    im = base.copy()
    t1, t2 = ch.at(7, "1位は稲荷"), ch.at(7, "2位が八幡")
    C.lay(im, d_hac, C.ramp(t, t2, 0.8))
    C.lay(im, d_ina, C.ramp(t, t1, 0.8))
    C.shade(im, "l", 0.48)
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "地図に名前が載っている社の数")
    for y, key, v, ink, t0 in ((170, "稲荷", 2675, C.INARI_T, t1), (530, "八幡", 2463, C.HACHIMAN_T, t2)):
        a = C.ramp(t, t0, 0.3)
        C.text(d, (72, y), key, 84, ink, "serif", a=a, stroke=6)
        C.number(d, (72, y + 250), f"{v:,}", "社", 170, C.WHITE, a, stroke=7)
        d.rectangle((72, y + 276, 72 + 680 * v / 2675 * C.ease((t - t0) / 0.9), y + 320), fill=C.rgba(C.FILL[key], a))
    return im


BANDS = [("30㎡ 未満", "小さな祠ほど", 485, 110, 9, "稲荷が 4 倍を超える", "4倍", C.INARI_T), ("30〜150㎡", "中くらいの社", 513, 514, 10, "ほぼ互角", "ほぼ", C.WHITE),
         ("150㎡ 以上", "大きな社殿や境内", 301, 636, 11, "八幡が 2 倍以上", "2倍", C.HACHIMAN_T)]


def split(t):
    """境目の広さ (30㎡ と 150㎡) を、同じ縮尺の正方形で見せる。"""
    im = C.plain().copy()
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "神社を、広さで 3 つに分ける")
    for k, (name, note, *_) in enumerate(BANDS):
        a = C.ramp(t, ch.at(8, "3つ") + 0.3 * k)
        C.text(d, (360 + k * 600, 700), name, 80, kind="serif", anchor="ma", a=a)
        C.text(d, (360 + k * 600, 816), note, 60, C.SOFT, anchor="ma", a=a)
    for x, v in ((660, 30), (1260, 150)):
        side, a = 30 * v ** 0.5, C.ramp(t, ch.at(8, "輪郭の面積"))
        d.rectangle((x - side / 2, 640 - side, x + side / 2, 640), fill=C.rgba(C.MUTED, a))
        C.text(d, (x, 640 - side - 20), f"{v}㎡", 84, C.WHITE, "serif", "ms", a)
    return im


def band(k):
    name, note, ina, hac, ln, verdict, w, ink = BANDS[k]
    order = [("稲荷", ina, C.INARI, C.INARI_T), ("八幡", hac, C.HACHIMAN, C.HACHIMAN_T)]
    rows = order if k == 0 else order[::-1]           # 語りで先に言うほうを上に置く

    def draw(t):
        im = C.plain().copy()
        d = ImageDraw.Draw(im, "RGBA")
        C.title(d, f"{name}: {note}", size=80)
        for j, (key, _, _, i) in enumerate(rows):     # 数を言うまでは、名前と空の枠だけを見せる
            y, a = 190 + 260 * j, 1 - C.ramp(t, ch.at(ln, key))
            d.rectangle((332, y, 1332, y + 190), fill=C.rgba(C.LAND, 0.6 * a))
            C.text(d, (304, y + 95), key, 96, i, "serif", "rm", a, 4)
        C.bars(d, [(key, v, fill, i, ch.at(ln, key)) for key, v, fill, i in rows], 72, 190, 1000, 636, t, bar_h=190, pitch=260, label_w=260, size=96, num=210)
        C.text(d, (W / 2, 800), verdict, 112, ink, "serif", "mm", C.ramp(t, ch.at(ln, w)))
        C.counter(d, k + 1, 3)
        return im
    return draw


def bands(t):
    im = C.plain().copy()
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "どこまで数えるかで、1 位が入れ替わる")
    d.line((90, 700, W - 90, 700), fill=C.rgba(C.LINE, 1), width=3)
    for k, (name, note, ina, hac, *_) in enumerate(BANDS):
        x = 120 + k * 600
        C.text(d, (x + 240, 720), name, 68, kind="serif", anchor="ma")
        C.text(d, (x + 240, 816), note, 58, C.SOFT, anchor="ma")
        for j, (key, v) in enumerate((("稲荷", ina), ("八幡", hac))):
            x0, h = x + 30 + j * 220, 400 * v / 636
            d.rectangle((x0, 700 - h, x0 + 200, 700), fill=C.FILL[key])
            C.text(d, (x0 + 100, 688), key, 60, C.WHITE, "serif", "ms", stroke=4)
    for x, s0, ink, w in ((120, "稲荷が 1 位", C.INARI_T, "小さな祠"), (1320, "八幡が 1 位", C.HACHIMAN_T, "大きな社")):
        C.text(d, (x + 240, 230), s0, 84, ink, "serif", "ms", C.ramp(t, ch.at(12, w)))
    return im


AREA = f"{C.OSM}。面積は、建物または境内の輪郭から計算"
C.run(ch, [
    (0, opened, f"{C.NENKAN} 本文  |  {C.YATA}"),
    (ch.at(1) - 0.2, nenkan, f"{C.NENKAN} 本文  |  伏見稲荷大社 公式サイト"),
    (ch.at(3) - 0.2, honcho, C.YATA),
    (ch.at(5) - 0.2, clash, f"{C.NENKAN} 本文  |  {C.YATA}"),
    (ch.at(6) - 0.2, photos, "写真: Wikimedia Commons  出世稲荷神社 Higa4 (CC0)、石清水八幡宮 C2revenge (CC0)"),
    (ch.at(7) - 0.2, total, f"{C.OSM}  |  {C.GSI}"),
    (ch.at(8, "輪郭の面積") - 0.2, split, AREA),
    (ch.at(9) - 0.2, band(0), AREA),
    (ch.at(10) - 0.2, band(1), AREA),
    (ch.at(11) - 0.2, band(2), AREA),
    (ch.at(12) - 0.2, bands, AREA),
    (ch.at(13) - 0.2, answer, f"{C.NENKAN} 本文  |  {C.YATA}"),
])
