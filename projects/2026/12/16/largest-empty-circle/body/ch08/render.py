"""Chapter 8 (広がる空白). Script: ../../script.md, section "8."; rules: ../STYLE.md.

    python3 render.py              # candidates/ch08.mp4
    python3 render.py --stills 2   # out/stills.jpg

Scenes (by the narration's lines):
  map     0.0- 4.9  Japan's CellMap of 2005 -> 2010 -> 2015 -> 2020 (each year's own 1 km mesh) with the share counter
  bars    4.9-20.0  chart: inhabited 1 km cells 2005/2010/2015/2020 (axis from 0), the card -4,658
  tokyo  20.0-30.0  the share of empty land in 4 cards, "+1,500 km2 every 5 years" and Tokyo filled 2/3 (white)
  diff   30.0-44.1  CellMap 2020 with the cells that lost all residents 2015->2020 (orange) and the new ones (green)
  futaba 44.1-66.0  three panels (2010, 2015, 2020) with that year's cells and the circle on the same point
  forecast 66.0-    2050: 2 of 10 squares of the inhabited area turn white (waffle) and the card

Year meshes: CACHE/past/<year>/*.zip (trial/09_past_years.py reads them the same way); parsed codes cached in out/codes.npz.
"""
from __future__ import annotations

import argparse
import sys
import zipfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import common as c  # noqa: E402
from common import W, H, ease, ramp, text  # noqa: E402

ch = c.Chapter(8)
OUT = HERE / "out"
PAST = c.data("past_years")
YEARS = (2005, 2010, 2015, 2020)
ORANGE = (255, 121, 30)       # a 1 km cell that lost all its residents between two censuses (legend on screen)
GREEN = (70, 220, 160)        # a 1 km cell where people started to live (legend on screen)
FUTABA = (140.9172, 37.4385)  # past_years.json "双葉町(2020年の最良)": the fixed point whose circle is followed
FUTABA_R = {2010: PAST["2010"]["双葉町(2020年の最良)"], 2015: PAST["2015"]["双葉町(2020年の最良)"],
            2020: PAST["2020"]["双葉町(2020年の最良)"]}


# ---------------------------------------------------------------- the year meshes
def parse_zip_year(year):
    codes = set()
    for z in sorted((c.CACHE / "past" / str(year)).glob("*.zip")):
        with zipfile.ZipFile(z) as zf:
            for name in zf.namelist():
                lines = zf.read(name).decode("cp932").splitlines()
                head = lines[0].split(",")
                pcol = 4 if head[1] == "HTKSYORI" else 1
                for ln in lines[2:]:
                    f = ln.split(",")
                    if len(f) > pcol and f[0].isdigit() and f[pcol] not in ("0", ""):
                        codes.add(int(f[0]))
    return codes


def load_codes():
    p = OUT / "codes.npz"
    if not p.exists():
        import duckdb
        OUT.mkdir(parents=True, exist_ok=True)
        d = {}
        for y in (2005, 2010, 2015):
            d[str(y)] = np.array(sorted(parse_zip_year(y)))
        rows = duckdb.connect().execute(f"select KEY_CODE, T001100001 from '{c.MESH}'").fetchall()
        d["2020"] = np.array(sorted({int(k) for k, v in rows if v != "0"}))
        np.savez(p, **d)
    z = np.load(p)
    return {y: z[str(y)] for y in YEARS}


def code_rc(codes):
    """absolute 1 km row (lat*120) and column (lon*80) of mesh codes."""
    p, u = codes // 1000000, codes // 10000 % 100
    r, v = codes // 1000 % 10, codes // 100 % 10
    s, w = codes // 10 % 10, codes % 10
    return p * 80 + r * 10 + s, (u + 100) * 80 + v * 10 + w


R0, C0 = 3600, 10272          # row of lat 30.0, column of lon 128.4
GR, GC = 1872, 1424


def to_grid(codes):
    R, C = code_rc(codes)
    g = np.zeros((GR, GC), bool)
    ok = (R - R0 >= 0) & (R - R0 < GR) & (C - C0 >= 0) & (C - C0 < GC)
    g[R[ok] - R0, C[ok] - C0] = True
    return g


CODES = load_codes()
GRIDS = {y: to_grid(CODES[y]) for y in YEARS}
for y in YEARS:
    want = PAST[str(y)]["inhabited_meshes"]
    assert len(CODES[y]) == want, (y, len(CODES[y]), want)
LOST = np.setdiff1d(CODES[2015], CODES[2020])
NEW = np.setdiff1d(CODES[2020], CODES[2015])
assert len(LOST) == PAST["2020"]["lost_all_residents_since_prev"] and len(NEW) == PAST["2020"]["newly_inhabited_since_prev"]

_LAND = None


def land():
    global _LAND
    if _LAND is None:
        _LAND = np.asarray(c.cells()) > 0
    return _LAND


def year_raster(year):
    """The opening's raster (0 sea, 1 empty land, 2 inhabited) with the inhabited cells of `year`."""
    L = land()
    n, m = L.shape
    lat = c.LAT1 - (np.arange(n) + 0.5) / 480
    lon = c.LON0 + (np.arange(m) + 0.5) / 320
    gi = np.clip(np.floor(lat * 120).astype(int) - R0, 0, GR - 1)
    gj = np.clip(np.floor(lon * 80).astype(int) - C0, 0, GC - 1)
    inh = GRIDS[year][gi][:, gj]
    return np.where(L, 1 + inh, 0).astype(np.uint8)


_maps: dict = {}


def japan_map(year):
    """RGBA Japan of that year (cached; copy before drawing)."""
    if year not in _maps:
        _maps[year] = c.CellMap(year_raster(year)).view(*c.JAPAN)
    return _maps[year]


def cell_centres(codes):
    R, C = code_rc(codes)
    return (C + 0.5) / 80, (R + 0.5) / 120


# ---------------------------------------------------------------- helpers
def layer():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im, "RGBA")


def over(base, lay):
    base.alpha_composite(lay)


def pill(d, x0, y0, x1, y1, alpha=1.0, outline=(150, 166, 200)):
    if alpha <= 0.01:
        return
    d.rounded_rectangle((x0, y0, x1, y1), 16, fill=(22, 22, 29, int(220 * alpha)), outline=outline + (int(255 * alpha),), width=2)


def comma(n):
    return f"{n:,}"


# ---------------------------------------------------------------- scene 1: the map through the years
def scene_map(t):
    p = 3 * ease((t - 1.0) / 3.2)               # 0..3 over the line
    k = min(2, int(p))
    base = c.blend(japan_map(YEARS[k]), japan_map(YEARS[k + 1]), p - k) if p < 3 else japan_map(2020)
    im = base.copy()
    d = ImageDraw.Draw(im, "RGBA")
    a = ramp(t, 0.3)
    share = [PAST[str(y)]["uninhabited_share"] * 100 for y in YEARS]
    v = share[k] + (share[k + 1] - share[k]) * (p - k) if p < 3 else share[3]
    text(d, (72, 62), "人が住んでいない陸地", 40, fill=c.YELLOW, alpha=a, stroke=5)
    s = f"{v:.1f}"
    text(d, (66, 108), s, 132, alpha=a, stroke=7)
    text(d, (78 + c.font(132).getlength(s), 178), "%", 64, alpha=a, stroke=5)
    year = YEARS[int(round(p))]
    text(d, (72, 262), f"{year}年", 96, alpha=a, stroke=7)
    c.legend(d, 72, 392, alpha=a)
    return im


# ---------------------------------------------------------------- scene 2: the bars
BARS = [(y, PAST[str(y)]["inhabited_meshes"]) for y in YEARS]


def scene_bars(t):
    im, d = c.canvas()
    ts = ch.at(1, "ヒトノ")
    text(d, (W / 2, 56), "人が住む 1 km 四方のマス (個)", 48, anchor="mm", alpha=ramp(t, ts))
    base_y, top_h, vmax = 780, 540, 200000
    x0, bw, gap = 250, 200, 80
    d.line((x0 - 40, base_y, x0 + 4 * bw + 3 * gap + 40, base_y), fill=c.PALE + (255,), width=4)
    text(d, (x0 - 60, base_y), "0", 40, fill=c.PALE, anchor="rm", alpha=ramp(t, ts))
    # when each bar appears, and when it is the one being talked about
    t05 = ch.at(1, "ニセン")
    t20 = ch.at(1, "センニ") - 0.1
    t10 = t20 - 1.1
    t15 = t20 - 0.55
    appear = [t05, t10, t15, t20]
    tops = {}
    for k, (y, v) in enumerate(BARS):
        a = ramp(t, appear[k], 0.5)
        if a <= 0:
            continue
        h = v / vmax * top_h * a
        x = x0 + k * (bw + gap)
        hi = (k == 0) or (k == 3 and t >= t20)
        col = c.HILITE if hi else c.GREY
        d.rectangle((x, base_y - h, x + bw, base_y), fill=col + (255,))
        text(d, (x + bw / 2, base_y + 24), f"{y}年", 48, anchor="ma", alpha=a, stroke=4)
        val = comma(v)
        if k == 0:
            la = ramp(t, ch.at(1, "ハチマンセン"), 0.4)
        elif k == 3:
            la = ramp(t, ch.at(1, "ナナマン"), 0.4)
        else:
            la = ramp(t, appear[k] + 0.3, 0.4)
        text(d, (x + bw / 2, base_y - v / vmax * top_h - 20), val, 56, anchor="ms", alpha=la, stroke=5,
             fill=c.WHITE)
        tops[k] = (x, base_y - v / vmax * top_h)
    # the gap 2005 -> 2020: a level line from the first bar and the card
    ga = ramp(t, ch.at(1, "ゴネンデ"), 0.5)
    if ga > 0 and 0 in tops and 3 in tops:
        yl = tops[0][1]
        xa, xb = tops[0][0] + bw, tops[3][0] + bw
        d.line((xa, yl, xb, yl), fill=c.HILITE + (int(255 * ga),), width=4)
        yb = tops[3][1]
        d.line((tops[3][0] + bw + 18, yl, tops[3][0] + bw + 18, yb), fill=c.YELLOW + (int(255 * ga),), width=6)
        ca = ramp(t, ch.at(1, "ヨンセン"), 0.4)
        s = "-4,658"
        pp = c.pop(t, ch.at(1, "ヨンセン"))
        size = int(120 * pp)
        w = c.font(size).getlength(s)
        cx, cy = 1620, 400
        pill(d, cx - w / 2 - 40, cy - 90, cx + w / 2 + 40, cy + 140, ca)
        text(d, (cx, cy), s, size, anchor="mm", fill=c.YELLOW, alpha=ca)
        text(d, (cx, cy + 82), "15年で減った個数", 40, anchor="mm", fill=c.WHITE, alpha=ca)
        # the pill and the line meet: a thin leader from the gap to the card
        d.line((tops[3][0] + bw + 18, (yl + yb) / 2, cx - w / 2 - 40, cy + 15), fill=c.YELLOW + (int(160 * ca),), width=3)
    return im


# ---------------------------------------------------------------- scene 3: shares and Tokyo
_tokyo = None


def tokyo_shape():
    """(rings in px, mask image, cumulative-area x for 2/3) for Tokyo's mainland (islands cut off), fitted to a box."""
    global _tokyo
    if _tokyo is None:
        rings = [r for r in c.pref_outline(13) if max(p[1] for p in r) > 35.5 and max(p[0] for p in r) < 140.0]
        lon0 = min(p[0] for r in rings for p in r)
        lon1 = max(p[0] for r in rings for p in r)
        lat0 = min(p[1] for r in rings for p in r)
        lat1 = max(p[1] for r in rings for p in r)
        k = np.cos(np.radians(35.7))
        bw, bh = 800, 420
        sc = min(bw / ((lon1 - lon0) * k), bh / (lat1 - lat0))
        ox, oy = 1040, 350
        pts = [[(ox + (lon - lon0) * k * sc, oy + (lat1 - lat) * sc) for lon, lat in r] for r in rings]
        mask = Image.new("L", (W, H), 0)
        md = ImageDraw.Draw(mask)
        for r in pts:
            md.polygon(r, fill=255)
        m = np.asarray(mask) > 0
        col = m.sum(axis=0).cumsum()
        x23 = int(np.searchsorted(col, col[-1] * 2 / 3))
        _tokyo = (pts, mask, x23, m)
    return _tokyo


def scene_tokyo(t):
    im, d = c.canvas()
    text(d, (W / 2, 62), "人が住んでいない陸地の割合", 48, anchor="mm", alpha=ramp(t, 20.1))
    for k, y in enumerate(YEARS):
        x = 150 + k * 410
        a = ramp(t, 20.3 + 0.35 * k, 0.4)
        pill(d, x, 112, x + 380, 282, a)
        text(d, (x + 190, 120), f"{y}年", 40, anchor="ma", alpha=a, fill=c.PALE)
        text(d, (x + 190, 268), f"{PAST[str(y)]['uninhabited_share'] * 100:.1f}%", 80, anchor="ms", alpha=a)
    # +1,500 km2 per 5 years
    t_n = ch.at(2, "ゴヒャクヘエ")
    a = ramp(t, ch.at(2, "ゴネンゴトニ"), 0.5)
    text(d, (110, 420), "5年ごとに", 64, alpha=a, stroke=4)
    text(d, (110, 510), "約1,500", 140, alpha=ramp(t, t_n - 0.2, 0.5), fill=c.WHITE, stroke=6)
    text(d, (110 + c.font(140).getlength("約1,500") + 20, 612), "km²", 80, alpha=ramp(t, t_n - 0.2, 0.5), stroke=5)
    text(d, (110, 740), "誰も住んでいない陸地が増える", 48, alpha=ramp(t, ch.at(2, "フエテ"), 0.5), stroke=4)
    # Tokyo
    pts, mask, x23, m = tokyo_shape()
    ta = ch.at(2, "トオキョオトノ")
    a = ramp(t, ta, 0.5)
    if a > 0:
        lay, ld = layer()
        grey = Image.new("RGBA", (W, H), (65, 65, 72, int(255 * a)))
        lay.paste(grey, (0, 0), mask)
        u = ease((t - ch.at(2, "オヨソ") - 0.0) / 1.6) if t >= ch.at(2, "オヨソ") else 0.0
        u = ease((t - (ta + 0.3)) / 2.0)
        xs = int(pts_min_x(pts) + (x23 - pts_min_x(pts)) * u)
        white = Image.new("RGBA", (W, H), c.EMPTY + (int(255 * a),))
        wm = mask.copy()
        ImageDraw.Draw(wm).rectangle((max(xs, 0), 0, W, H), fill=0)
        lay.paste(white, (0, 0), wm)
        ld2 = ImageDraw.Draw(lay, "RGBA")
        from PIL import ImageFilter
        edge = Image.composite(Image.new("L", (W, H), 255), Image.new("L", (W, H), 0), mask.filter(ImageFilter.MaxFilter(5)))
        ring = Image.fromarray((np.asarray(mask.filter(ImageFilter.MaxFilter(5))).astype(int) - np.asarray(mask.filter(ImageFilter.MinFilter(5))).astype(int)).clip(0, 255).astype(np.uint8))
        lay.paste(Image.new("RGBA", (W, H), c.PALE + (int(255 * a),)), (0, 0), ring)
        over(im, lay)
        d = ImageDraw.Draw(im, "RGBA")
        full = "東京都の約3分の2の広さ"
        x = 1440 - c.font(52).getlength(full) / 2
        text(d, (x, 790), "東京都", 52, anchor="la", alpha=a, stroke=4)
        text(d, (x + c.font(52).getlength("東京都"), 790), "の約3分の2の広さ", 52, anchor="la",
             alpha=ramp(t, ch.at(2, "サンブンノニノ"), 0.5), stroke=4)
    return im


def pts_min_x(pts):
    return min(p[0] for r in pts for p in r)


# ---------------------------------------------------------------- scene 4: cells that lost / gained residents
_diff = None
_cm2020 = None
ZOOM = (139.6, 37.3, 340.0)     # Tohoku-Kanto-Chubu: a 1 km cell is about 3 px wide here


def diff_cells():
    global _diff
    if _diff is None:
        rng = np.random.default_rng(3)
        out = []
        for codes in (LOST, NEW):
            lon, lat = cell_centres(codes)
            p = rng.permutation(len(lon))
            out.append((lon[p], lat[p]))
        _diff = out
    return _diff


def dots(d, ll, view, col, f):
    """Each changed square at its true size on this view (at least 1 px)."""
    lon, lat = ll
    n = int(len(lon) * f)
    k = np.cos(np.radians(view[1]))
    x = W / 2 + (lon[:n] - view[0]) * view[2] * k
    y = H / 2 - (lat[:n] - view[1]) * view[2]
    w = max(1.0, view[2] * k / 80)
    h = max(1.0, view[2] / 120)
    for xx, yy in zip(x, y):
        if -10 < xx < W + 10 and -10 < yy < H + 10:
            if w <= 1.5 and h <= 1.5:
                d.point((int(xx), int(yy)), fill=col + (255,))
            else:
                ww, hh = max(w, 5.0), max(h, 5.0)      # a little larger than true size so the specks read on red-brown and white
                d.rectangle((xx - ww / 2, yy - hh / 2, xx + ww / 2, yy + hh / 2), fill=col + (255,), outline=(20, 20, 30, 230), width=1)


def scene_diff(t):
    global _cm2020
    tz = ch.at(3, "スム")
    u = (t - tz) / 3.5
    view = c.lerp_view(c.JAPAN, ZOOM, u)
    if u <= 0:
        im = japan_map(2020).copy().convert("RGB")
    else:
        if _cm2020 is None:
            _cm2020 = c.CellMap(year_raster(2020))
        im = _cm2020.view(*view).convert("RGB")
    d = ImageDraw.Draw(im, "RGBA")
    lost, new = diff_cells()
    fl = ease((t - (ch.at(3, "ヨンセン") - 0.2)) / 3.2)
    fn = ease((t - ch.at(3, "イッポオデ") - 0.5) / 3.2)
    dots(d, lost, view, ORANGE, fl)
    dots(d, new, view, GREEN, fn)
    a = ramp(t, 30.2)
    text(d, (72, 56), "2015年 → 2020年", 72, alpha=a, stroke=6)
    la = ramp(t, ch.at(3, "ゴネンカラ"), 0.5)
    d.rectangle((72, 196, 72 + 46, 196 + 46), fill=ORANGE + (int(255 * la),), outline=(0, 0, 0, int(255 * la)), width=3)
    text(d, (140, 186), "全国で、住む人がいなくなったマス", 40, alpha=la, stroke=5)
    nl = int(PAST["2020"]["lost_all_residents_since_prev"] * fl)
    text(d, (72, 238), f"{comma(nl)}個", 100, alpha=la, stroke=7)
    na = ramp(t, ch.at(3, "イッポオデ"), 0.5)
    d.rectangle((72, 406, 72 + 46, 406 + 46), fill=GREEN + (int(255 * na),), outline=(0, 0, 0, int(255 * na)), width=3)
    text(d, (140, 396), "全国で、新しく人が住み始めたマス", 40, alpha=na, stroke=5)
    nn = int(PAST["2020"]["newly_inhabited_since_prev"] * fn)
    text(d, (72, 448), f"{comma(nn)}個", 100, alpha=na, stroke=7)
    return im.convert("RGBA")


# ---------------------------------------------------------------- scene 5: Futaba
PW, PH, PPD = 580, 620, 24 * 110.95        # panel size, and px per degree of latitude (24 px per km)
PY = 200
PX = {2010: 70, 2015: 670, 2020: 1270}
_panels: dict = {}


def panel(year):
    if year in _panels:
        return _panels[year]
    L = land()
    k = np.cos(np.radians(FUTABA[1]))
    xs, ys = np.meshgrid(np.arange(PW), np.arange(PH))
    lon = FUTABA[0] + (xs - PW / 2 + 0.5) / (PPD * k)
    lat = FUTABA[1] - (ys - PH / 2 + 0.5) / PPD
    i = np.clip(((c.LAT1 - lat) * 480).astype(int), 0, L.shape[0] - 1)
    j = np.clip(((lon - c.LON0) * 320).astype(int), 0, L.shape[1] - 1)
    gi = np.clip(np.floor(lat * 120).astype(int) - R0, 0, GR - 1)
    gj = np.clip(np.floor(lon * 80).astype(int) - C0, 0, GC - 1)
    cls = np.where(L[i, j], 1 + GRIDS[year][gi, gj], 0)
    rgb = np.array([c.SEA, c.EMPTY, c.LIVED], np.uint8)[cls]
    _panels[year] = Image.fromarray(rgb).convert("RGBA")
    return _panels[year]


def returned_cells():
    """Cells inhabited in 2020 but not in 2015, near the circle: as panel-pixel rectangles."""
    new = np.setdiff1d(CODES[2020], CODES[2015])
    lon, lat = cell_centres(new)
    k = np.cos(np.radians(FUTABA[1]))
    dx = (lon - FUTABA[0]) * k * 110.95 * 1.0
    dy = (lat - FUTABA[1]) * 110.95
    near = np.hypot(dx, dy) < 12.5
    out = []
    for lo, la in zip(lon[near], lat[near]):
        x = PW / 2 + (lo - 0.5 / 80 - FUTABA[0]) * PPD * k
        y = PH / 2 - (la + 0.5 / 120 - FUTABA[1]) * PPD
        out.append((x, y, x + PPD * k / 80, y + PPD / 120))
    return out


RET = None


def scene_futaba(t):
    global RET
    im, d = c.canvas()
    t0 = ch.at(4, "フクシマケンノ")
    appear = {2010: ch.at(4, "ニセン"), 2015: ch.at(5, "ニセンジュウ"), 2020: ch.at(5, "ソシテニ")}
    circ = {2010: ch.at(4, "チョッケエ"), 2015: ch.at(5, "チョッケエジュウ"), 2020: ch.at(5, "チョッケエ")}
    diam = {y: c.diameter(r) for y, r in FUTABA_R.items()}
    # place name, on its word
    pa = ramp(t, ch.at(4, "フタバマチニ") - 0.1, 0.5)
    text(d, (W / 2 - 60, 52), "福島県 双葉町", 60, anchor="mm", alpha=pa, stroke=5)
    for y in (2010, 2015, 2020):
        a = ramp(t, appear[y] - 0.2, 0.5)
        x = PX[y]
        if a <= 0:
            continue
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        p = c.fade(panel(y), a)
        lay.alpha_composite(p, (x, PY))
        ld = ImageDraw.Draw(lay, "RGBA")
        ld.rectangle((x - 2, PY - 2, x + PW + 1, PY + PH + 1), outline=(150, 166, 200, int(255 * a)), width=3)
        text(ld, (x + PW / 2, PY - 14), f"{y}年", 92, anchor="ms", alpha=a, stroke=7)
        # the circle of that year, grown from the point to its size
        ca = ramp(t, circ[y] - 0.1, 0.4)
        if ca > 0:
            g = ease((t - circ[y]) / 1.4)
            rpx = FUTABA_R[y] / 110.95 * PPD * max(g, 0.02)
            cx, cy = x + PW / 2, PY + PH / 2
            wd = max(3, min(10, int(rpx / 5)))
            for wdt, col in ((wd + 4, (0, 0, 0, int(200 * ca))), (wd, c.RED + (int(255 * ca),))):
                ld.ellipse((cx - rpx, cy - rpx, cx + rpx, cy + rpx), outline=col, width=wdt)
            text(ld, (x + PW / 2, PY + PH + 12), f"直径 {diam[y]} km" if y != 2010 else "直径 約1 km", 56,
                 anchor="ma", alpha=ca, stroke=5)
        over(im, lay)
    d = ImageDraw.Draw(im, "RGBA")
    # the cells around the circle where people began to live again: yellow outlines on the 2020 panel
    ra = ramp(t, ch.at(5, "エンノ"), 0.5)
    if ra > 0:
        if RET is None:
            RET = returned_cells()
        for x0, y0, x1, y1 in RET:
            xx, yy = PX[2020], PY
            if 0 <= x0 and x1 <= PW and 0 <= y0 and y1 <= PH:
                d.rectangle((xx + x0, yy + y0, xx + x1, yy + y1), outline=c.YELLOW + (int(255 * ra),), width=3)
        text(d, (PX[2020] + PW / 2, 150), "", 10)
        ya = ramp(t, ch.at(5, "マワリノ"), 0.5)
        d.rectangle((1290, 34, 1290 + 40, 34 + 40), outline=c.YELLOW + (int(255 * ya),), width=5)
        text(d, (1348, 28), "新しく人が住んだマス", 44, alpha=ya, stroke=5)
    return im


# ---------------------------------------------------------------- scene 6: 2050
def scene_forecast(t):
    im, d = c.canvas()
    a1 = ramp(t, ch.at(6, "ゴジュウネンマデニ") - 0.5, 0.5)
    text(d, (110, 190), "2050年までに", 100, alpha=a1, stroke=5)
    a2 = ramp(t, ch.at(6, "イマ"), 0.5)
    text(d, (110, 330), "いま人が住んでいる地域の", 56, alpha=a2, fill=c.PALE)
    a3 = ramp(t, ch.at(6, "オヨソ"), 0.5)
    pp = c.pop(t, ch.at(6, "オヨソ"))
    text(d, (110, 400), "約2割", int(190 * pp), alpha=a3, stroke=6)
    a4 = ramp(t, ch.at(6, "ダレモ"), 0.5)
    text(d, (110, 640), "誰も住まなくなる見込み", 64, alpha=a4, stroke=5)
    text(d, (110, 740), "(国土審議会)", 44, alpha=a4, fill=c.PALE)
    # waffle: 100 squares = the area where people live now; 20 turn white
    gx, gy, cs, gp = 1050, 105, 66, 6
    order = np.random.default_rng(11).permutation(100)[:20]
    rank = {int(v): k for k, v in enumerate(order)}
    tt = ch.at(6, "ニワリニ")
    ga = ramp(t, ch.at(6, "イマ"), 0.6)
    for n in range(100):
        r, q = divmod(n, 10)
        x, y = gx + q * (cs + gp), gy + r * (cs + gp)
        col = c.LIVED
        if n in rank:
            u = ramp(t, tt + 0.07 * rank[n], 0.3)
            col = tuple(int(c.LIVED[i] + (c.EMPTY[i] - c.LIVED[i]) * u) for i in range(3))
        d.rectangle((x, y, x + cs, y + cs), fill=col + (int(255 * ga),))
    text(d, (gx + 5 * (cs + gp) - gp / 2, gy + 10 * (cs + gp) + 6), "人が住んでいる地域 = 100 マス", 36, anchor="ma",
         alpha=ga, fill=c.PALE, stroke=3)
    return im


# ---------------------------------------------------------------- the whole chapter
S = [0.0, ch.at(1), ch.at(2), ch.at(3), ch.at(4), ch.at(6), 1e9]
SCENES = [scene_map, scene_bars, scene_tokyo, scene_diff, scene_futaba, scene_forecast]
CRED = [c.credits(c.CREDIT_CENSUS_PAST, c.CREDIT_LAND), c.credits(c.CREDIT_CENSUS_PAST),
        c.credits(c.CREDIT_CENSUS_PAST, c.CREDIT_N03), c.credits(c.CREDIT_CENSUS_PAST, c.CREDIT_LAND),
        c.credits(c.CREDIT_CENSUS_PAST, c.CREDIT_LAND),
        c.credits("2050年の見込み: 国土審議会「国土の長期展望」中間とりまとめ (2011)")]
XF = 0.4


def frame(t):
    k = max(i for i in range(6) if t >= S[i] - XF / 2)
    im = SCENES[k](t)
    cred = CRED[k]
    if k > 0 and t < S[k] + XF / 2:
        im = c.blend(SCENES[k - 1](t), im, (t - (S[k] - XF / 2)) / XF)   # pictures only, no subtitles yet
        cred = CRED[k - 1] if t < S[k] else CRED[k]
    im = im.copy()
    d = ImageDraw.Draw(im, "RGBA")
    c.subtitles(d, t, ch)
    c.credit_bar(d, cred)
    return im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", type=float)
    ap.add_argument("--at", type=float, nargs="+")
    a = ap.parse_args()
    if a.at:
        for tt in a.at:
            p = HERE / "out" / f"at_{tt:05.1f}.png"
            frame(tt).convert("RGB").save(p)
            print(p)
    elif a.stills:
        print(c.contact_sheet(frame, ch, HERE / "out" / "stills.jpg", a.stills))
    else:
        print(c.render(frame, ch, HERE / "candidates" / "ch08.mp4"))


if __name__ == "__main__":
    main()
