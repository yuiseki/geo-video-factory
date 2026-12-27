"""川を境にすみ分ける、埼玉と東京の氷川、久伊豆、香取。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402
from common import H, W, Image, ImageDraw  # noqa: E402

import json  # noqa: E402

import numpy as np  # noqa: E402

ch = C.Chapter(8)
jp = C.japan()
m_jp, m_jp2 = jp.paint(C.top_colors()), jp.paint(C.top_colors(), [11, 13])
kanto = C.Map(lon0=138.52, lat1=36.36, k=1060, detail="kanto")
near = C.Map(lon0=138.80, lat1=36.31, k=1500, detail="kanto")      # 川と 3 つの系統を重ねる場面は、もう一段寄る
m_k, m_n = kanto.paint(None, [11, 13]), near.paint(None, [11, 13])
s = C.shrines()
name = s["name"]
hik = s["kei"] == "氷川"
his = np.char.find(name, "久伊豆") >= 0
kat = np.char.find(name, "香取") >= 0
L_WIDE = kanto.dots(hik, C.HIKAWA, 7, 0.2)
L_HIK, L_HIS, L_KAT = (near.dots(m, c, r, 0.2) for m, c, r in ((hik, C.HIKAWA, 8), (his, C.HISAIZU, 11), (kat, C.KATORI, 8)))
assert hik.sum() == 170 and his.sum() == 14, (hik.sum(), his.sum())


def _rivers():
    im = Image.new("RGBA", (W, H), (*C.RIVER, 0))
    d = ImageDraw.Draw(im)
    for f in json.loads((C.CACHE / "saitama_rivers.geojson").read_text(encoding="utf-8"))["features"]:
        g = f["geometry"]
        for line in g["coordinates"] if g["type"] == "MultiLineString" else [g["coordinates"]]:
            d.line([near.xy(la, lo) for lo, la, *_ in line], fill=(*C.RIVER, 235), width=8 if f["properties"]["name"] in ("荒川", "利根川", "江戸川") else 5, joint="curve")
    return im


L_RIV = _rivers()
RIVERS = [("荒川", 36.03, 139.44), ("利根川", 35.895, 140.10), ("元荒川", 36.06, 139.575), ("綾瀬川", 35.90, 139.755), ("中川", 35.985, 139.835)]


def zoom(t):
    u = C.ease((t - ch.at(0, "次は")) / (ch.at(1) - ch.at(0, "次は")))
    if u <= 0:
        im = m_jp.copy()
    else:
        k = 1 / (1 + 8 * u ** 1.6)
        cx, cy = C.lerp(W / 2, jp.xy(35.9, 139.4)[0], min(1, u * 1.6)), C.lerp(H / 2, jp.xy(35.9, 139.4)[1], min(1, u * 1.6))
        x0, y0 = min(max(cx - W * k / 2, 0), W - W * k), min(max(cy - H * k / 2, 0), H - H * k)
        im = m_jp2.resize((W, H), Image.BILINEAR, (x0, y0, x0 + W * k, y0 + H * k))
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "埼玉と東京の神社", size=72)
    return im


def base(t, rivers=1.0, layers=(), ground=None):
    im = (ground or m_n).copy()
    C.lay(im, L_RIV, rivers)
    for layer, a in layers:
        C.lay(im, layer, a)
    C.shade(im, "l", 0.36)
    return im


def labels(d, a=1.0, extra=0.0):
    """いつも出すのは、境目になる 3 つの川だけ。綾瀬川と中川 (extra) は、語りが名前を言うあいだだけ出す。"""
    for n, la, lo in RIVERS:
        x, y = near.xy(la, lo)
        C.text(d, (x, y), n, 56, C.RIVER, "sans", "mm", a if n in ("荒川", "元荒川", "利根川") else extra, 5)


def hikawa(t):
    im = base(t, 0, [(L_WIDE, C.ramp(t, ch.at(1, "氷川"), 0.8))], m_k)
    d = ImageDraw.Draw(im, "RGBA")
    if t < ch.at(1, "氷川"):                          # 名前を言うまでは、問いと県の名前だけを出す
        C.title(d, "埼玉と東京の神社", size=72)
        C.text(d, (72, 230), "この地域だけに", 104, kind="serif", stroke=7)
        C.text(d, (72, 370), "集まる神様は？", 104, kind="serif", stroke=7)
        C.tag(d, kanto.xy(35.99, 139.72), 0, 0, "埼玉県", "", C.WHITE, 1, 84)
        C.tag(d, kanto.center(13), 160, 0, "東京都", "", C.WHITE, 1, 84)
        return im
    C.title(d, "埼玉と東京に集まる氷川神社", size=72)
    if t < ch.at(3):
        a = C.ramp(t, ch.at(2))
        C.text(d, (72, 230), "地図データ", 64, C.SOFT, a=a)
        C.number(d, (72, 500), "161", "/ 170 社", 180, C.HIKAWA, a, stroke=6)
        C.number(d, (72, 760), "95", "%", 240, C.HIKAWA, C.ramp(t, ch.at(2, "95")), stroke=6)
    else:
        a = C.ramp(t, ch.at(3))
        C.text(d, (72, 180), "国の資料に載っている", 64, C.SOFT, a=a, stroke=5)
        C.text(d, (72, 264), "7 つの都道県の合計", 64, C.SOFT, a=a, stroke=5)
        C.number(d, (72, 520), "221", "/ 229 社", 180, C.HIKAWA, C.ramp(t, ch.at(3, "合わせて")), stroke=6)
        C.number(d, (72, 780), "97", "%", 240, C.HIKAWA, C.ramp(t, ch.at(3, "97")), stroke=6)
    return im


def bands(t):
    a5, a6, a7 = C.ramp(t, ch.at(5, "アクア"), 0.8), C.ramp(t, ch.at(6, "今度は"), 0.8), C.ramp(t, ch.at(7, "久伊豆"), 0.8)
    im = base(t, C.ramp(t, ch.at(4), 0.8), [(L_HIK, a5), (L_KAT, a6), (L_HIS, a7)])
    d = ImageDraw.Draw(im, "RGBA")
    labels(d, C.ramp(t, ch.at(4), 0.8), C.ramp(t, ch.at(6)) * (1 - C.ramp(t, ch.at(7))))
    C.title(d, "川を境に、神社の系統が変わる", size=72)
    for k, (n, c, a) in enumerate((("氷川神社", C.HIKAWA, a5), ("久伊豆神社", C.HISAIZU, a7), ("香取神社", C.KATORI, a6))):
        y = 170 + k * 130
        d.ellipse((72, y + 26, 120, y + 74), fill=C.rgba(c, a))
        C.text(d, (140, y), n, 84, c, "serif", a=a, stroke=5)
    if t >= ch.at(8):
        a8 = C.ramp(t, ch.at(8, "14社"))
        C.text(d, (72, 676), "地図にある久伊豆神社", 60, C.WHITE, a=a8, stroke=5)
        C.number(d, (72, 890), "14", "社", 170, C.HISAIZU, a8, stroke=7)
    return im


def quote(t):
    """引用だけを読ませる。川と 3 つの系統の点は、暗くして後ろに残す。"""
    im = Image.blend(base(t, 1, [(L_HIK, 1), (L_KAT, 1), (L_HIS, 1)]), C.plain(), 0.72)
    d = ImageDraw.Draw(im, "RGBA")
    a, b = C.ramp(t, ch.at(9)), C.ramp(t, ch.at(9, "宗教圏"))
    C.text(d, (120, 190), "「古代は", 116, kind="serif", a=a, stroke=6)
    C.text(d, (178, 350), "各河川の区切りによって", 116, kind="serif", a=a, stroke=6)
    C.text(d, (178, 510), "宗教圏が異なり」", 116, C.RIVER, "serif", a=b, stroke=6)
    C.text(d, (178, 730), "国土交通省 関東地方整備局の資料より", 60, C.SOFT, a=a, stroke=5)
    return im


def omiya(t):
    t0 = ch.at(10)
    im = C.photo("hikawa", (t - t0) / (ch.at(11) - t0), z0=1.15, z1=1.25, focus=(0.5, 0.4))
    C.shade(im, "b", 0.7, 0.92)
    d = ImageDraw.Draw(im, "RGBA")
    C.caption(d, "武蔵一宮 氷川神社 (さいたま市大宮区)")
    C.number(d, (72, 760), "1868", "年", 220, stroke=6)
    C.text(d, (72, 880), "武蔵国の鎮守、勅祭の社に", 90, kind="serif", anchor="ls", a=C.ramp(t, ch.at(10, "武蔵国")), stroke=6)
    return im


def close(t):
    im = base(t, 1, [(L_HIK, 1), (L_KAT, 1), (L_HIS, 1)])
    d = ImageDraw.Draw(im, "RGBA")
    C.text(d, (72, 250), "いつも渡る川が、", 84, kind="serif", stroke=6)
    C.text(d, (72, 380), "信仰の境界線", 108, kind="serif", a=C.ramp(t, ch.at(11, "古代")), stroke=6)
    C.text(d, (72, 540), "だったのかもしれない", 64, kind="serif", a=C.ramp(t, ch.at(11, "古代")), stroke=6)
    return im


MLIT = "国土交通省 関東地方整備局「荒川流域で祀られている水の神様」"
RIV = "神社と川: © OpenStreetMap contributors (2026-08)"
C.run(ch, [
    (0, zoom, f"{C.OSM}  |  {C.GSI}"),
    (ch.at(1) - 0.2, hikawa, f"{C.OSM}  |  {MLIT}  |  {C.GSI}"),
    (ch.at(4) - 0.2, bands, f"{RIV}  |  {MLIT}  |  {C.GSI}"),
    (ch.at(9) - 0.2, quote, f"{MLIT}  |  {RIV}  |  {C.GSI}"),
    (ch.at(10) - 0.2, omiya, "武蔵一宮氷川神社 公式サイト  |  写真: Nori Norisa / Wikimedia Commons (CC BY 2.0)、切り抜き"),
    (ch.at(11) - 0.2, close, f"{RIV}  |  {C.GSI}"),
])
