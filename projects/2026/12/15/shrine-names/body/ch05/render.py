"""九州北部と大阪を染める天神。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402
from common import W, ImageDraw  # noqa: E402

ch = C.Chapter(5)
col = C.top_colors()
KYU, ALL = [43, 44, 41, 40, 42], [43, 44, 41, 40, 42, 27]
west = C.Map(lon0=125.0, lat1=37.0, k=150)
m_all, m_kyu, m_ten, m_few, m_plain = west.paint(col), west.paint(col, KYU), west.paint(col, ALL), west.paint(col, [44, 41]), west.paint()
DAZ, KIT, OSA = (33.5215, 130.5349), (35.0313, 135.7351), (34.6961, 135.5126)
TAGS = [(43, "熊本県", "16.0", (300, 130)), (44, "大分県", "14.9", (270, 40)), (41, "佐賀県", "14.2", (-280, -130)), (40, "福岡県", "9.8", (-60, -220)), (42, "長崎県", "9.6", (-260, 70))]


def kyushu(t):
    im = C.steps(t, [(0, m_all), (ch.at(0, "九州"), m_kyu), (ch.at(2), m_ten)])
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "天神がいちばん多い府県", size=72)
    for code, name, v, off in TAGS:
        C.tag(d, west.center(code), *off, name, "", C.TENJIN, C.ramp(t, ch.at(1, name)), 60)
    C.tag(d, west.center(27), 190, 150, "大阪府", "", C.TENJIN, C.ramp(t, ch.at(2, "大阪府")), 60)
    C.feature(d, [(ch.at(1, name), name, v, C.TENJIN) for _, name, v, _ in TAGS] + [(ch.at(2, "大阪府"), "大阪府", "7.6", C.TENJIN)], t, x=1330, y=590)
    return im


def michizane(t):
    im = C.plain().copy()
    C.sticker(im, "nigaoe_sugawarano_michizane", 640, 480, 900)
    d = ImageDraw.Draw(im, "RGBA")
    C.text(d, (880, 230), "学問の神様", 100, C.SOFT, "serif", a=C.ramp(t, ch.at(3, "学問")))
    C.text(d, (880, 390), "菅原道真", 210, C.WHITE, "serif", a=C.ramp(t, ch.at(3, "菅原")))
    return im


def exile(t):
    im = m_plain.copy()
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "道真の左遷", size=72)
    p, q = west.xy(*KIT), west.xy(*DAZ)
    C.arrow(d, p, q, C.ease((t - ch.at(4)) / 2.0), C.WHITE, bend=0.2)
    C.tag(d, q, -200, -230, "大宰府", "道真が亡くなる", C.WHITE, C.ramp(t, ch.at(4, "大宰府")), 64)
    C.tag(d, p, 0, 0, "京都", "", C.WHITE, 1, 64)
    return im


def kitano(t):
    t0 = ch.at(4, "天暦元年")
    im = C.photo("kitano", (t - t0) / (ch.at(5) - t0), focus=(0.55, 0.45))
    C.shade(im, "l", 0.55)
    d = ImageDraw.Draw(im, "RGBA")
    C.caption(d, "北野天満宮 (京都市)")
    C.number(d, (72, 420), "947", "年", 260)
    C.text(d, (72, 500), "北野天満宮の始まり", 96, kind="serif", stroke=6)
    return im


def dazaifu(t):
    t0 = ch.at(5)
    im = C.photo("dazaifu", (t - t0) / 6, focus=(0.5, 0.5))
    d = ImageDraw.Draw(im, "RGBA")
    C.caption(d, "太宰府天満宮 (福岡県太宰府市)")
    return im


def places(t):
    im = m_ten.copy()
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "道真のゆかりの地", size=72)
    C.tag(d, west.xy(*DAZ), -200, -210, "太宰府天満宮", "", C.WHITE, 1, 64)
    C.tag(d, west.xy(*KIT), 100, -170, "北野天満宮", "", C.WHITE, 1, 64)
    C.tag(d, west.xy(*OSA), 230, 200, "大阪天満宮", "", C.WHITE, C.ramp(t, ch.at(5, "大阪天満宮")), 64)
    return im


def counts(t):
    im = C.plain().copy()
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "天神の社の数" if t < ch.at(8) else "天神の社の数は、資料で 3 倍違う")
    C.bars(d, [("北野天満宮", 12000, C.TENJIN, C.WHITE, ch.at(7)), ("宗教年鑑", 10500, C.TENJIN, C.WHITE, ch.at(7, "文化庁")),
               ("神社本庁の社名調査", 3953, C.TENJIN, C.WHITE, ch.at(7, "いっぽう"))], 60, 160, 500, 12000, t, bar_h=150, pitch=205, label_w=570, size=60,
           pre=lambda v: "約" if v > 9000 else "", ghosts=["北野天満宮", "宗教年鑑", "神社本庁の社名調査"])
    a = C.ramp(t, ch.at(8, "こちらも"))
    C.text(d, (W / 2, 830), "小さな社や、合祀された社を、どこまで含めるか", 76, kind="serif", anchor="mm", a=a)
    return im


def few(t):
    im = m_few.copy()
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "地図に名前が載っている社が少ない県", size=72)
    C.tag(d, west.center(44), 560, 140, "大分県", "141社", C.TENJIN, 1, 72, 170)
    C.tag(d, west.center(41), -270, -220, "佐賀県", "134社", C.TENJIN, 1, 72, 170)
    return im


C.run(ch, [
    (0, kyushu, f"{C.OSM}  |  {C.GSI}"),
    (ch.at(3) - 0.2, michizane, "イラスト: いらすとや"),
    (ch.at(4) - 0.2, exile, f"{C.NENKAN} 本文  |  北野天満宮 公式サイト  |  {C.GSI}"),
    (ch.at(4, "天暦元年") - 0.2, kitano, "北野天満宮 公式サイト  |  写真: 663highland / Wikimedia Commons (CC BY 2.5)、切り抜き"),
    (ch.at(5) - 0.2, dazaifu, "写真: Yoshio Kohara / Wikimedia Commons (CC BY 3.0)、切り抜き"),
    (ch.at(5, "そして") - 0.2, places, f"{C.OSM}  |  {C.GSI}"),
    (ch.at(6) - 0.2, counts, f"北野天満宮 公式サイト  |  {C.NENKAN} 本文  |  {C.YATA}"),
    (ch.at(9) - 0.2, few, f"{C.OSM}  |  {C.GSI}"),
])
