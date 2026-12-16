"""Chapter 6: when did Japan's roads reach the Moon (日本の道は、いつ月に届いたのか).

    python3 render.py              # candidates/ch06.mp4
    python3 render.py --stills 2   # out/stills.jpg

Scenes (each cut found by the narration's own words):
  chart   a line chart by year from 0: all roads (white), paved roads incl. light paving (yellow), the way to the
          Moon as a dotted line labelled only "月" (no number on the axis, none on a label)
  gravel  photo: a muddy gravel prefectural road in Hyogo, 1951 (Ministry of Construction, public domain), full screen
  apollo  NASA's photo of Aldrin on the Moon, full screen
Chart events: white 1953 -> 2023 on "92万"; yellow dot at 1953 on "舗装された道は"; the 1969 mark and the yellow line
to 1969 after the Apollo photo; the yellow line crossing the dotted line and the card "1976 年度" (bounces on its
words); "7 年" between 1969 and the crossing on "7年後".
"""
from __future__ import annotations

import argparse
import csv
import math
import re
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import common as C  # noqa: E402
from common import GREY, H, PALE, SPACE, W, WHITE, YELLOW, ease, font, ramp, text  # noqa: E402

CH = C.Chapter(6)
CSV = C.PROJ / "trial" / "paved_by_year_mlit2025.csv"
APOLLO_REF = "commons:Aldrin_Apollo_11_original.jpg"
GRAVEL_REF = "commons:Dorotoha_nabakari_dorotanoyouna_jyarimichi.png"
CREDIT_GRAVEL = "写真: 建設省 (1951 年) / Wikimedia Commons (パブリックドメイン)"
CREDIT_APOLLO = "写真: NASA (Neil A. Armstrong) / Wikimedia Commons (パブリックドメイン)"
MOON = C.MOON_KM                         # for the scale only; never written

# plot box
X0, X1 = 190, 1560                       # 1953 .. 2024
YB, YT = 790, 130                        # 0 .. YMAX
YEAR0, YEAR1 = 1953.0, 2024.0
YMAX = 1_250_000.0


def px(year):
    return X0 + (year - YEAR0) / (YEAR1 - YEAR0) * (X1 - X0)


def py(km):
    return YB - km / YMAX * (YB - YT)


# ---------------------------------------------------------------- data
def load():
    base = {"S": 1925, "H": 1988, "R": 2018}
    rows = []
    for r in csv.DictReader(open(CSV, encoding="utf-8")):
        m = re.match(r"([SHR])(\d+)(\(初\))?", r["year"])
        era, n, early = m.group(1), int(m.group(2)), bool(m.group(3))
        fy = base[era] + n
        tot, pav = float(r["total_km"]), float(r["paved_incl_light_km"])
        if float(r["expressway_km"]) > 1e6:   # H17 (初): expressway and paved in metres, general roads in km
            tot, pav = float(r["expressway_km"]) / 1000 + float(r["general_roads_km"]), pav / 1000
        rows.append([r["year"], fy, early, tot, pav])
    early_years = {fy for _, fy, e, _, _ in rows if e}
    out = []
    for lab, fy, early, tot, pav in rows:
        x = fy + (0.0 if early or fy not in early_years else 0.5)
        out.append((x, tot, pav))
    out.sort()
    return out


DATA = load()


def value_at(year, col):
    pts = [(x, r[col]) for r in DATA for x in [r[0]]]
    return interp(pts, year)


def interp(pts, year):
    if year <= pts[0][0]:
        return pts[0][1]
    for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
        if xa <= year <= xb:
            return ya + (yb - ya) * ((year - xa) / (xb - xa) if xb > xa else 0)
    return pts[-1][1]


TOT = [(x, t) for x, t, _ in DATA]
PAV = [(x, p) for x, _, p in DATA]
# the year the paved line meets the dotted line (between S51 (初) 0.970 and S52 (初) 1.055)
X_CROSS = next(xa + (xb - xa) * (MOON - ya) / (yb - ya) for (xa, ya), (xb, yb) in zip(PAV, PAV[1:]) if ya < MOON <= yb)
X_END = DATA[-1][0]


def poly(pts, upto):
    out = []
    for x, v in pts:
        if x < upto:
            out.append((px(x), py(v)))
    out.append((px(upto), py(interp(pts, upto))))
    return out


# ---------------------------------------------------------------- narration cues
def line(words):
    for i, l in enumerate(CH.lines):
        if words in l["text"]:
            return i
    raise KeyError(words)


def at(words, kana=None, nth=0):
    i = line(words)
    if kana is None:
        return CH.lines[i]["start"]
    hits = [t for k, t in CH.phrases[i] if k.startswith(kana)]
    return CH.lines[i]["start"] + hits[nth]


T_MOON = at("いつ月に", "イツ")
T_W0 = at("92万", "ニホンノ")                    # the white dot at 1953
T_W_TAG = at("92万", "キュウジュウ")
T_W_SWEEP0 = at("92万", "アリマシタ")
T_W_SWEEP1 = at("92万", "ナガサデス")
T_GRAVEL0 = at("ほとんどが", "タダ") - 0.3
T_GRAVEL1 = at("ほとんどが", "ホソオ", 1) - 0.1      # on the second 舗装 (舗装された道は) the chart returns
T_Y0 = at("ほとんどが", "サレタ")
T_Y_TAG = at("ほとんどが", "イチマン")
T_APOLLO0 = at("アポロ11号が、月に") - 0.3
T_APOLLO1 = at("そのころ、日本の") - 0.25
T_MARK = T_APOLLO1 + 0.15
T_Y_69_0 = at("そのころ、日本の", "ツナグト")
T_Y_69_1 = at("そのころ、日本の", "スコシ")
T_S6 = at("月を越えたのは")
T_CROSS = at("月を越えたのは", "コエタ") + 0.15
T_CARD = at("月を越えたのは", "ロクネンド")
T_END_SWEEP = T_CARD + 2.0
T_BRACKET = at("7年後", "ナナネンゴ")
X69 = 1969.0

# ---------------------------------------------------------------- the still parts
_base = None


def base_chart():
    global _base
    if _base is None:
        im, d = C.canvas()
        d.line((X0, YT - 20, X0, YB), fill=PALE + (255,), width=3)
        d.line((X0, YB, X1 + 20, YB), fill=PALE + (255,), width=3)
        for yr in (1953, 1960, 1970, 1980, 1990, 2000, 2010, 2020):
            d.line((px(yr), YB, px(yr), YB + 12), fill=PALE + (255,), width=3)
            text(d, (px(yr), YB + 56), str(yr), 40, fill=PALE, anchor="ms", bold=True)
        text(d, (X0 + 14, YT - 36), "道の長さ", 44, fill=PALE, anchor="ls", bold=True)
        _base = im
    return _base


def dotted(d, y, x_a, x_b, colour, width=5, dash=26, gap=16, alpha=255):
    x = x_a
    while x < x_b:
        d.line((x, y, min(x + dash, x_b), y), fill=colour + (alpha,), width=width)
        x += dash + gap


def lines_layer(year_w, year_y):
    """White and yellow lines drawn at twice the size and shrunk, so they are smooth."""
    S = 2
    bx0, by0, bx1, by1 = X0 - 40, YT - 60, X1 + 40, YB + 40
    lay = Image.new("RGBA", ((bx1 - bx0) * S, (by1 - by0) * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay, "RGBA")

    def draw(pts, col, w):
        p = [((x - bx0) * S, (y - by0) * S) for x, y in pts]
        if len(p) >= 2:
            d.line(p, fill=col + (255,), width=w * S, joint="curve")
            for x, y in (p[0], p[-1]):
                d.ellipse((x - w * S / 2, y - w * S / 2, x + w * S / 2, y + w * S / 2), fill=col + (255,))

    if year_w is not None:
        draw(poly(TOT, year_w), WHITE, 9)
    if year_y is not None:
        draw(poly(PAV, year_y), YELLOW, 10)
    return lay.resize((bx1 - bx0, by1 - by0), Image.LANCZOS), (bx0, by0)


def head_tag(d, x, y, label, col, alpha=1.0, size=48):
    text(d, (x + 6, y - 24), label, size, fill=col, anchor="ls", bold=True, alpha=alpha, stroke=4)


def value_tag(d, x, y, s, col, alpha):
    text(d, (x + 6, y - 82), s, 44, fill=col, anchor="ls", bold=True, alpha=alpha, stroke=4)


# ---------------------------------------------------------------- the chart through time
def sweep(t, a, b, ya, yb):
    return ya + (yb - ya) * ease((t - a) / max(0.1, b - a))


def years(t):
    """(white head year, yellow head year or None)."""
    if t < T_W0:
        w = None
    elif t < T_W_SWEEP0:
        w = YEAR0
    else:
        w = sweep(t, T_W_SWEEP0, T_W_SWEEP1, YEAR0, X_END)
    if t < T_Y0:
        y = None
    elif t < T_Y_69_0:
        y = YEAR0
    elif t < T_Y_69_1:
        y = sweep(t, T_Y_69_0, T_Y_69_1, YEAR0, X69)
    elif t < T_S6:
        y = X69
    elif t < T_CROSS:
        y = sweep(t, T_S6, T_CROSS, X69, X_CROSS)
    else:
        y = X_CROSS + (X_END - X_CROSS) * ease((t - T_CROSS) / (T_END_SWEEP - T_CROSS))
    return w, y


def chart(t):
    im = base_chart().copy()
    d = ImageDraw.Draw(im, "RGBA")
    a = ramp(t, 0.1, 0.6)
    ym = py(MOON)
    dotted(d, ym, X0 + 4, X1 + 20, SPACE, alpha=int(255 * a))
    k = 1 + 0.18 * math.sin(math.pi * min(1, max(0, (t - T_MOON) / 0.5)))
    text(d, (X0 + 22, ym - 18), "月", int(72 * k), fill=SPACE, anchor="ls", bold=True, alpha=a, stroke=4)
    yw, yy = years(t)
    lay, pos = lines_layer(yw, yy)
    im.alpha_composite(lay, pos)
    d = ImageDraw.Draw(im, "RGBA")
    if yw is not None:
        hx, hy = px(yw), py(interp(TOT, yw))
        head_tag(d, hx, hy, "日本の道", WHITE, alpha=ramp(t, T_W0, 0.4))
        v = ramp(t, T_W_TAG, 0.3) * (1 - ramp(t, T_Y_69_0 + 0.8, 0.4))
        if v > 0:
            value_tag(d, px(YEAR0), py(interp(TOT, YEAR0)), "92 万 km", WHITE, v)
    if yy is not None:
        hx, hy = px(yy), py(interp(PAV, yy))
        head_tag(d, hx, hy, "舗装された道", YELLOW, alpha=ramp(t, T_Y0, 0.4))
        v = ramp(t, T_Y_TAG, 0.3) * (1 - ramp(t, T_Y_69_0 + 0.8, 0.4))
        if v > 0:
            text(d, (px(YEAR0) + 6, py(interp(PAV, YEAR0)) - 130), "1 万 4,019 km", 44, fill=YELLOW, anchor="ls",
                 bold=True, alpha=v, stroke=4)
    # 1969: Apollo 11
    m = ramp(t, T_MARK, 0.5)
    if m > 0:
        x = px(X69)
        dotted(d, 0, 0, 0, PALE)
        yy_ = YB
        while yy_ > YT + 40:
            d.line((x, yy_, x, max(YT + 40, yy_ - 18)), fill=PALE + (int(230 * m),), width=4)
            yy_ -= 32
        text(d, (x, YT + 22), "1969 年 アポロ 11 号", 44, anchor="ms", bold=True, alpha=m, stroke=4)
    # the crossing: a card that bounces on "1976 年度"
    c = ramp(t, T_CARD, 0.25)
    if c > 0:
        u = min(1, max(0, (t - T_CARD) / 0.55))
        k = 1 + 0.3 * math.sin(math.pi * u) * (1 - u)
        cx, cy = px(X_CROSS), ym
        r = 14 + 10 * math.sin(math.pi * u)
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=YELLOW + (int(255 * c),), width=5)
        d.line((cx + 10, cy + 12, cx + 60, cy + 70), fill=YELLOW + (int(255 * c),), width=4)
        s = int(84 * k)
        w = font(s, True).getlength("1976 年度") + 60
        C.card(d, (cx + 60, cy + 70, cx + 60 + w, cy + 70 + s + 50), alpha=c, outline=YELLOW)
        text(d, (cx + 60 + w / 2, cy + 70 + s + 18), "1976 年度", s, fill=YELLOW, anchor="ms", bold=True, alpha=c)
    # seven years between 1969 and the crossing
    b = ramp(t, T_BRACKET, 0.4)
    if b > 0:
        xa, xb, y = px(X69), px(X_CROSS), 500
        col = WHITE + (int(255 * b),)
        d.line((xa, y, xb, y), fill=col, width=5)
        d.line((xa, y - 14, xa, y + 14), fill=col, width=5)
        d.line((xb, y - 14, xb, y + 14), fill=col, width=5)
        text(d, ((xa + xb) / 2, y - 22), "7 年", 64, anchor="ms", bold=True, alpha=b, stroke=4)
    return im


# ---------------------------------------------------------------- the photos
_gravel = _apollo = None


def fade_over(under, over, a):
    if a <= 0:
        return under
    if a >= 1:
        return over
    return Image.blend(under.convert("RGBA"), over.convert("RGBA"), a)


def gravel(t):
    global _gravel
    if _gravel is None:
        g = C.photo(GRAVEL_REF)
        g = g.crop((int(g.width * 0.02), int(g.height * 0.02), int(g.width * 0.98), int(g.height * 0.98)))   # the scan's edges
        h = int(g.width * 9 / 16)                      # a 16:9 piece (the vehicles and the road), so it fills the frame
        y = int((g.height - h) * 0.2)
        _gravel = g.crop((0, y, g.width, y + h))
    return C.photo_frame(_gravel, t, T_GRAVEL0, T_GRAVEL1, zoom=(1.0, 1.1), focus=(0.5, 0.3))


def apollo(t):
    global _apollo
    if _apollo is None:
        _apollo = C.photo(APOLLO_REF)
    return C.photo_frame(_apollo, t, T_APOLLO0, T_APOLLO1, zoom=(1.0, 1.1), focus=(0.5, 0.3))


def scene(t):
    f = 0.35
    if T_GRAVEL0 - f <= t <= T_GRAVEL1 + f:
        a = min(ramp(t, T_GRAVEL0 - f, f), 1 - ramp(t, T_GRAVEL1, f))
        return fade_over(chart(t), gravel(max(t, T_GRAVEL0)), a), CREDIT_GRAVEL
    if T_APOLLO0 - f <= t <= T_APOLLO1 + f:
        a = min(ramp(t, T_APOLLO0 - f, f), 1 - ramp(t, T_APOLLO1, f))
        return fade_over(chart(t), apollo(max(t, T_APOLLO0)), a), CREDIT_APOLLO
    return chart(t), C.CREDIT_ROADS


def frame(t):
    im, cr = scene(t)
    im = im.copy()
    d = ImageDraw.Draw(im, "RGBA")
    C.subtitles(d, t, CH)
    C.credit_bar(d, C.credits(cr))
    return im


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", type=float, default=0)
    a = ap.parse_args()
    if a.stills:
        print(C.contact_sheet(frame, CH, HERE / "out" / "stills.jpg", step=a.stills))
    else:
        print(C.render(frame, CH, HERE / "candidates" / "ch06.mp4"))
