"""Chapter 8 (あなたの街に来るのは何時). Script: ../../script.md, section "8."; rules: ../STYLE.md.

    python3 render.py              # candidates/ch08.mp4
    python3 render.py --stills 2   # out/stills.jpg
    python3 render.py --at 12 30   # out/at_012.0.jpg ...

Scenes (all flat maps; the road is drawn once into a cached layer and only the newly reached part is added each frame):
  A  0.0-29.5  Japan, the road grows with the clock (18:00 Yonaguni ... 19:23 Sendai)
  B 29.5-37.6  Hokkaido close view, 9,100 squares filled by the road in 1 h 6 min
  C 37.6-49.6  Tokyo (mainland outline), the 80 entries counted, Tokyo Station 22:49
  D 49.6-62.2  Japan again (Nagoya ... Kagoshima)
  F 62.2-67.9  Okinawa islands, the road returns to Yonaguni at 06:00
  E 67.9-end   Japan, the road recoloured by the hour, with the child at the window
"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import common as c  # noqa: E402

W, H = c.W, c.H
ch = c.Chapter(8)
LON, LAT, KID, CUM = c.route()
N = len(LON)
RP = c.data("route_pref")
PLACES = c.data("places")
PREF = c.data("pref_route")
TOTAL_M = 720.0


# ---------------------------------------------------------------- time <-> road
def smooth_keys(t, keys):
    """Piecewise smoothstep through (t, value) keys (equal values hold)."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            return v0 + (v1 - v0) * c.ease((t - t0) / (t1 - t0))
    return keys[-1][1]


# (video second, minutes after 18:00 = where the head of the road is). Narration anchors in the comments.
KEYS = [
    (0.0, 0.0), (13.4, 0.0),
    (15.0, 3.28), (15.7, 3.28),                  # 6時3分には那覇 (14.4-15.5), 那覇 15.53
    (16.8, 11.0), (17.9, 11.48), (18.9, 11.48),  # 6時11分 16.8, 母島 18.26
    (20.3, 11.7), (21.5, 15.6),                  # 伊豆の島々から本州へ
    (22.8, 30.0), (23.65, 50.0), (24.6, 56.0), (25.6, 60.0),     # 関東、東北
    (26.4, 83.11), (28.2, 83.11),                # 7時23分 仙台 (26.04-26.41, 仙台 27.01)
    (29.3, 121.5), (31.94, 123.9),               # 北海道に渡る
    (35.5, 189.4),                               # 1時間6分 (Hokkaido first 124.0 .. last 189.4)
    (37.3, 189.4), (49.5, 289.99),               # (the Tokyo scene is its own replay)
    (50.3, 360.0), (50.95, 369.51), (51.4, 369.51),   # 日付が変わる 0:00, 名古屋 0:09
    (53.1, 473.18), (54.0, 473.18),              # 大阪 1:53
    (55.44, 600.0), (56.4, 637.42), (57.2, 637.42),   # 4:37 広島
    (58.0, 663.85), (58.8, 663.85),              # 5:03 博多
    (60.0, 707.11), (61.0, 707.11),              # 5:47 鹿児島
    (63.4, 712.0), (65.45, 720.0),               # 朝6時 与那国島
]


def head_m(t):
    return smooth_keys(t, KEYS)


def head_state(m):
    km = min(m / TOTAL_M * c.ROAD_KM, CUM[-1])
    i = min(c.order_at_km(km), N - 2)
    f = min(1.0, max(0.0, (km - CUM[i]) / max(1e-9, CUM[i + 1] - CUM[i])))
    return i, f, m / TOTAL_M * c.ROAD_KM


def clock_text(m):
    mm = int(math.floor(m + 1e-6))
    hh, mi = divmod((18 * 60 + mm) % 1440, 60)
    return f"{hh:02d}:{mi:02d}"


def minutes_at(i):
    return float(CUM[i] / c.ROAD_KM * TOTAL_M)


# ---------------------------------------------------------------- views and the road layer
class RoadLayer:
    """Santa's road drawn incrementally into a transparent layer (up to square `done`)."""

    def __init__(self, fm, colour, width=4, start=0, alpha=1.0, margin=300):
        x, y = fm.xy(LON, LAT)
        self.on = (x > -margin) & (x < W + margin) & (y > -margin) & (y < H + margin)
        self.pts = list(zip(x.tolist(), y.tolist()))
        self.colour, self.width, self.alpha, self.start = colour, width, alpha, start
        self.reset()

    def reset(self):
        self.im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im, "RGBA")
        self.done = self.start

    def col(self, i):
        v = self.colour(i) if callable(self.colour) else self.colour
        return tuple(v[:3]) + (int(255 * self.alpha),)

    def update(self, upto):
        upto = min(int(upto), N - 1)
        if upto < self.done:
            self.reset()
        CH = 400
        while self.done < upto:
            a = self.done
            b = min(upto, a + CH)
            ok = self.on[a:b + 1]
            near = ok.copy()
            near[1:] |= ok[:-1]
            near[:-1] |= ok[1:]
            run = []
            col = self.col(a)
            for k, f in zip(range(a, b + 1), near.tolist()):
                if f:
                    run.append(self.pts[k])
                else:
                    if len(run) >= 2:
                        self.d.line(run, fill=col, width=self.width, joint="curve")
                    run = []
            if len(run) >= 2:
                self.d.line(run, fill=col, width=self.width, joint="curve")
            self.done = b


def mainland_ring(ring):
    xs = [p[0] for p in ring]
    ys = [p[1] for p in ring]
    cx, cy = sum(xs) / len(xs), sum(ys) / len(ys)
    return 138.8 < cx < 140.1 and 35.3 < cy < 36.0


def solid_children(fm):
    """The squares as small solid yellow boxes (for a view where a square is 2-3 px)."""
    sq = fm.ppd / 80
    x, y = fm.xy(LON, LAT)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dd = ImageDraw.Draw(im, "RGBA")
    hw, hh = sq / 2 * 1.15, fm.ppd / fm.k / 120 / 2 * 1.15
    for xi, yi, kd in zip(x.tolist(), y.tolist(), KID.tolist()):
        if 0 <= xi < W and 0 <= yi < H:
            a = int(150 + 105 * min(1.0, math.log10(1 + kd) / 3))
            dd.rectangle((xi - hw, yi - hh, xi + hw, yi + hh), fill=c.YELLOW + (a,))
    return im


def outline_children(fm):
    """Squares as thin yellow outlined boxes (a close view where the road runs through every square)."""
    x, y = fm.xy(LON, LAT)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dd = ImageDraw.Draw(im, "RGBA")
    hw, hh = fm.ppd / 80 / 2 * 0.9, fm.ppd / fm.k / 120 / 2 * 0.9
    for xi, yi in zip(x.tolist(), y.tolist()):
        if -20 < xi < W + 20 and -20 < yi < H + 20:
            dd.rectangle((xi - hw, yi - hh, xi + hw, yi + hh), outline=c.YELLOW + (110,), width=1)
    return im


def edge_layer(fm, code, width=4):
    """The outer edge of a prefecture's mainland as a transparent layer: municipal edges shared by two polygons are
    dropped (an edge that occurs once is on the outside)."""
    from collections import Counter
    segs = Counter()
    for ring in c.pref_outline(code):
        if code == 13 and not mainland_ring(ring):
            continue
        q = [(round(p[0], 5), round(p[1], 5)) for p in ring]
        for p0, p1 in zip(q, q[1:] + q[:1]):
            segs[tuple(sorted((p0, p1)))] += 1
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dd = ImageDraw.Draw(im, "RGBA")
    for (p0, p1), n in segs.items():
        if n == 1:
            xs, ys = fm.xy([p0[0], p1[0]], [p0[1], p1[1]])
            dd.line([(float(xs[0]), float(ys[0])), (float(xs[1]), float(ys[1]))], fill=c.WHITE + (255,), width=width)
    return im


class View:
    def __init__(self, fm, base="blue", outlines=(), solid=False, tokyo=False):
        self.fm = fm
        self.kids = outline_children(fm) if tokyo else solid_children(fm) if solid else fm.children()
        self.top = edge_layer(fm, 13) if tokyo else None
        self.layers: dict = {}
        if base == "blue":
            self.base_im = fm.base()
        else:
            self.base_im = Image.new("RGBA", (W, H), c.DARK + (255,))
            dd = ImageDraw.Draw(self.base_im, "RGBA")
            polys = []
            for code, width, a in outlines:
                for ring in c.pref_outline(code):
                    if code == 13 and not mainland_ring(ring):
                        continue
                    xs, ys = fm.xy([p[0] for p in ring], [p[1] for p in ring])
                    polys.append((list(zip(xs.tolist(), ys.tolist())), width, a))
            for pts, width, a in polys:      # a fringe round every polygon ...
                dd.polygon(pts, fill=c.PALE + (a,), outline=c.PALE + (a,), width=width * 2)
            for pts, width, a in polys:      # ... covered inside by the land colour, so only the outer edge keeps it
                dd.polygon(pts, fill=(14, 28, 25, 255))

    def layer(self, name, **kw):
        if name not in self.layers:
            self.layers[name] = RoadLayer(self.fm, **kw)
        return self.layers[name]

    def frame(self):
        im = self.base_im.copy()
        im.alpha_composite(self.kids)
        return im


JAPAN = c.FlatMap(lon_c=133.5, lat_c=34.3, km_across=5800.0)   # common.japan() shifted up so Yonaguni clears the subtitles
HOKK = c.FlatMap(lon_c=142.8, lat_c=43.4, km_across=1000.0)
TOKYO = c.FlatMap(lon_c=139.52, lat_c=35.71, km_across=150.0)
OKI = c.FlatMap(lon_c=127.2, lat_c=25.7, km_across=1200.0)
_views: dict = {}


def view(name):
    if name not in _views:
        if name == "japan":
            _views[name] = View(JAPAN)
        elif name == "hokk":
            _views[name] = View(HOKK, base="dark", outlines=[(1, 2, 170), (2, 2, 110)], solid=True)
        elif name == "tokyo":
            _views[name] = View(TOKYO, base="dark", tokyo=True)
        elif name == "oki":
            _views[name] = View(OKI, base="dark", outlines=[(47, 2, 150), (46, 2, 150)], solid=True)
    return _views[name]


def head_xy(fm, i, f):
    x0, y0 = fm.xy(LON[i], LAT[i])
    x1, y1 = fm.xy(LON[min(i + 1, N - 1)], LAT[min(i + 1, N - 1)])
    return float(x0), float(y0), float(x0 + (x1 - x0) * f), float(y0 + (y1 - y0) * f)


def draw_head(im, fm, i, f, t, santa_w=92, width=4):
    d = ImageDraw.Draw(im, "RGBA")
    x0, y0, hx, hy = head_xy(fm, i, f)
    d.line([(x0, y0), (hx, hy)], fill=c.RED + (255,), width=width)
    d.ellipse((hx - 7, hy - 7, hx + 7, hy + 7), fill=c.WHITE + (255,), outline=c.DARK + (255,), width=2)
    if santa_w:
        sp = c.santa(santa_w)
        im.alpha_composite(sp, (int(hx - sp.width * 0.5), int(hy - sp.height - 6 + c.bob(t, 0.1, 4))))


# ---------------------------------------------------------------- furniture
def clock_widget(d, text, alpha=1.0, y=176):
    if alpha <= 0.01:
        return
    box = (1500, y, 1880, y + 158)
    c.card(d, box, alpha, fill=(14, 28, 25), outline=(200, 210, 230))
    cells = [76 if k != ":" else 36 for k in text]
    x = (box[0] + box[2]) / 2 - sum(cells) / 2
    for k, w in zip(text, cells):
        c.text(d, (x + w / 2, y + 82), k, 124, anchor="mm", bold=True, alpha=alpha)
        x += w


BAND = [(0, (130, 80, 255)), (180, (235, 70, 215)), (360, (245, 245, 250)), (540, (90, 230, 170)), (720, (50, 200, 70))]


def band_colour(m):
    m = min(max(m, 0.0), 720.0)
    for (a, ca), (b, cb) in zip(BAND, BAND[1:]):
        if m <= b:
            u = (m - a) / (b - a)
            return tuple(int(ca[k] + (cb[k] - ca[k]) * u) for k in range(3))
    return BAND[-1][1]


def band_legend(d, alpha=1.0):
    if alpha <= 0.01:
        return
    x0, x1, y = W - 500, W - 60, 236
    c.card(d, (x0 - 26, 160, x1 + 26, 360), alpha, fill=(14, 28, 25), outline=(200, 210, 230))
    c.text(d, (x0, 172), "道の上の時刻", 38, alpha=alpha, bold=True)
    for k in range(int(x1 - x0)):
        col = band_colour(k / (x1 - x0) * 720)
        d.line((x0 + k, y + 22, x0 + k, y + 52), fill=col + (int(255 * alpha),))
    for lab, m in (("18時", 0), ("21時", 180), ("0時", 360), ("3時", 540), ("6時", 720)):
        x = x0 + (x1 - x0) * m / 720
        c.text(d, (x, y + 112), lab, 36, anchor="ms", alpha=alpha, bold=True)


def counter_km(d, m, alpha=1.0):
    c.road_counter(d, min(m / TOTAL_M * c.ROAD_KM, c.ROAD_KM), alpha=alpha)


LABELS = {  # name: (lonlat, t0, side, time text)
    "与那国島": ((122.99375, 24.47083), 12.62, "ur", "18:00"),
    "那覇": ((127.68125, 26.2125), 15.53, "l", "18:03"),
    "母島": ((142.15625, 26.6375), 18.26, "r", "18:11"),
    "仙台": ((140.88125, 38.2625), 27.01, "r", "19:23"),
    "名古屋": ((136.88125, 35.17083), 50.93, "lu", "00:09"),
    "大阪": ((135.49375, 34.70417), 53.70, "ld", "01:53"),
    "広島": ((132.48125, 34.39583), 56.83, "lu", "04:37"),
    "博多": ((130.41875, 33.5875), 58.51, "ld", "05:03"),
    "鹿児島": ((130.54375, 31.5875), 60.60, "l", "05:47"),
}
LIFE = 2.8


def label(d, fm, name, t, lonlat, t0, side, tm, life=LIFE, dot=True):
    if t < t0:
        return
    x, y = fm.xy(lonlat[0], lonlat[1])
    x, y = float(x), float(y)
    if dot:
        a = c.ramp(t, t0, 0.2)
        d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=c.WHITE + (int(255 * a),), outline=c.DARK + (int(255 * a),), width=2)
    a = c.ramp(t, t0, 0.2) * (1 - c.ramp(t, t0 + life, 0.4))
    if a <= 0.01:
        return
    s = f"{name}  {tm}" if tm else name
    w = c.font(44, True).getlength(s) + 36
    h = 70
    dx, dy = {"l": (-18, 0), "r": (18, 0), "ur": (18, -60), "lu": (-18, -50), "ld": (-18, 50)}[side]
    cx, cy = x + dx, y + dy
    box = (cx - w, cy - h / 2, cx, cy + h / 2) if side.startswith("l") else (cx, cy - h / 2, cx + w, cy + h / 2)
    c.card(d, box, a, fill=(14, 28, 25), outline=(220, 228, 240))
    c.text(d, ((box[0] + box[2]) / 2, cy + 3), s, 44, anchor="mm", bold=True, alpha=a)


# ---------------------------------------------------------------- scenes
_faint = None


def faint_road():
    global _faint
    if _faint is None:
        _faint = RoadLayer(JAPAN, c.RED, width=2, alpha=0.30)
        _faint.update(N - 1)
    return _faint


def japan_frame(t, band=False):
    v = view("japan")
    im = v.frame()
    m = head_m(t)
    i, f, km = head_state(m)
    if not band:
        lay = v.layer("red", colour=c.RED, width=4)
        lay.update(i)
        im.alpha_composite(lay.im)
        draw_head(im, JAPAN, i, f, t)
        im = im.convert("RGB")
        d = ImageDraw.Draw(im, "RGBA")
        for name, (ll, t0, side, tm) in LABELS.items():
            label(d, JAPAN, name, t, ll, t0, side, tm)
        if 29.42 <= t < 30.4:
            label(d, JAPAN, "北海道", t, (143.0, 44.0), 29.42, "r", "", life=0.7, dot=False)
        if t >= 11.0:
            counter_km(d, m, c.ramp(t, 11.0, 0.4))
        c.legend(d)
        if t >= 8.9:
            clock_widget(d, clock_text(m), c.ramp(t, 8.9, 0.4))
    else:
        full = v.layer("red", colour=c.RED, width=4)
        full.update(N - 1)
        im.alpha_composite(full.im)
        p = c.ease((t - 68.9) / 3.0)
        lay = v.layer("band", colour=lambda k: band_colour(minutes_at(k)), width=4)
        lay.update(int(p * (N - 1)))
        im.alpha_composite(lay.im)
        im = im.convert("RGB")
        d = ImageDraw.Draw(im, "RGBA")
        c.legend(d, road=False)
        band_legend(d, c.ramp(t, 67.9, 0.5))
        if t >= 69.18:
            gi = c.irasutoya("window_open_girl.png", 360)
            u = c.pop(t, 69.18, 0.4)
            bx = (60, 500, 60 + gi.width + 40, 500 + gi.height + 40)
            c.card(d, bx, c.ramp(t, 69.18, 0.3), fill=(14, 28, 25))
            g2 = gi.resize((int(gi.width * u), int(gi.height * u)), Image.LANCZOS)
            im.paste(g2, (int(bx[0] + 20 + (gi.width - g2.width) / 2),
                          int(bx[1] + 20 + (gi.height - g2.height) / 2 + c.bob(t, 0.3, 4))), g2)
    return im


def hokkaido_frame(t):
    v = view("hokk")
    im = v.frame()
    m = head_m(t)
    i, f, km = head_state(m)
    lay = v.layer("red", colour=c.RED, width=5)
    lay.update(i)
    im.alpha_composite(lay.im)
    draw_head(im, HOKK, i, f, t, santa_w=100, width=5)
    im = im.convert("RGB")
    d = ImageDraw.Draw(im, "RGBA")
    counter_km(d, m)
    c.legend(d)
    clock_widget(d, clock_text(m))
    first, last = PREF["北海道"]["first"], PREF["北海道"]["last"]
    fr = (m - minutes_at(first)) / (minutes_at(last) - minutes_at(first))
    done = int(round(min(max(fr, 0.0), 1.0) * (last - first + 1)))
    c.card(d, (50, 330, 580, 660), 1.0, fill=(14, 28, 25), outline=(200, 210, 230))
    c.text(d, (80, 350), "北海道の子どものいるマス", 36, fill=c.YELLOW, bold=True)
    c.text(d, (80, 410), f"{done:,}", 112, bold=True)
    c.text(d, (80, 545), f"個 / {last - first + 1:,}個", 54, fill=c.PALE, bold=True)
    label(d, HOKK, "北海道", t, (141.9, 44.6), 29.6, "l", "", life=2.0, dot=False)
    return im


_tokyo_ent = None


def tokyo_entries():
    global _tokyo_ent
    if _tokyo_ent is None:
        _tokyo_ent = [i for i in range(N) if RP[i] == "東京都" and (i == 0 or RP[i - 1] != "東京都")]
        assert len(_tokyo_ent) == 80, len(_tokyo_ent)
    return _tokyo_ent


T_C0, T_C1 = 38.5, 42.5      # the count runs 1..80 between these


def tokyo_frame(t):
    ent = tokyo_entries()
    v = view("tokyo")
    im = v.frame()
    u = (t - T_C0) / (T_C1 - T_C0)
    n = 0 if u < 0 else min(80, int(1 + 80 * u))
    lay = v.layer("red", colour=c.RED, width=2, start=2000, margin=200)
    if n >= 2:
        lay.update(ent[n - 1] + 25 if n < 80 else 54300)
    im.alpha_composite(lay.im)
    im.alpha_composite(v.top)
    im = im.convert("RGB")
    d = ImageDraw.Draw(im, "RGBA")
    for k in range(max(2, n - 7), n + 1):          # a ring where the road has just come into Tokyo
        age = t - (T_C0 + (k - 1) / 80 * (T_C1 - T_C0))
        if 0 <= age < 0.5:
            x, y = TOKYO.xy(LON[ent[k - 1]], LAT[ent[k - 1]])
            r = 8 + 70 * age / 0.5
            d.ellipse((float(x) - r, float(y) - r, float(x) + r, float(y) + r),
                      outline=c.WHITE + (int(230 * (1 - age / 0.5)),), width=4)
    c.card(d, (50, 40, 760, 372), 1.0, fill=(14, 28, 25), outline=(200, 210, 230))
    c.text(d, (80, 56), "道が東京都に入った回数", 40, fill=c.PALE, bold=True)
    c.text(d, (80, 112), f"{n}", 140, bold=True)
    c.text(d, (80 + c.font(140, True).getlength(f"{n}") + 20, 222), "回", 64, bold=True)
    if n >= 1:
        sub = "小笠原と伊豆の島々  18:11" if n == 1 else f"{n}回目  {clock_text(minutes_at(ent[n - 1]))}"
        c.text(d, (80, 305), sub, 44, fill=c.PALE, bold=True)
    c.legend(d)
    label(d, TOKYO, "東京駅", t, PLACES["東京駅"]["lonlat"], 44.7, "r", "", life=6.0)
    if t >= 47.0:
        clock_widget(d, "22:49", c.ramp(t, 47.0, 0.4))
    return im


def okinawa_frame(t):
    v = view("oki")
    im = v.frame()
    m = head_m(t)
    i, f, km = head_state(m)
    lay = v.layer("red", colour=c.RED, width=5)
    lay.update(i)
    im.alpha_composite(lay.im)
    draw_head(im, OKI, i, f, t, santa_w=110, width=5)
    im = im.convert("RGB")
    d = ImageDraw.Draw(im, "RGBA")
    counter_km(d, m)
    c.legend(d)
    clock_widget(d, clock_text(m))
    label(d, OKI, "与那国島", t, (122.99375, 24.47083), 66.38, "ur", "06:00", life=6.0)
    return im


SCENES = [  # (fn, start, end)
    (japan_frame, 0.0, 29.5),
    (hokkaido_frame, 29.5, 37.6),
    (tokyo_frame, 37.6, 49.6),
    (japan_frame, 49.6, 62.2),
    (okinawa_frame, 62.2, 67.9),
    (lambda t: japan_frame(t, band=True), 67.9, 1e9),
]
XF = 0.5


def credit_for(t):
    base = [c.CREDIT_CENSUS, c.CREDIT_ROUTE]
    if t < 29.5 - XF / 2:
        return c.credits(*base, c.CREDIT_EARTH, c.CREDIT_IRASUTOYA)
    if t < 37.6 - XF / 2:
        return c.credits(*base, c.CREDIT_N03, c.CREDIT_IRASUTOYA)
    if t < 49.6 - XF / 2:
        return c.credits(*base, c.CREDIT_N03)
    if t < 62.2 - XF / 2:
        return c.credits(*base, c.CREDIT_EARTH, c.CREDIT_IRASUTOYA)
    if t < 67.9 - XF / 2:
        return c.credits(*base, c.CREDIT_N03, c.CREDIT_IRASUTOYA)
    return c.credits(*base, c.CREDIT_EARTH, c.CREDIT_IRASUTOYA)


def frame(t: float):
    cur = max(k for k, (fn, a, b) in enumerate(SCENES) if t >= a - XF / 2 or k == 0)
    im = SCENES[cur][0](t)
    a = SCENES[cur][1]
    if cur > 0 and t < a + XF / 2:           # crossfade from the previous scene
        prev = SCENES[cur - 1][0](t)
        im = Image.blend(prev, im, (t - (a - XF / 2)) / XF)
    d = ImageDraw.Draw(im, "RGBA")
    if t < 0.4:
        d.rectangle((0, 0, W, H), fill=c.DARK + (int(255 * (1 - t / 0.4)),))
    c.subtitles(d, t, ch)
    c.credit_bar(d, credit_for(t))
    return im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", type=float)
    ap.add_argument("--at", type=float, nargs="*")
    a = ap.parse_args()
    (HERE / "out").mkdir(exist_ok=True)
    if a.at:
        for t in a.at:
            frame(t).convert("RGB").save(HERE / "out" / f"at_{t:05.1f}.jpg", quality=88)
    elif a.stills:
        print(c.contact_sheet(frame, ch, HERE / "out" / "stills.jpg", a.stills))
    else:
        print(c.render(frame, ch, HERE / "candidates" / "ch08.mp4"))


if __name__ == "__main__":
    main()
