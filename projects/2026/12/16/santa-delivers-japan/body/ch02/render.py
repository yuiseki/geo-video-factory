"""Chapter 2 (子どもはどこにいるのか). Script: ../../script.md, section "2."; rules: ../STYLE.md.

    python3 render.py              # candidates/ch02.mp4
    python3 render.py --stills 2   # out/stills.jpg

Seven scenes: Japan's glow zooming to the top square (flat map), a photo of the towers round Musashi-Kosugi, a bar
chart of the top prefectures, Hokkaido and Tokyo to one scale, two share cards, the 1955/2020 bars, and the closing
map that counts squares instead of children.
"""
from __future__ import annotations

import argparse
import math
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import common as c  # noqa: E402
from common import W, H, YELLOW, RED, HILITE, GREY, WHITE, PALE, DARK  # noqa: E402

ch = c.Chapter(2)
PREF = c.data("pref_route")
TOP = c.data("top_cells")[0]
T = ch.at
CELL = tuple(TOP["lonlat"])          # 139.65625, 35.57083 (川崎市中原区, 4,343 人)
PHOTO_REF = "commons:Daikanyama_and_Musashikosugi_seen_from_Shibuya_Stream.jpg"

CREDIT_STATS = "割合: 総務省統計局 統計トピックス No.145 (2024年10月1日)"
CREDIT_HISTORY = "1955年・2020年: 総務省統計局 統計トピックス No.148 (国勢調査)"
CREDIT_PHOTO = "写真: Syced / Wikimedia Commons (CC0)"


def layer():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im, "RGBA")


def on_dark(fn):
    """Scenes draw on a transparent layer (so alpha blends), then sit on the night background."""
    def wrapped(t):
        base, _ = c.canvas()
        return over(base, fn(t))
    wrapped.__name__ = fn.__name__
    return wrapped


def over(base, im):
    base.alpha_composite(im)
    return base


# ================================================================ scene 1: Japan glow, zoom to the top square
Z0, Z1 = 4.55, 8.45                   # zoom start / landing (the landing is where the narration says 中原区)
J = c.japan()
JVIEW = (J.lon_c, J.lat_c, 4500.0)
END_KM = 40.0


def view_at(t):
    u = c.ease((t - Z0) / (Z1 - Z0))
    km = math.exp(math.log(JVIEW[2]) + (math.log(END_KM) - math.log(JVIEW[2])) * u)
    w = u ** 1.3
    return JVIEW[0] + (CELL[0] - JVIEW[0]) * w, JVIEW[1] + (CELL[1] - JVIEW[1]) * w, km


@lru_cache(maxsize=4)
def map_composite(view):
    fm = c.FlatMap(view[0], view[1], view[2], veil=0.6 if view[2] < 100 else 0.55)
    im = fm.base()
    im.alpha_composite(fm.children())
    return im, fm


def scene_map(t):
    if t >= Z1:
        view = (CELL[0], CELL[1], END_KM)
    elif t > Z0:
        view = tuple(round(v, 4) for v in view_at(t))
    else:
        view = JVIEW
    im, fm = map_composite(view)
    im = im.copy()
    a = c.ramp(t, 0.0, 0.9)
    if a < 1:
        im = Image.blend(Image.new("RGBA", (W, H), DARK + (255,)), im, a)
    lay, d = layer()
    c.legend(d, children=True, road=False, alpha=a)
    x, y = (float(v) for v in fm.xy(*CELL))
    # the place names, the moment the narration says them (the label rides with the square)
    s = None
    if t >= T(1, "カナガワケン"):
        s = "神奈川県"
    if t >= T(1, "カワサキシ"):
        s = "神奈川県川崎市"
    if t >= T(1, "ナカハラクニ"):
        s = "神奈川県川崎市中原区"
    if s:
        lx = min(x + 70, W - 40 - c.font(60).getlength("神奈川県川崎市中原区")) if t < Z1 else x - 600
        ly = y - 100 if t < Z1 else y - 170
        c.text(d, (lx, ly), s, 60, bold=True, stroke=5, alpha=c.ramp(t, T(1, "カナガワケン"), 0.3))
    if t >= T(1, "イチキロ"):
        pa = c.ramp(t, T(1, "イチキロ"), 0.3)
        d.rectangle((x - 24, y - 24, x + 24, y + 24), fill=YELLOW + (int(255 * pa),), outline=WHITE + (int(255 * pa),), width=5)
        c.text(d, (x, y + 40), "1km四方", 44, anchor="ma", bold=True, stroke=4, alpha=pa)
    if t >= T(1, "ヨンセン"):
        k = c.pop(t, T(1, "ヨンセン"), 0.4)
        ca = c.ramp(t, T(1, "ヨンセン"), 0.25)
        cx, cy = 1520, 470
        c.card(d, (cx - 340, cy - 130, cx + 340, cy + 130), ca)
        c.text(d, (cx, cy - 70), "いちばん子どもの多いマス", 40, anchor="mm", fill=PALE, alpha=ca)
        c.text(d, (cx, cy + 25), "4,343人", int(124 * k), anchor="mm", fill=YELLOW, bold=True, alpha=ca, stroke=4)
        d.line((x + 34, y, cx - 340, cy), fill=WHITE + (int(150 * ca),), width=2)
    return over(im, lay)


# ================================================================ scene 2: the towers round Musashi-Kosugi (photo)
PH0, PH1 = 12.45, 15.14


@lru_cache(maxsize=1)
def _photo():
    return c.photo(PHOTO_REF)


def scene_photo(t):
    img = _photo()
    iw, ih = img.size
    u = c.ease((t - PH0) / (PH1 - PH0))
    cw = (0.70 + (0.44 - 0.70) * u) * iw
    chh = cw * 9 / 16
    cx = (0.68 + (0.755 - 0.68) * u) * iw
    cy = (0.40 + (0.375 - 0.40) * u) * ih
    cx = min(max(cx, cw / 2), iw - cw / 2)
    cy = min(max(cy, chh / 2), ih - chh / 2)
    im = img.resize((W, H), Image.LANCZOS, box=(cx - cw / 2, cy - chh / 2, cx + cw / 2, cy + chh / 2)).convert("RGBA")
    lay, d = layer()
    al = c.ramp(t, PH0 + 0.2, 0.4)
    d.rectangle((0, 770, W, 880), fill=(0, 0, 0, int(110 * al)))
    c.text(d, (70, 800), "武蔵小杉駅周辺の高層住宅 (川崎市中原区)", 48, bold=True, stroke=4, alpha=al)
    c.card(d, (1300, 70, 1880, 290), al)
    c.text(d, (1590, 95), "1km四方に", 44, anchor="ma", fill=PALE, alpha=al)
    c.text(d, (1590, 160), "4,343人", 100, anchor="ma", fill=YELLOW, bold=True, alpha=al)
    return over(im, lay)


# ================================================================ scene 3: the prefectures' children (bars from 0)
C0 = T(2)
BARS = ["東京都", "神奈川県", "大阪府", "愛知県", "北海道"]
BAR_T = {"東京都": T(2, "トオキョオト"), "神奈川県": T(2, "カナガワケン"), "大阪府": T(2, "オオサカフノ")}
AX0, AX1, AXMAX = 470, 1560, 1_600_000
VAL_LABEL = {"東京都": "157万人", "神奈川県": "108万人", "大阪府": "103万人", "愛知県": "97万人", "北海道": "56万人"}


@on_dark
def scene_bars(t):
    im, d = layer()
    xs = lambda v: AX0 + (AX1 - AX0) * v / AXMAX
    c.text(d, (W / 2, 70), "都道府県の子どもの数 (0〜14歳)", 52, anchor="mm", bold=True, stroke=3)
    for v, lab in [(0, "0"), (500_000, "50万人"), (1_000_000, "100万人"), (1_500_000, "150万人")]:
        d.line((xs(v), 170, xs(v), 800), fill=(70, 80, 105, 255), width=2)
        c.text(d, (xs(v), 815), lab, 36, anchor="ma", fill=PALE)
    grow = c.ramp(t, C0 + 1.2, 1.2)
    for i, p in enumerate(BARS):
        y = 180 + i * 122
        hot = p in BAR_T and t >= BAR_T[p]
        c.text(d, (AX0 - 24, y + 46), p, 50, anchor="rm", bold=True)
        w = (xs(PREF[p]["children"]) - AX0) * grow
        d.rectangle((AX0, y, AX0 + w, y + 92), fill=(HILITE if hot else GREY) + (255,))
        if grow > 0.98:
            c.text(d, (AX0 + w + 20, y + 46), VAL_LABEL[p], 52, anchor="lm", bold=True)
    la = c.ramp(t, T(2, "ヒャク"), 0.4)
    if la > 0:
        xl = xs(1_000_000)
        for yy in range(170, 800, 26):
            d.line((xl, yy, xl, yy + 14), fill=WHITE + (int(255 * la),), width=4)
        c.text(d, (xl, 148), "100万人", 44, anchor="ms", bold=True, alpha=la, stroke=3)
    return im


# ================================================================ scene 4: Hokkaido and Tokyo, to one scale
KMPX = 0.68
PANEL = (900, 700)
PX = {"北海道": 30, "東京都": 990}
PY = 80


@lru_cache(maxsize=2)
def pref_panel(pref, code, lon_c, lat_c):
    w, h = PANEL
    im = Image.new("RGBA", (w, h), (14, 20, 36, 255))
    d = ImageDraw.Draw(im, "RGBA")
    kx = 111.32 * math.cos(math.radians(lat_c)) / KMPX
    ky = 111.32 / KMPX
    for ring in c.pref_outline(code):
        pts = [(w / 2 + (lo - lon_c) * kx, h / 2 - (la - lat_c) * ky) for lo, la in ring]
        if any(-50 < x < w + 50 and -50 < y < h + 50 for x, y in pts):
            d.line(pts, fill=(120, 132, 160, 170), width=2)
    lon, lat, _, _ = c.route()
    m = np.array(c.data("route_pref")) == pref
    for x, y in zip(w / 2 + (lon[m] - lon_c) * kx, h / 2 - (lat[m] - lat_c) * ky):
        if 0 <= x < w and 0 <= y < h:
            d.rectangle((x - 1, y - 1, x + 1, y + 1), fill=YELLOW + (235,))
    return im


def count_up(t, a, v, d=0.9):
    return int(round(v * c.ease((t - a) / d)))


@on_dark
def scene_pair(t):
    im, d = layer()
    items = [("北海道", 1, 142.5, 43.5, T(3, "ホッカイドオワ"), T(3, "キュウセン"), T(3, "ゴジュウ")),
             ("東京都", 13, 139.4, 35.7, T(4, "トオキョオトノ"), T(4, "ロクバイノ"), T(4, "サンブンノ"))]
    for pref, code, lo, la, ta, tm, tk in items:
        pa = c.ramp(t, ta - 0.15, 0.5)
        if pa <= 0:
            continue
        x0 = PX[pref]
        im.alpha_composite(c.fade(pref_panel(pref, code, lo, la), pa), (x0, PY))
        c.text(d, (x0 + 24, PY + 16), pref, 60, bold=True, stroke=5, alpha=pa)
        v = PREF[pref]
        xr, yb = x0 + PANEL[0] - 24, PY + PANEL[1] - 20
        c.card(d, (xr - 470, yb - 190, xr + 14, yb + 14), pa * 0.9, fill=(14, 20, 36))
        ca = c.ramp(t, tm - 0.1, 0.3)
        n = f"{count_up(t, tm, v['squares']):,}"
        c.text(d, (xr, yb - 70), "マス", 48, anchor="rs", alpha=ca, stroke=3)
        c.text(d, (xr - c.font(48).getlength("マス") - 14, yb - 70), n, 92, anchor="rs", bold=True, fill=YELLOW, alpha=ca, stroke=4)
        ka = c.ramp(t, tk - 0.1, 0.3)
        c.text(d, (xr, yb), f"子ども {count_up(t, tk, round(v['children'] / 10000)):,}万人", 52, anchor="rs", bold=True, alpha=ka, stroke=4)
    for lab, tt, y, xc in [("6倍", T(4, "ロクバイノ"), 820, 760), ("3分の1", T(4, "サンブンノ"), 820, 1160)]:
        a = c.ramp(t, tt, 0.25)
        if a > 0:
            k = c.pop(t, tt, 0.4)
            c.card(d, (xc - 130, y - 42, xc + 130, y + 42), a, outline=HILITE)
            c.text(d, (xc, y), lab, int(58 * k), anchor="mm", fill=HILITE, bold=True, alpha=a)
    return im


# ================================================================ scene 5: the share of children
S0 = T(5)


@on_dark
def scene_share(t):
    im, d = layer()
    c.text(d, (W / 2, 80), "人口にしめる、子どもの割合 (0〜14歳)", 52, anchor="mm", bold=True, stroke=3)
    cards = [("沖縄県", 15.8, T(5, "オキナワケンデ"), T(5, "ジュウ"), 130, "いちばん高い"),
             ("秋田県", 8.8, T(5, "アキタケンデ"), T(5, "ハッテン"), 1010, "いちばん低い")]
    for name, pct, tn, tv, x0, tag in cards:
        a = c.ramp(t, tn - 0.3, 0.5)
        if a <= 0:
            continue
        hot = t >= tn
        col = HILITE if hot else GREY
        c.card(d, (x0, 150, x0 + 780, 760), a, outline=HILITE if hot else (120, 140, 180))
        c.text(d, (x0 + 390, 225), name, 80, anchor="mm", bold=True, alpha=a)
        c.text(d, (x0 + 390, 305), tag, 44, anchor="mm", fill=PALE, alpha=a)
        va = c.ramp(t, tv, 0.25)
        k = c.pop(t, tv, 0.4)
        c.text(d, (x0 + 390, 440), f"{pct:.1f}%", int(180 * k), anchor="mm", bold=True, fill=HILITE if hot else WHITE, alpha=va, stroke=4)
        bx0, bx1, by = x0 + 60, x0 + 720, 600
        d.rectangle((bx0, by, bx1, by + 56), fill=(40, 50, 75, int(255 * a)))
        d.rectangle((bx0, by, bx0 + (bx1 - bx0) * pct / 20 * c.ease((t - tv) / 0.9), by + 56), fill=col + (int(255 * va),))
        c.text(d, (bx0, by + 70), "0", 34, fill=PALE, alpha=a)
        c.text(d, (bx1, by + 70), "20%", 34, anchor="ra", fill=PALE, alpha=a)
    return im


# ================================================================ scene 6: 1955 and 2020
H0 = T(6)
BX = {1955: 560, 2020: 1260}


@on_dark
def scene_history(t):
    im, d = layer()
    c.text(d, (W / 2, 70), "日本の子どもの数 (0〜14歳)", 52, anchor="mm", bold=True, stroke=3)
    y0, ytop, vmax = 800, 270, 3000
    ys = lambda v: y0 - (y0 - ytop) * v / vmax
    for v in (0, 1000, 2000, 3000):
        d.line((300, ys(v), 1700, ys(v)), fill=(70, 80, 105, 255), width=2)
        c.text(d, (280, ys(v)), "0" if v == 0 else f"{v}万人", 34, anchor="rm", fill=PALE)
    bars = [(1955, 2980, T(6, "ゴネンニ")), (2020, 1503, T(6, "ニジュウネンニワ"))]
    for yr, v, ta in bars:
        g = c.ease((t - ta) / 1.1)
        hot = t >= ta and (yr == 2020 or t < bars[1][2])
        x = BX[yr]
        c.text(d, (x, y0 + 28), f"{yr}年", 50, anchor="ma", bold=True)
        top = y0 - (y0 - ys(v)) * g
        d.rectangle((x - 150, top, x + 150, y0), fill=(HILITE if hot else GREY) + (255,))
        if g > 0.98:
            c.text(d, (x, ys(v) - 26), f"{v:,}万人", 64, anchor="md", bold=True, stroke=4)
    ha = c.ramp(t, T(7, "オヨソ"), 0.4)
    if ha > 0:
        yh = ys(2980 / 2)
        for xx in range(BX[1955] + 150, BX[2020] + 150, 30):
            d.line((xx, yh, xx + 16, yh), fill=WHITE + (int(220 * ha),), width=4)
        k = c.pop(t, T(7, "ハンブンニ"), 0.4)
        c.card(d, (860, yh - 140, 1080, yh - 40), ha, outline=HILITE)
        c.text(d, (970, yh - 90), "約半分", int(52 * k), anchor="mm", fill=HILITE, bold=True, alpha=ha)
    sa = c.ramp(t, T(7, "サンタノ"), 0.5)
    if sa > 0:
        im.alpha_composite(c.fade(c.santa(300), sa), (815, 215 + c.bob(t)))
    return im


# ================================================================ scene 7: not the children, the squares
F0 = T(8)


@lru_cache(maxsize=1)
def japan_map():
    fm = c.japan()
    im = fm.base()
    im.alpha_composite(fm.children())
    return im


def scene_final(t):
    im = japan_map().copy()
    lay, d = layer()
    c.legend(d, children=True, road=False)
    a1 = c.ramp(t, T(8, "コドモガ"), 0.4) * (1 - c.ramp(t, T(8, "サンタガ") - 0.1, 0.3))
    if a1 > 0:
        c.card(d, (60, 130, 960, 400), a1)
        c.text(d, (510, 205), "子どもが半分になっても", 54, anchor="mm", bold=True, alpha=a1)
        s2a = c.ramp(t, T(8, "サンタノ"), 0.3) * a1
        sx = 510 - c.font(54, True).getlength("サンタの道は半分とは限らない") / 2
        c.text(d, (sx, 310), "サンタの道", 54, anchor="lm", bold=True, fill=RED, alpha=s2a)
        c.text(d, (sx + c.font(54, True).getlength("サンタの道"), 310), "は半分とは限らない", 54, anchor="lm", bold=True, alpha=s2a)
    a2 = c.ramp(t, T(8, "サンタガ"), 0.4)
    if a2 > 0:
        c.card(d, (60, 130, 960, 560), a2)
        c.text(d, (100, 165), "サンタが回るのは", 48, bold=True, alpha=a2)
        c.text(d, (100, 245), "子どもの数", 60, fill=GREY, bold=True, alpha=a2)
        te = T(8, "コドモデワナク")
        if t > te:
            sw = c.font(60, True).getlength("子どもの数")
            d.line((90, 277, 100 + sw * c.ease((t - te) / 0.4) + 10, 277), fill=WHITE + (255,), width=6)
        pa = c.ramp(t, T(8, "コドモノ"), 0.3)
        c.text(d, (100, 360), "子どものいるマス", 52, bold=True, alpha=pa)
        n = count_up(t, T(8, "コドモノ") + 0.3, c.SQUARES, 1.5)
        c.text(d, (100, 430), f"{n:,}", 104, bold=True, fill=YELLOW, alpha=pa, stroke=4)
        c.text(d, (100 + c.font(104, True).getlength(f"{c.SQUARES:,}") + 18, 462), "個", 56, bold=True, alpha=pa)
    return over(im, lay)


# ================================================================ assembly
SCENES = [
    (0.0, PH0, scene_map, c.credits(c.CREDIT_CENSUS, c.CREDIT_EARTH)),
    (PH0, C0, scene_photo, c.credits(c.CREDIT_CENSUS, CREDIT_PHOTO)),
    (C0, T(3), scene_bars, c.credits(c.CREDIT_CENSUS)),
    (T(3), S0, scene_pair, c.credits(c.CREDIT_CENSUS, c.CREDIT_N03)),
    (S0, H0, scene_share, c.credits(CREDIT_STATS)),
    (H0, F0, scene_history, c.credits(CREDIT_HISTORY, c.CREDIT_IRASUTOYA)),
    (F0, 1e9, scene_final, c.credits(c.CREDIT_CENSUS, c.CREDIT_EARTH)),
]
FADE = 0.4


def frame(t: float):
    i = next(k for k, s in enumerate(SCENES) if s[0] <= t < s[1])
    t0, _, fn, cred = SCENES[i]
    im = fn(t)
    if i > 0 and t < t0 + FADE:
        im = Image.blend(SCENES[i - 1][2](t).convert("RGBA"), im.convert("RGBA"), c.ease((t - t0) / FADE))
    im = im.convert("RGBA")
    lay, d = layer()
    c.subtitles(d, t, ch)
    c.credit_bar(d, cred)
    return over(im, lay)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", type=float)
    a = ap.parse_args()
    if a.stills:
        print(c.contact_sheet(frame, ch, HERE / "out" / "stills.jpg", a.stills))
    else:
        print(c.render(frame, ch, HERE / "candidates" / "ch02.mp4"))


if __name__ == "__main__":
    main()
