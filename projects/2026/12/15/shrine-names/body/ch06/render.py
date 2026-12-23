"""東海と富山に広がる神明。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402
from common import ImageDraw  # noqa: E402

ch = C.Chapter(6)
col = C.top_colors()
chubu = C.Map(lon0=130.9, lat1=39.0, k=178)
THREE = [23, 21, 16]
m_all, m_three = chubu.paint(col), chubu.paint(col, THREE)
ISE = (34.4551, 136.7258)
TAGS = [(16, "富山県", "15.5", (-40, -180)), (23, "愛知県", "12.2", (190, 160)), (21, "岐阜県", "10.9", (-270, 10))]


def region(t):
    im = C.steps(t, [(0, m_all), (ch.at(0, "愛知"), m_three)])
    C.shade(im, "l", 0.36)
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "神明がいちばん多い県", size=72)
    for code, name, v, off in TAGS:
        C.tag(d, chubu.center(code), *off, name, "", C.SHINMEI_T, C.ramp(t, ch.at(1, name)), 60)
    C.tag(d, chubu.center(15), 230, -100, "新潟県", "", C.SHINMEI_T, C.ramp(t, ch.at(1, "新潟県でも")), 60)
    C.feature(d, [(ch.at(1, name), name, v, C.SHINMEI_T) for _, name, v, _ in TAGS] + [(ch.at(1, "新潟県でも"), "新潟県では 2 位", "11.3", C.SHINMEI_T)], t)
    return im


def names(t):
    im = m_three.copy()
    C.shade(im, "l", 0.42)
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "伊勢の神様、天照大御神をまつる社")
    for k, w in enumerate(("神明神社", "皇大神宮", "天祖神社")):
        C.text(d, (72, 220 + k * 160), w, 120, C.SHINMEI_T, "serif", a=C.ramp(t, ch.at(2, w)), stroke=6)
    C.tag(d, chubu.xy(*ISE), -250, 30, "伊勢神宮", "", C.WHITE, C.ramp(t, ch.at(2, "伊勢神宮")), 60)
    return im


def spread(t):
    im = m_three.copy()
    C.shade(im, "l", 0.42)
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "「伊勢の大神が各地に飛び移るという信仰」")
    C.text(d, (72, 190), "戦国時代の末ごろから", 72, kind="serif", a=C.ramp(t, ch.at(3, "戦国")), stroke=6)
    p = chubu.xy(*ISE)
    for k, code in enumerate(THREE):
        C.arrow(d, p, chubu.center(code), C.ease((t - ch.at(3, "各地に飛び") - 0.35 * k) / 1.4), C.WHITE, bend=(-0.2, -0.12, -0.12)[k])
    C.tag(d, p, -250, 30, "伊勢神宮", "", C.WHITE, 1, 60)
    return im


def counts(t):
    im = C.plain().copy()
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "神明の社の数")
    C.bars(d, [("神社本庁の社名調査", 4425, C.SHINMEI, C.WHITE, ch.at(4)), ("宗教年鑑", 18000, C.SHINMEI, C.WHITE, ch.at(4, "宗教年鑑"))],
           60, 180, 430, 18000, t, bar_h=170, pitch=380, label_w=570, size=60, num=180, pre=lambda v: "約" if v > 9000 else "", ghosts=["神社本庁の社名調査", "宗教年鑑"])
    C.text(d, (632, 380), "八幡に次ぐ 2 位", 80, C.SHINMEI_T, "serif", "la", C.ramp(t, ch.at(4, "八幡に次ぐ")))
    return im


def okage(t):
    t0 = ch.at(5)
    im = C.photo("ise_map", (t - t0) / (ch.at(8) - t0), focus=(0.62, 0.62), z0=1.0, z1=1.3)
    C.shade(im, "t", 0.36, 0.95)
    C.shade(im, "b", 0.7, 0.97)
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "おかげ参り" if t < ch.at(6) else "文政 13 年 (1830 年) のおかげ参り", size=80)
    C.caption(d, "歌川広重「伊勢参宮略図」(1855 年)", y=150)
    a = C.ramp(t, ch.at(6, "東海道"))
    C.text(d, (72, 640), "大津宿を通る人 (役所の書付)", 58, C.SOFT, a=a, stroke=5)
    C.number(d, (72, 890), "7", "万人", 200, a=a, stroke=6, pre="1 日 約")
    b = C.ramp(t, ch.at(7))
    C.text(d, (1000, 640), "参加者", 58, C.SOFT, a=b, stroke=5)
    C.number(d, (1000, 890), "500", "万人？", 200, a=b, stroke=6, pre="約")
    C.text(d, (1210, 640), "疑問を示す研究者も", 58, C.WHITE, a=C.ramp(t, ch.at(7, "研究者")), stroke=5)
    return im


def close(t):
    im = m_three.copy()
    C.shade(im, "l", 0.36)
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "伊勢信仰の広がりを伝える地図", size=72)
    C.tag(d, chubu.xy(*ISE), -250, 30, "伊勢神宮", "", C.WHITE, 1, 60)
    for code, name, w in ((23, "愛知県", "愛知"), (21, "岐阜県", "岐阜"), (16, "富山県", "北陸")):
        C.tag(d, chubu.center(code), 0, 0, name, "", C.SHINMEI_T, C.ramp(t, ch.at(8, w)), 60)
    return im


C.run(ch, [
    (0, region, f"{C.OSM}  |  {C.GSI}"),
    (ch.at(2) - 0.2, names, f"{C.OSM}  |  {C.GSI}"),
    (ch.at(3) - 0.2, spread, f"{C.NENKAN} 本文  |  {C.OSM}  |  {C.GSI}"),
    (ch.at(4) - 0.2, counts, f"{C.YATA}  |  {C.NENKAN} 本文"),
    (ch.at(5) - 0.2, okage, "橘敏夫「三河における文政おかげ参りの類型化」、中井陽一「文政十三年おかげ参りに関する考察」  |  絵: 歌川広重、国立国会図書館 (パブリックドメイン)"),
    (ch.at(8) - 0.2, close, f"{C.OSM}  |  {C.GSI}"),
])
