"""小さな祠として街角に立つ稲荷と、その広がり方。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402
from common import H, W, ImageDraw  # noqa: E402

ch = C.Chapter(3)
jp = C.japan()
OTHER = (128, 128, 140)                               # 凡例にない系統と、1 位が同数の県
big = C.table("pref_top_lineage_100m2.csv")
col_all = C.top_colors()
col_big = {k: OTHER if r["top1_n"] == r["top2_n"] else C.FILL.get(r["top1"], OTHER) for k, r in big.items()}
KEYS = ["稲荷", "八幡", "天神 (天満)", "神明 (伊勢)", "諏訪", "鹿島・香取", "三島・大山祇", "氷川"]
m_all, m_big = jp.paint(col_all), jp.paint(col_big)
m_inari = jp.paint(col_all, [k for k, c in col_all.items() if c == C.INARI])
m_changed = jp.paint(col_big, [5, 1, 14, 11])
m_tokyo = jp.paint(col_big, [13])
kinki = C.Map(lon0=131.6, lat1=36.6, k=250)
m_kinki = kinki.paint()


def corner(t):
    im = C.photo("inari_street1", t / ch.at(1), focus=(0.5, 0.45))
    C.shade(im, "t", 0.4)
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "なぜ、お稲荷さんは街角にいる？")
    C.caption(d, "感応稲荷神社 (東京都台東区西浅草)", x=48, y=850, anchor="la")
    return im


def squares(t):
    im = C.plain().copy()
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "神社の広さの中央値")
    C.text(d, (72, 150), "正方形の大きさは、実際の面積の比", 34, C.SOFT)
    x = 110.0
    for key, v, fill, ink in (("住吉", 315, C.MUTED, C.WHITE), ("春日", 203, C.MUTED, C.WHITE), ("八幡", 153, C.HACHIMAN, C.HACHIMAN_T), ("稲荷", 50, C.INARI, C.INARI_T)):
        side, a = 25.5 * v ** 0.5, C.ramp(t, ch.at(1, "稲荷の" if key == "稲荷" else key))
        d.rectangle((x, 760 - side, x + side, 760), fill=C.rgba(fill, a))
        C.number(d, (x + side / 2, 760 - side - 20), str(v), "㎡", 76, ink, a, "ms")
        C.text(d, (x + side / 2, 780), key, 52, ink, "serif", "ma", a)
        x += side + 130
    return im


def dots(t):
    im = C.plain().copy()
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "広さがわかる稲荷 1,299 社")
    lit = int(485 * C.ease((t - ch.at(2, "37")) / 1.4))
    for i in range(1299):
        r, c = i % 20, i // 20
        x, y = 72 + c * 27.4, 170 + r * 31
        d.rectangle((x, y, x + 21, y + 24), fill=C.INARI if i < lit else (92, 52, 58))
    a = C.ramp(t, ch.at(2, "485"))
    C.text(d, (72, 880), "30㎡ 未満が 485 社、37%", 62, C.INARI_T, "serif", "ls", a)
    return im


TAGS_ALL = [(13, "東京都", "24.0%", (190, 60)), (6, "山形県", "18.2%", (-170, 10)), (14, "神奈川県", "17.7%", (110, 170)), (5, "秋田県", "17.3%", (-160, -110))]
TAGS_BIG = [(5, "秋田県", "神明", C.SHINMEI_T, (-160, -60), "秋田"), (1, "北海道", "八幡", C.HACHIMAN_T, (-170, -40), "北海道"),
            (14, "神奈川県", "八幡", C.HACHIMAN_T, (120, 170), "北海道"), (11, "埼玉県", "氷川", C.HIKAWA, (-210, -110), "埼玉")]


def maps(t):
    t4, t5, t6 = ch.at(4), ch.at(5), ch.at(6)
    im = C.steps(t, [(0, m_all), (t4 + 0.4, m_inari), (t5, m_big), (ch.at(5, "秋田"), m_changed), (t6, m_tokyo)])
    C.shade(im, "l", 0.4)
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "都道府県ごとに、いちばん多い系統")
    b = C.ramp(t, t5)
    C.text(d, (72, 160), "小さな祠まで数える", 50, C.WHITE, "serif", a=1 - b, stroke=5)
    C.text(d, (72, 160), "100㎡ 以上の社だけ数える", 50, C.WHITE, "serif", a=b, stroke=5)
    C.legend(d, KEYS[:-1], 72, 300)
    d.rounded_rectangle((72, 706, 112, 746), 6, fill=C.rgba(C.HIKAWA, b))
    C.text(d, (128, 726), "氷川", 34, anchor="lm", a=b, stroke=4)
    d.rounded_rectangle((72, 764, 112, 804), 6, fill=C.rgba(OTHER, b))
    C.text(d, (128, 784), "ほかの系統か、同数", 34, anchor="lm", a=b, stroke=4)
    if t < t5:
        for code, name, v, off in TAGS_ALL:
            C.tag(d, jp.center(code), *off, name, v, C.INARI_T, C.ramp(t, ch.at(4, name[:2])))
    elif t < t6:
        for code, name, v, ink, off, w in TAGS_BIG:
            C.tag(d, jp.center(code), *off, name, v, ink, C.ramp(t, ch.at(5, w)))
    else:
        C.tag(d, jp.center(13), 260, -70, "東京都  稲荷", "275 社中 56 社", C.INARI_T, C.ramp(t, t6))
    return im


def origin(t):
    u = (t - ch.at(7)) / (ch.at(10) - ch.at(7))
    im = C.photo("inari_torii", u, focus=(0.62, 0.5), z1=1.12)
    C.shade(im, "l", 0.62, 0.92)
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "お稲荷さんに託された願い")
    C.caption(d, "伏見稲荷大社の鳥居 (京都市)")
    a = C.ramp(t, ch.at(8, "五穀豊穣"))
    C.text(d, (72, 250), "はじめ", 38, C.SOFT, a=a)
    C.text(d, (72, 300), "五穀豊穣", 92, kind="serif", a=a, stroke=6)
    b = C.ramp(t, ch.at(9))
    C.text(d, (72, 470), "町や商業が栄えると", 38, C.SOFT, a=b)
    for k, w in enumerate(("商売繁盛", "家内安全", "病気平癒")):
        C.text(d, (72, 520 + k * 112), w, 80, kind="serif", a=C.ramp(t, ch.at(9, w)), stroke=6)
    return im


def rooftop(t):
    u = (t - ch.at(10)) / (ch.at(11) - ch.at(10))
    im = C.photo("inari_ginza", u, focus=(0.42, 0.5), z1=1.35)
    C.shade(im, "t", 0.4)
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "勧請: 神様を、別の場所へお迎えする")
    C.caption(d, "ビルの屋上にある社 (東京・銀座)", x=48, y=850, anchor="la")
    x = 72
    for w in ("村の鎮守", "武家屋敷", "町家の庭", "ビルの屋上"):
        key = {"ビルの屋上": "現代では"}.get(w, w)
        a, ww = C.ramp(t, ch.at(10, key)), C.length(w, 50, "serif") + 56
        C.panel(d, (x, 160, x + ww, 246), C.INARI_T, a)
        C.text(d, (x + ww / 2, 203), w, 50, kind="serif", anchor="mm", a=a)
        x += ww + 26
    return im


def temples(t):
    im = m_kinki.copy()
    C.shade(im, "l", 0.4)
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "お寺とも結びついた稲荷")
    f, to, ty = kinki.xy(34.967, 135.773), kinki.xy(34.980, 135.748), kinki.xy(34.825, 137.392)
    C.tag(d, f, 190, -150, "伏見稲荷大社", "神社", C.INARI_T, C.ramp(t, ch.at(11)), 40)
    C.tag(d, to, -210, -120, "東寺", "お寺", C.WHITE, C.ramp(t, ch.at(11, "東寺")), 40)
    C.tag(d, ty, 150, -190, "豊川稲荷", "お寺", C.WHITE, C.ramp(t, ch.at(11, "愛知県")), 40)
    return im


def fox(t):
    u = (t - ch.at(12)) / (ch.total - ch.at(12))
    im = C.plain().copy()
    im.paste(C.photo("inari_fox", u, (860, H), focus=(0.5, 0.3)), (W - 860, 0))
    d = ImageDraw.Draw(im, "RGBA")
    C.caption(d, "伏見稲荷大社のキツネの像 (京都市)")
    a = C.ramp(t, ch.at(12, "お使い"))
    C.text(d, (72, 270), "キツネは、", 92, kind="serif")
    C.text(d, (72, 400), "神様のお使い", 124, C.INARI_T, "serif", a=a)
    b = C.ramp(t, ch.at(12, "暮らしの"))
    C.text(d, (72, 640), "暮らしのすぐ隣に", 68, kind="serif", a=b)
    C.text(d, (72, 730), "置ける神様", 68, kind="serif", a=b)
    return im


INARI_WEB = "伏見稲荷大社 公式サイト"
C.run(ch, [
    (0, corner, "写真: Higa4 / Wikimedia Commons (CC0)"),
    (ch.at(1) - 0.2, squares, f"{C.OSM}。面積は、建物または境内の輪郭から計算"),
    (ch.at(2) - 0.2, dots, f"{C.OSM}。面積は、建物または境内の輪郭から計算"),
    (ch.at(3) - 0.2, maps, f"{C.OSM}  |  {C.GSI}"),
    (ch.at(7) - 0.2, origin, f"{INARI_WEB}  |  写真: Balon Greyjoy / Wikimedia Commons (CC0)"),
    (ch.at(10) - 0.2, rooftop, f"{C.NENKAN} 本文、日本橋三越本店「三囲神社」  |  写真: Daderot / Wikimedia Commons (CC0)"),
    (ch.at(11) - 0.2, temples, f"{INARI_WEB}  |  {C.GSI}"),
    (ch.at(12) - 0.2, fox, f"{INARI_WEB}  |  写真: syvwlch / Wikimedia Commons (CC BY 2.0)、切り抜き"),
])
