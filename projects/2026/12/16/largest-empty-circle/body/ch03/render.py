"""Chapter 3 (円の中に眠る町). Script: ../../script.md, section "3."; rules: ../STYLE.md.

    python3 render.py              # candidates/ch03.mp4
    python3 render.py --stills 2   # out/stills.jpg

Scenes (by the narration's lines; the line numbers are lines.json's):
  A  0     map     Hokkaido (CellMap): the top 15 circles drawn in rank order, n/15 counted; 12 are Hokkaido's
  B  1     chart   the top 15 diameters as bars (0 km start), 2nd and 3rd lit with their circle in an inset
  C  2     map     the 3rd circle (Kitami), a marker on the Itomuka mine monument
  D  3     card    a timeline 1930-1980: 1939 start of mercury production, the 1970s closure
  E1 4     map     the 4th circle (Enbetsu), a marker on the Chikubetsu mine of Haboro
  E2 5     photo   Chikubetsu coal mine ruins (Commons, PD) with cards: 1940, 10,000+, 1970, 0 residents now
  F  6     aerial  Lake Shuparo inside the 6th circle (the opening's renderer)
  G  7     photo   Lake Shuparo (Commons, CC BY 4.0) with cards: 20,000 once, 2015 dam
  H  8-9   map     the 9th circle (Tomamae), Sankebetsu marked; cards, no photo and no illustration
  J  10    split   left: the circle that was a mountain from the start; right: four circles of places people left
A counter badge (top left, "n/15" while the circles are drawn, "北海道 12/15" after) stays on every scene.
"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import common as c  # noqa: E402
from common import W, H, ease, ramp, text, font  # noqa: E402

ch = c.Chapter(3)
RANK = c.data("rank")["japan_land_1km"]
HOK = [(i + 1, r) for i, r in enumerate(RANK) if r["pref"] == "北海道"]
assert len(RANK) == 15 and len(HOK) == 12
R = {i + 1: r for i, r in enumerate(RANK)}

# places (OSM points, web mercator converted; see photos.md)
ITOMUKA = (143.2361, 43.6492)       # イトムカ鉱山発祥之地碑
CHIKUBETSU = (141.9407, 44.4100)    # 字築別炭砿
HABORO = (141.9179, 44.3504)        # 字羽幌砿
SANKEBETSU = (141.8364, 44.1602)    # 三毛別 (locality)

P_CHIKU = "commons:築別炭鉱跡.JPG"
P_SHUPARO = "commons:Hokkaido-Shuparo_Lake-xl.jpg"

CR_MAP = c.credits(c.CREDIT_CENSUS, c.CREDIT_LAND)
CR_MARK = c.credits(c.CREDIT_CENSUS, c.CREDIT_LAND, "地名: © OpenStreetMap contributors (ODbL)")
CR_CHIKU = c.credits("写真: wakimasa / Wikimedia Commons (パブリックドメイン)")
CR_SHUPARO = c.credits("写真: Akiko Toshinai (FIND/47) / Wikimedia Commons (CC BY 4.0)")
CR_AERIAL = c.credits(c.CREDIT_MAP, c.CREDIT_CENSUS)

# ---------------------------------------------------------------- times
A0, B0 = 0.0, ch.lines[1]["start"] - 0.1
C0, D0 = ch.at(2, "コノ") - 0.2, ch.lines[3]["start"] - 0.1
E0, E2 = ch.lines[4]["start"] - 0.1, ch.lines[5]["start"] - 0.1
F0, G0 = ch.lines[6]["start"] - 0.2, ch.lines[7]["start"] - 0.1
H0, J0 = ch.lines[8]["start"] - 0.1, ch.lines[10]["start"] - 0.3
END = ch.total
XF = 0.3     # cross-fade

# ---------------------------------------------------------------- helpers
_cm = c.CellMap()
_base: dict = {}


def base(lon, lat, ppd):
    k = (round(lon, 4), round(lat, 4), round(ppd, 1))
    if k not in _base:
        _base[k] = _cm.view(lon, lat, ppd).convert("RGB")
    return _base[k]


def new(img):
    im = img.convert("RGB").copy()
    return im, ImageDraw.Draw(im, "RGBA")


def push_view(lon, lat, p0, p1, u):
    """A slow push in: the base is drawn at p0 (wide) and cropped to the zoom of u. Returns (image, view)."""
    p = p0 * (p1 / p0) ** ease(u)
    s = p0 / p
    im = base(lon, lat, p0)
    cw, chh = W * s, H * s
    x0, y0 = (W - cw) / 2, (H - chh) / 2
    return im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + chh))).resize((W, H), Image.BICUBIC), (lon, lat, p)


def circle_scene_view(r, lon, lat, rpx=330, cx=1180):
    """Centre/ppd so that a circle of radius r km is rpx px, with its centre at x=cx."""
    p0 = rpx / r * 110.95
    k = math.cos(math.radians(lat))
    return lon - (cx - W / 2) / (p0 * k), lat, p0


def badge(d, t):
    """The counter, top left, on every scene."""
    t_a = ch.at(0, "ジョオイジュウ")
    t_12 = ch.at(0, "ジュウ")
    if t < t_a - 0.1:
        return
    if t < t_12:
        n = 0
        for k in range(15):
            if t >= t_a + 0.2 + k * 0.17:
                n = k + 1
        label = f"円 {n}/15"
        sc = 1.0
    else:
        label = "北海道 12/15"
        sc = c.pop(t, t_12, 0.4)
    size = int(46 * sc)
    w = font(size).getlength(label) + 48
    d.rounded_rectangle((40, 30, 40 + w, 30 + size + 26), 14, fill=(22, 22, 29, 225), outline=(150, 166, 200, 255), width=2)
    text(d, (64, 41), label, size)


def dot(d, x, y, label=None, alpha=1.0, side="r", size=44):
    r = 13
    d.ellipse((x - r - 3, y - r - 3, x + r + 3, y + r + 3), fill=(0, 0, 0, int(220 * alpha)))
    d.ellipse((x - r, y - r, x + r, y + r), fill=c.YELLOW + (int(255 * alpha),))
    if label:
        if side == "r":
            text(d, (x + 28, y), label, size, anchor="lm", alpha=alpha, stroke=6)
        else:
            text(d, (x - 28, y), label, size, anchor="rm", alpha=alpha, stroke=6)


def rcard(d, title, sub=None, y=150, alpha=1.0, size=52, title_col=c.WHITE, left=True):
    """A card in the left column (x 60) or right-aligned (x W-60)."""
    w = max(font(size).getlength(title), font(30, True).getlength(sub) if sub else 0) + 64
    x = 60 if left else W - 60 - w
    return c.card(d, x, y, title, sub, alpha=alpha, title_col=title_col, size=size)


def card_h(sub=True, size=52):
    return size + (58 if sub else 0) + 44


def ring(d, cx, cy, rpx, alpha=1.0, width=12):
    width = max(3, min(width, int(rpx / 5)))
    for wd, col in ((width + max(3, width // 2), (0, 0, 0, int(200 * alpha))), (width, c.RED + (int(255 * alpha),))):
        d.ellipse((cx - rpx, cy - rpx, cx + rpx, cy + rpx), outline=col, width=wd)


def panel(lon, lat, r_km, w, h, rpx, grow=1.0, dots=(), alpha=1.0, border=True):
    """A w x h crop of the cell map centred on a circle, the circle drawn on it (red, as everywhere)."""
    ppd = rpx / r_km * 110.95
    full = base(lon, lat, ppd)
    ox, oy = (W - w) // 2, (H - h) // 2
    im = full.crop((ox, oy, ox + w, oy + h))
    d = ImageDraw.Draw(im, "RGBA")
    if grow > 0:
        ring(d, w / 2, h / 2, rpx * ease(grow), alpha)
    for (dlon, dlat) in dots:
        x, y = c.CellMap.px((lon, lat, ppd), dlon, dlat)
        dot(d, x - ox, y - oy)
    if border:
        d.rectangle((0, 0, w - 1, h - 1), outline=(150, 166, 200, 255), width=3)
    return im


# ---------------------------------------------------------------- A: Hokkaido and the 15 circles
VIEW_A = (142.7, 43.45, 235.0)


def scene_a(t):
    im, vw = push_view(VIEW_A[0], VIEW_A[1], VIEW_A[2], VIEW_A[2] * 1.04, (t - A0) / (B0 - A0))
    im, d = new(im)
    t_a = ch.at(0, "ジョオイジュウ")
    for rank, r in HOK:
        t0 = t_a + 0.2 + (rank - 1) * 0.17
        g = ramp(t, t0, 0.3)
        if g <= 0:
            continue
        cx, cy = c.CellMap.px(vw, r["lon"], r["lat"])
        ring(d, cx, cy, r["r_land_1km"] / 110.95 * vw[2] * g, width=6)
        text(d, (cx, cy), str(rank), 34, anchor="mm", alpha=g, stroke=5)
    a = ramp(t, t_a + 0.2 + 4 * 0.17)
    if a > 0:
        text(d, (60, 790), "5位・11位・13位は本州の円", 40, alpha=a, stroke=5)
    return im


# ---------------------------------------------------------------- B: the chart
def scene_b(t):
    im = Image.new("RGB", (W, H), c.DARK)
    d = ImageDraw.Draw(im, "RGBA")
    t2, t3 = ch.at(1, "ニイワ"), ch.at(1, "サンイワ")
    x0, rowh, y0, scale = 500, 50, 112, 480 / 44.0
    lit = 3 if t >= t3 else 2 if t >= t2 else 0
    for i, r in enumerate(RANK):
        rank = i + 1
        a = ramp(t, B0 + 0.2 + i * 0.07, 0.25)
        if a <= 0:
            continue
        y = y0 + i * rowh
        dia = 2 * r["r_land_1km"]
        hl = rank == lit
        col = c.HILITE if hl else c.GREY
        name = r["city"] if r["pref"] == "北海道" else f'{r["city"]}({r["pref"][:-1]})'
        text(d, (96, y + rowh / 2), str(rank), 40, fill=c.WHITE if hl else c.PALE, anchor="rm", alpha=a)
        text(d, (118, y + rowh / 2), name, 40, fill=c.WHITE if (hl or r["pref"] == "北海道") else c.PALE, anchor="lm",
             alpha=a, bold=hl)
        L = dia * scale * ease(min(1, (t - B0 - 0.2 - i * 0.07) / 0.5))
        d.rectangle((x0, y + 8, x0 + L, y + rowh - 8), fill=col + (int(255 * a),))
        text(d, (x0 + L + 14, y + rowh / 2), f"{c.diameter(r['r_land_1km'])} km", 40, fill=c.WHITE if hl else c.PALE,
             anchor="lm", alpha=a)
    d.line((x0, y0, x0, y0 + 15 * rowh), fill=(200, 210, 230, 255), width=2)
    # the inset: the lit circle
    if lit:
        r = R[lit]
        u = ramp(t, t2 if lit == 2 else t3, 0.6)
        p = panel(r["lon"], r["lat"], r["r_land_1km"], 700, 680, 250, grow=u)
        im.paste(p, (1180, 120))
        d = ImageDraw.Draw(im, "RGBA")
        text(d, (1180 + 350, 120 + 40), f"直径 {c.diameter(r['r_land_1km'])} km", 48, anchor="mm", alpha=u, stroke=6)
        text(d, (1530, 812), f"{lit}位 {r['city']}", 44, anchor="mt", alpha=u)
    return im


# ---------------------------------------------------------------- map scenes with a left column of cards
def map_scene(rank, t, t0, t1):
    r = R[rank]
    v0 = circle_scene_view(r["r_land_1km"], r["lon"], r["lat"])
    im, vw = push_view(v0[0], v0[1], v0[2], v0[2] * 1.07, (t - t0) / (t1 - t0))
    im, d = new(im)
    return im, d, vw, r


def circle_on(d, vw, r, t, t0, label=True):
    g = ramp(t, t0, 0.9)
    cx, cy = c.CellMap.px(vw, r["lon"], r["lat"])
    rpx = r["r_land_1km"] / 110.95 * vw[2]
    ring(d, cx, cy, rpx * g)
    if label and g >= 1:
        text(d, (cx, cy - rpx - 30), f"直径 {c.diameter(r['r_land_1km'])} km", 48, anchor="ms", stroke=6)
    return cx, cy, rpx


def scene_c(t):
    im, d, vw, r = map_scene(3, t, C0, D0)
    circle_on(d, vw, r, t, C0 - 0.4)
    rcard(d, "3位 北見市", "大雪山の東", y=150)
    a = ramp(t, ch.at(2, "イト"), 0.3)
    x, y = c.CellMap.px(vw, *ITOMUKA)
    dot(d, x, y, "イトムカ鉱山の跡", alpha=a, side="r")
    return im


def scene_e1(t):
    im, d, vw, r = map_scene(4, t, E0, E2)
    circle_on(d, vw, r, t, ch.at(4, "ヨンイワ"))
    a = ramp(t, ch.at(4, "ヨンイワ"), 0.3)
    rcard(d, "4位 遠別町", "天塩山地", y=150, alpha=a)
    a = ramp(t, ch.at(4, "ハボロ"), 0.3)
    x, y = c.CellMap.px(vw, *CHIKUBETSU)
    dot(d, x, y, "羽幌炭砿の跡 (築別)", alpha=a, side="r")
    return im


def scene_h(t):
    im, d, vw, r = map_scene(9, t, H0, J0)
    tt = ch.at(9, "セン")
    k = ramp(t, tt - 0.5, 0.8)
    if k > 0:                                    # a quiet tint for the lines about 1915 (map and text only)
        im = Image.blend(im, Image.new("RGB", (W, H), (0, 0, 0)), 0.2 * k)
        d = ImageDraw.Draw(im, "RGBA")
    circle_on(d, vw, r, t, ch.at(8, "キュウイノ"))
    cards = [
        (tt, "1915年12月", "三毛別の開拓地"),
        (ch.at(9, "シチニンノ"), "7人が亡くなる", "ヒグマ 1頭による"),
        (ch.at(9, "サンケベツヒグマ"), "三毛別羆事件", None),
        (ch.at(9, "ヤガテ"), "その後、無人の地に", None),
    ]
    active = [cd for cd in cards if t >= cd[0]]
    if not active:                                # the rank card, until the first text card replaces it
        a = ramp(t, ch.at(8, "キュウイノ"), 0.3)
        rcard(d, "9位 苫前町", "直径 26 km", y=150, alpha=a)
    y = 150
    for ta, title, sub in active[-3:]:            # at most three cards at once, the oldest dropped
        rcard(d, title, sub, y=y, alpha=ramp(t, ta, 0.4), size=48)
        y += card_h(bool(sub), 48) + 18
    a = ramp(t, ch.at(8, "サンケベツ"), 0.3)
    x, y = c.CellMap.px(vw, *SANKEBETSU)
    dot(d, x, y, "三毛別", alpha=a, side="l")
    return im


# ---------------------------------------------------------------- D: a timeline
def scene_d(t):
    im = Image.new("RGB", (W, H), c.DARK)
    d = ImageDraw.Draw(im, "RGBA")
    a = ramp(t, D0 + 0.1)
    text(d, (W / 2, 200), "イトムカ鉱山 (北見市)", 64, anchor="mm", alpha=a)
    x0, x1, y = 200, 1720, 600
    yr0, yr1 = 1930, 1980
    X = lambda yr: x0 + (yr - yr0) / (yr1 - yr0) * (x1 - x0)
    d.line((x0, y, x1, y), fill=(200, 210, 230, 255), width=4)
    for yr in range(1930, 1981, 10):
        d.line((X(yr), y - 12, X(yr), y + 12), fill=(200, 210, 230, 255), width=3)
        text(d, (X(yr), y + 24), f"{yr}", 40, fill=c.PALE, anchor="mt")
    t39 = ch.at(3, "セン")
    t70 = ch.at(3, "ナナジュウネンダイニ") - 0.9
    tbest = ch.at(3, "トオヨオイチノ")
    tclose = ch.at(3, "ヘエザン")
    k = ramp(t, t39, 0.35)
    if k > 0:
        r = 18 * c.pop(t, t39, 0.4)
        d.ellipse((X(1939) - r, y - r, X(1939) + r, y + r), fill=c.WHITE + (255,), outline=(0, 0, 0, 255), width=3)
        d.line((X(1939), y - 24, X(1939), y - 110), fill=(200, 210, 230, int(255 * k)), width=3)
        text(d, (X(1939) - 20, y - 125), "1939年", 56, anchor="lb", alpha=k)
        text(d, (X(1939) - 20, y - 125 - 70), "水銀の生産を始める", 48, anchor="lb", alpha=k)
    k = ramp(t, tbest, 0.4)
    if k > 0:
        text(d, (X(1939) - 20, y + 130), "東洋一の水銀鉱山と呼ばれる", 48, anchor="lm", alpha=k)
    k = ramp(t, t70, 0.5)
    if k > 0:
        xa, xb = X(1970), X(1980)
        d.rectangle((xa, y - 16, xa + (xb - xa) * k, y + 16), fill=c.GREY + (255,))
        text(d, ((xa + xb) / 2, y - 60), "1970年代", 56, anchor="mb", alpha=k)
    k = ramp(t, tclose - 0.1, 0.4)
    if k > 0:
        text(d, ((X(1970) + X(1980)) / 2, y - 130), "閉山", 56, anchor="mb", alpha=k)
    return im


# ---------------------------------------------------------------- photos and aerial
def photo_scene(ref, t, t0, t1, focus=(0.5, 0.5), zoom=(1.0, 1.08)):
    return c.photo_frame(c.photo(ref), t, t0, t1, zoom=zoom, focus=focus).convert("RGB")


def scene_e2(t):
    im = photo_scene(P_CHIKU, t, E2, F0, focus=(0.3, 0.5))
    d = ImageDraw.Draw(im, "RGBA")
    items = [(ch.at(5, "セン"), "1940年", "羽幌炭砿を開く"),
             (ch.at(5, "イチマンニン"), "人口 1万人超", "炭鉱の町"),
             (ch.at(5, "ナナジュウネンニ") - 0.5, "1970年", "閉山"),
             (ch.at(5, "ダレモ"), "いま、一帯の住人 0人", None)]
    y = 150
    for ta, title, sub in items:
        a = ramp(t, ta, 0.4)
        if a > 0:
            if title.startswith("いま"):
                w = font(52).getlength(title) + 64
                x = W - 60 - w
                d.rounded_rectangle((x, y, x + w, y + 52 + 44), 16, fill=(22, 22, 29, int(215 * a)),
                                    outline=(150, 166, 200, int(255 * a)), width=2)
                head = "いま、一帯の住人 "
                text(d, (x + 32, y + 22), head, 52, alpha=a)
                text(d, (x + 32 + font(52).getlength(head), y + 22), "0人", 52, fill=c.YELLOW, alpha=a)
            else:
                rcard(d, title, sub, y=y, alpha=a, left=False)
        y += card_h(bool(sub)) + 22
    return im


def scene_f(t):
    im = c.aerial_frame(F_FRAMES, F0, t).convert("RGB")
    d = ImageDraw.Draw(im, "RGBA")
    y1 = 150
    a = ramp(t, ch.at(6, "ロクイノ"), 0.3)
    rcard(d, "6位 夕張市", "夕張山地 直径 30 km", y=y1, alpha=a)
    y2 = y1 + card_h() + 20
    a = ramp(t, ch.at(6, "シュウ"), 0.3)
    c.card(d, 60, y2, "シューパロ湖", alpha=a)
    y3 = y2 + card_h(False) + 20
    a = ramp(t, ch.at(6, "オオユウバリ"), 0.3)
    c.card(d, 60, y3, "湖の底: 大夕張 鹿島地区", alpha=a, size=44)
    return im


def scene_g(t):
    im = photo_scene(P_SHUPARO, t, G0, H0, focus=(0.7, 0.5), zoom=(1.0, 1.1))
    d = ImageDraw.Draw(im, "RGBA")
    items = [(ch.at(7, "カシマチクニ"), "旧 鹿島地区", "かつて 2万人 (夕張市の記述)"),
             (ch.at(7, "ニセンジュウ"), "2015年", "夕張シューパロダムが完成"),
             (ch.at(7, "カシマチクワ"), "鹿島地区は湖に沈んだ", None)]
    y = 150
    for ta, title, sub in items:
        a = ramp(t, ta, 0.4)
        if a > 0:
            rcard(d, title, sub, y=y, alpha=a, left=True)
        y += card_h(bool(sub)) + 22
    return im


# ---------------------------------------------------------------- J: two kinds of emptiness
def scene_j(t):
    im = Image.new("RGB", (W, H), c.DARK)
    d = ImageDraw.Draw(im, "RGBA")
    t_two = ch.at(10, "フタツノ")
    t_l = ch.at(10, "サイショカラ")
    t_r = ch.at(10, "ヒトガ")
    k = ramp(t, t_two - 0.2, 0.4)
    d.line((W // 2, 130, W // 2, 880), fill=(200, 210, 230, int(255 * k)), width=3)
    ka = ramp(t, t_l, 0.4)
    kb = ramp(t, t_r, 0.4)
    text(d, (W / 4, 160), "最初から山だった空白", 58, anchor="mm", alpha=ramp(t, t_l - 0.6, 0.4))
    text(d, (W * 3 / 4, 160), "人が去ってできた空白", 58, anchor="mm", alpha=ramp(t, t_r - 0.6, 0.4))
    if ka > 0:
        r = R[1]
        p = panel(r["lon"], r["lat"], r["r_land_1km"], 880, 600, 270, grow=ramp(t, t_l, 0.8))
        im.paste(p, (40, 220))
        d = ImageDraw.Draw(im, "RGBA")
        text(d, (W / 4, 850), "日高山脈  直径 44 km", 44, anchor="mm", alpha=ka, stroke=5)
    items = [(3, "イトムカ", [ITOMUKA]), (4, "羽幌炭砿", [CHIKUBETSU, HABORO]),
             (6, "シューパロ湖", []), (9, "三毛別", [SANKEBETSU])]
    for n, (rank, label, dots) in enumerate(items):
        tt = t_r - 0.5 + n * 0.2
        a = ramp(t, tt, 0.3)
        if a <= 0:
            continue
        r = R[rank]
        pw, ph = 440, 320
        px, py = 1000 + (n % 2) * 460, 220 + (n // 2) * 340
        p = panel(r["lon"], r["lat"], r["r_land_1km"], pw, ph, 120, grow=ramp(t, tt, 0.4), dots=dots)
        im.paste(Image.blend(Image.new("RGB", (pw, ph), c.DARK), p, a), (px, py))
        d = ImageDraw.Draw(im, "RGBA")
        text(d, (px + pw / 2, py + ph - 8), label, 40, anchor="mb", alpha=a, stroke=6)
    return im


# ---------------------------------------------------------------- the whole
SCENES = [(A0, B0, scene_a, CR_MAP), (B0, C0, scene_b, c.credits(c.CREDIT_CENSUS, c.CREDIT_LAND)),
          (C0, D0, scene_c, CR_MARK), (D0, E0, scene_d, c.credits("鉱山の年: 北見市、環境省の資料")),
          (E0, E2, scene_e1, CR_MARK), (E2, F0, scene_e2, CR_CHIKU),
          (F0, G0, scene_f, CR_AERIAL), (G0, H0, scene_g, CR_SHUPARO),
          (H0, J0, scene_h, CR_MARK), (J0, END + 1, scene_j, CR_MARK)]
F_FRAMES = None


def aerial_prepare():
    global F_FRAMES
    r = R[6]
    ov = [{"type": "line", "coords": c.circle_coords(r["lon"], r["lat"], r["r_land_1km"]), "color": "#ff2b2b",
           "width": 14, "draw": [-0.005, 0.22]}]
    dur = G0 - F0 + 0.4
    F_FRAMES = c.aerial(HERE, "shuparo", dur, c.cam([142.16, 43.11], 10.3, 50, 340),
                        c.cam([142.085, 43.06], 11.1, 55, 335), overlays=ov, exaggeration=1.5)


def frame(t):
    k = len(SCENES) - 1
    for i, (a, b, fn, cr) in enumerate(SCENES):
        if t < b:
            k = i
            break
    a, b, fn, cr = SCENES[k]
    im = fn(t)
    if k > 0 and t < a + XF:
        pfn, pcr = SCENES[k - 1][2], SCENES[k - 1][3]
        u = ease((t - a) / XF)
        im = Image.blend(pfn(t), im, u)
        cr = cr if u > 0.5 else pcr
    d = ImageDraw.Draw(im, "RGBA")
    badge(d, t)
    c.subtitles(d, t, ch)
    c.credit_bar(d, cr)
    return im.convert("RGBA")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", type=float)
    a = ap.parse_args()
    aerial_prepare()
    if a.stills:
        print(c.contact_sheet(frame, ch, HERE / "out" / "stills.jpg", a.stills))
    else:
        print(c.render(frame, ch, HERE / "candidates" / "ch03.mp4"))


if __name__ == "__main__":
    main()
