"""8. 人口で線を引き直す (11 本とも灯ったまま).

    python render.py            # candidates/ch08.mp4
    python render.py --stills   # candidates/stills.jpg
    python render.py --at 12 40 # single frames

Scenes (times are voice.wav seconds; word times were read from silences in voice.wav):
  chart   0.0-16.4  11 本の横棒を ORDER の順から割合の順へ並べ替え、2 つの束を括弧でくくる
  map    16.4-29.2  中部。11 本を重ね、束のあいだ (6 県と静岡の西) を薄い帯で、「約150km」と県の名前
  card   29.2-36.1  日本の人口 1億2615万人、その半分 6307万人
  map    36.1-63.4  列島。南北の線が東から西へ動き、東と西の人口が釣り合う東経 138.24 度で止まる。
                    寄って上越、長野、上田、茅野、藤枝、焼津。引いて富士川と糸魚川の 5 本の束の中
  figure 63.4-81.4  人のいる点の雲。北から時計回りに 45.3 度の軸、それに直角な線が人口を半分に分ける所まで動く
  map    81.4-99.6  中部。斜めの線と羽咋、高岡、富山、辰野、南アルプス、熱海。富山は東日本、熱海は西日本
  map    99.6-end   中部。11 本、経線、斜めの線、関ヶ原

計算で出した 2 本 (経線と斜めの線) は 11 本の線の色を使わず、明るい灰の破線にして、左上の札で名前を出す。
"""
from __future__ import annotations

import json
import math
import sys
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import *  # noqa: E402,F403
from common import CACHE, LINES, BBOX, BASE_PPD, COSPHI, _grid  # noqa: E402

CHAP = 8
META = load_lines(CHAP)
LN = META["lines"]
TOTAL = META["total"]

MAP_CREDIT = POP_CREDIT + " / " + LINE_CREDIT
WHITE = (255, 255, 255)
CALC = (214, 220, 232)                 # 計算で出した線 (経線、斜めの線) の色: 明るい灰の破線
GREY = (170, 178, 196)

SORTED = sorted(ORDER, key=share)
B1 = ["freq", "istl", "dialect", "ntt", "meti"]       # 富士川と糸魚川のあたり 48.9〜52.5%
B2 = ["jma", "sangen", "donbei", "zoni"]              # 関ヶ原のあたり 60.2〜63.7%

# word times (silencedetect on voice.wav)
T_SORT0, T_SORT1 = 2.3, 5.0
T_B1, T_B2 = 5.98, 11.32
T_BAND, T_150 = LN[2]["start"], 19.45
T_PREFS = [(21.63, "愛知", (137.20, 35.02)), (22.54, "岐阜", (137.00, 35.95)), (23.33, "三重", (136.40, 34.55)),
           (24.21, "富山", (137.30, 36.62)), (24.94, "石川", (136.80, 37.05)), (25.83, "福井", (136.20, 35.85)),
           (26.78, "静岡の西", (137.95, 34.85))]
T_CARD = LN[3]["start"]
T_HALF_TXT = 32.4
T_SWEEP0, T_SWEEP1 = 37.2, 43.4
T_ANS, T_DEG = 44.08, 44.95
T_ZOOM = 46.0
T_CITIES = [(47.10, "上越市", (138.236, 37.148), (130, 0)), (47.81, "長野市", (138.181, 36.649), (-130, 0)),
            (48.60, "上田市", (138.249, 36.402), (130, 0)), (50.50, "茅野市", (138.159, 35.996), (-130, 0)),
            (52.50, "藤枝市", (138.252, 34.867), (-130, 0)), (53.90, "焼津市", (138.319, 34.867), (130, 0))]
T_BUNDLE, T_BUNDLE_TXT = LN[6]["start"], 58.92
T_FIG = 63.4
T_NANAME = 67.16
T_ROT0, T_ROT1, T_NE = 71.86, 73.6, 74.36
T_PERP, T_PSWEEP0, T_PSWEEP1 = 77.51, 78.77, 81.0
T_DIAGMAP = 81.4
T_DCITIES = [(82.50, "羽咋市", (136.776, 36.893), (-120, 0)), (84.40, "高岡市", (137.026, 36.754), (-70, 52)),
             (85.40, "富山市", (137.211, 36.695), (60, -50)), (87.40, "辰野町", (137.989, 35.983), (-130, 0)),
             (89.60, "南アルプス市", (138.465, 35.608), (170, 0)), (92.20, "熱海市", (139.072, 35.096), (120, 0))]
T_TOYAMA, T_ATAMI = 95.78, 97.45
T_END = 99.6
T_SEKI, T_CHUBU = 102.15, 104.45

CAM_JAPAN = (137.8, 37.6, 60)
CAM_BAND = (137.25, 35.85, 185)
CAM_MERID = (138.24, 36.0, 235)
CAM_BUNDLE = (137.85, 36.0, 150)
CAM_FIG = (137.3, 37.0, 58)
CAM_DIAG = (137.92, 36.04, 250)
CAM_END = (137.45, 35.95, 150)

MERID_LON = SPLIT["half_meridian"]["lon"]
DIAG_ENDS = SPLIT["diagonal"]["line_ends"]
BEARING = SPLIT["diagonal"]["axis_bearing_deg"]
SEKI = (136.467, 35.367)


# ---------- data ----------

@lru_cache(None)
def mesh():
    import duckdb
    return duckdb.connect().execute(
        f"select lon, lat, pop from '{CACHE / 'mesh_eastcount.parquet'}'").fetchnumpy()


@lru_cache(None)
def merid_cum():
    """Longitudes sorted and the population at or west of each (for the moving meridian)."""
    m = mesh()
    o = np.argsort(m["lon"])
    return m["lon"][o], np.cumsum(m["pop"][o].astype(np.int64)), int(m["pop"].sum())


def merid_counts(lon):
    xs, cs, tot = merid_cum()
    i = np.searchsorted(xs, lon, side="right")
    west = int(cs[i - 1]) if i > 0 else 0
    return tot - west, west                     # east, west


@lru_cache(None)
def diag_frame():
    """The principal axis as trial/03_population_split.py: cells with people, unweighted, lon scaled by cos 36."""
    m = mesh()
    k = math.cos(math.radians(36))
    c = (float(m["lon"].mean()), float(m["lat"].mean()))
    X = np.c_[(m["lon"] - c[0]) * k, m["lat"] - c[1]]
    w, v = np.linalg.eigh(np.cov(X.T))
    ax = v[:, np.argmax(w)]
    if ax[0] < 0:
        ax = -ax
    pr = X @ ax
    o = np.argsort(pr)
    cs = np.cumsum(m["pop"][o].astype(np.int64))
    tot = int(cs[-1])
    pm = float(pr[o][np.searchsorted(cs, tot / 2)])
    return c, k, ax, pr[o], cs, tot, pm


def diag_counts(p):
    _, _, _, prs, cs, tot, _ = diag_frame()
    i = np.searchsorted(prs, p, side="right")
    sw = int(cs[i - 1]) if i > 0 else 0
    return tot - sw, sw                         # north-east, south-west


def diag_point(p, s):
    """lon, lat of the point at p along the axis and s along the perpendicular (scaled degrees)."""
    c, k, ax, *_ = diag_frame()
    perp = (-ax[1], ax[0])
    x, y = p * ax[0] + s * perp[0], p * ax[1] + s * perp[1]
    return c[0] + x / k, c[1] + y


# ---------- layers made here (in memory) ----------

@lru_cache(None)
def pref_polys() -> dict:
    gj = json.loads((CACHE / "land.geojson").read_text())
    out = {}
    for f in gj["features"]:
        g = f["geometry"]
        polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        out.setdefault(f["properties"]["pref"], []).extend(p[0] for p in polys if len(p[0]) > 30)
    return out


@lru_cache(None)
def band_layer() -> Image.Image:
    """L mask at BASE_PPD over BBOX: 愛知、岐阜、三重、富山、石川、福井 and Shizuoka west of the Fuji river."""
    from shapely.geometry import Polygon, box
    w, s, e, n = BBOX
    LW, LH = layer_size()
    img = Image.new("L", (LW, LH), 0)
    d = ImageDraw.Draw(img)
    px = lambda lo, la: ((lo - w) * BASE_PPD * COSPHI, (n - la) * BASE_PPD)
    for code in ["16", "17", "18", "21", "23", "24"]:
        for ring in pref_polys()[code]:
            d.polygon([px(*c) for c in ring], fill=255)
    for ring in pref_polys()["22"]:
        g = Polygon(ring).buffer(0).intersection(box(130, 30, 138.55, 40))
        for gg in ([g] if g.geom_type == "Polygon" else list(getattr(g, "geoms", []))):
            if gg.geom_type == "Polygon" and not gg.is_empty:
                d.polygon([px(*c) for c in gg.exterior.coords], fill=255)
    return img.filter(ImageFilter.GaussianBlur(4))


@lru_cache(None)
def cloud_img() -> Image.Image:
    """The cloud of cells with people at CAM_FIG, on the plain background."""
    m = mesh()
    x, y = to_screen(CAM_FIG, m["lon"], m["lat"])
    x, y = x.astype(int), y.astype(int)
    ok = (x >= 0) & (x < W) & (y >= 0) & (y < H)
    acc = np.zeros((H, W), np.float32)
    np.add.at(acc, (y[ok], x[ok]), 1.0)
    a = np.clip(acc / 2.0, 0, 1)[..., None] * 0.85
    base = np.asarray(_plain(), np.float32)
    dot = np.array([150, 176, 225], np.float32)
    return Image.fromarray((base * (1 - a) + dot * a).astype(np.uint8))


@lru_cache(None)
def _plain() -> Image.Image:
    y = np.linspace(0, 1, H)[:, None]
    x = np.linspace(-1, 1, W)[None, :]
    r = np.sqrt(x ** 2 * 0.6 + (y - 0.45) ** 2)
    k = np.clip(1.25 - r, 0.5, 1.0)[..., None]
    top = np.array([22, 22, 29], np.float32)
    return Image.fromarray((np.ones((H, W, 1), np.float32) * top * k).astype(np.uint8))


def plain_bg() -> Image.Image:
    return _plain().copy()


# ---------- drawing helpers ----------

def overlay():
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    return ov, ImageDraw.Draw(ov)


def paste(frame, ov, alpha=1.0):
    if alpha <= 0:
        return
    if alpha < 1:
        ov.putalpha(ov.getchannel("A").point(lambda v: int(v * alpha)))
    frame.paste(ov, (0, 0), ov)


def dashed(d, p0, p1, col=CALC, width=5, dash=20, gap=12, alpha=1.0, glow=True):
    """A dashed screen-space segment (the look of a computed line)."""
    (x0, y0), (x1, y1) = p0, p1
    L = math.hypot(x1 - x0, y1 - y0)
    if L < 1:
        return
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    s = 0.0
    segs = []
    while s < L:
        e = min(s + dash, L)
        segs.append(((x0 + ux * s, y0 + uy * s), (x0 + ux * e, y0 + uy * e)))
        s += dash + gap
    if glow:
        for a, b in segs:
            d.line((a, b), fill=(0, 0, 0, int(170 * alpha)), width=width + 6)
    for a, b in segs:
        d.line((a, b), fill=col + (int(255 * alpha),), width=width)


def label(frame, xy, text, alpha=1.0, size=36, colour=WHITE, outline=None):
    if alpha <= 0:
        return
    ov, d = overlay()
    text_box(d, xy, text, size=size, fill=colour, outline=outline)
    paste(frame, ov, alpha)


def label2(frame, xy, rows, alpha=1.0):
    """A label box of several rows at a screen point: [(text, size, colour), ...]."""
    if alpha <= 0:
        return
    ov, d = overlay()
    widths = [d.textlength(t, font=font(s)) for t, s, _ in rows]
    hs = [s * 1.35 for _, s, _ in rows]
    bw, bh = max(widths) + 40, sum(hs) + 24
    x, y = xy
    d.rounded_rectangle((x - bw / 2, y - bh / 2, x + bw / 2, y + bh / 2), radius=12, fill=(22, 22, 29, 210))
    cy = y - bh / 2 + 12
    for (t, s, c), h in zip(rows, hs):
        d.text((x, cy + h / 2), t, font=font(s), fill=c, anchor="mm")
        cy += h
    paste(frame, ov, alpha)


def name_box(frame, rows):
    """Top left: the names of the computed lines, each with a dashed swatch. rows [(text, alpha)]."""
    rows = [(t, a) for t, a in rows if a > 0]
    if not rows:
        return
    ov, d = overlay()
    f = font(34)
    bw = max(d.textlength(t, font=f) for t, _ in rows) + 150
    d.rounded_rectangle((40, 36, 40 + bw, 36 + 30 + 56 * len(rows)), radius=16,
                        fill=(22, 22, 29, int(190 * max(a for _, a in rows))))
    for i, (t, a) in enumerate(rows):
        cy = 36 + 15 + 56 * i + 28
        ov2, d2 = overlay()
        dashed(d2, (64, cy), (150, cy), width=6, dash=16, gap=10, glow=False)
        d2.text((168, cy), t, font=f, fill=WHITE, anchor="lm")
        paste(ov, ov2, a)
    frame.paste(ov, (0, 0), ov)


def city(frame, cam, ll, name, off, alpha, rows=None):
    """A pin at a city and its name beside it (a second row can be added)."""
    if alpha <= 0:
        return
    pin(frame, cam, *ll, None, colour=WHITE, alpha=alpha, r=8)
    x, y = to_screen(cam, *ll)
    if rows:
        label2(frame, (x + off[0], y + off[1]), rows, alpha)
    else:
        label(frame, (x + off[0], y + off[1]), name, alpha, size=34)


def all_lines(frame, cam, width=3, alpha=0.55, strong=(), strong_alpha=1.0, strong_width=5):
    for lid in ORDER:
        if lid in strong:
            draw_line(frame, cam, lid, width=strong_width, alpha=strong_alpha)
        else:
            draw_line(frame, cam, lid, width=width, alpha=alpha)


def meridian(frame, cam, lon, alpha=1.0, width=5):
    ov, d = overlay()
    x, _ = to_screen(cam, lon, 0)
    dashed(d, (x, 0), (x, H), width=width, alpha=alpha)
    frame.paste(ov, (0, 0), ov)


def diag_line(frame, cam, alpha=1.0, width=5, p=None, s=9.0):
    """The diagonal: between its line ends, or (p given) a long perpendicular to the axis at p."""
    ov, d = overlay()
    if p is None:
        a, b = to_screen(cam, *DIAG_ENDS[1]), to_screen(cam, *DIAG_ENDS[0])
    else:
        a, b = to_screen(cam, *diag_point(p, -s)), to_screen(cam, *diag_point(p, s))
    dashed(d, a, b, width=width, alpha=alpha)
    frame.paste(ov, (0, 0), ov)


# ---------- the sorted chart ----------

def chart8(frame, move, b1, b2, sixty):
    """common.chart's look with 11 rows kept above the subtitles; bars slide from ORDER to SORTED; brackets."""
    ov, d = overlay()
    X0, X1, Y0 = 430, 1300, 150
    rowh = 58                          # box ends at y 856, above the subtitles (y 880)
    n = len(ORDER)
    yb = Y0 + rowh * n + 6
    d.rounded_rectangle((90, 70, 1490, yb + 62), radius=20, fill=(22, 22, 29, 215))
    d.text((130, 124), "東の人口の割合", font=font(40), fill=WHITE, anchor="ls")
    xv = lambda v: X0 + (X1 - X0) * v / 100
    for v in (0, 50, 100):
        d.text((xv(v), yb + 30), f"{v}%", font=font(24, bold=True), fill=GREY, anchor="mm")
    for y in range(int(Y0 - 10), int(yb), 14):
        d.line((xv(50), y, xv(50), y + 7), fill=(220, 220, 230, 200), width=2)
    if sixty > 0:
        a = int(200 * sixty)
        for y in range(int(Y0 - 10), int(yb), 14):
            d.line((xv(60), y, xv(60), y + 7), fill=(220, 220, 230, a), width=2)
        d.text((xv(60), yb + 30), "60%", font=font(24, bold=True), fill=GREY + (int(255 * sixty),), anchor="mm")
    rowy = {}
    for lid in ORDER:
        i = lerp(ORDER.index(lid), SORTED.index(lid), ease(move))
        cy = Y0 + rowh * i + rowh / 2
        rowy[lid] = cy
        col, short, _ = LINES[lid]
        d.text((X0 - 24, cy), short, font=font(28, bold=True), fill=WHITE, anchor="rm")
        bh = rowh * 0.56
        d.rectangle((X0, cy - bh / 2, xv(share(lid)), cy + bh / 2), fill=col + (255,))
        d.text((xv(share(lid)) + 14, cy), f"{share(lid):.1f}%", font=font(28), fill=col + (255,), anchor="lm")
    frame.paste(ov, (0, 0), ov)
    for lids, u, rows in ((B1, b1, ["富士川と糸魚川", "のあたり"]), (B2, b2, ["関ヶ原", "のあたり"])):
        if u <= 0:
            continue
        ov, d = overlay()
        top = min(rowy[l] for l in lids) - rowh * 0.38
        bot = max(rowy[l] for l in lids) + rowh * 0.38
        xb = 1120
        mid = (top + bot) / 2
        h = (bot - top) / 2 * ease(u)
        c = WHITE + (255,)
        d.line((xb, mid - h, xb, mid + h), fill=c, width=4)
        d.line((xb - 16, mid - h, xb, mid - h), fill=c, width=4)
        d.line((xb - 16, mid + h, xb, mid + h), fill=c, width=4)
        d.line((xb, mid, xb + 14, mid), fill=c, width=4)
        a = ramp(u, 0.5, 1.0)
        for k, t in enumerate(rows):
            d.text((xb + 26, mid + (k - 0.5) * 40), t, font=font(32), fill=(255, 255, 255, int(255 * a)),
                   anchor="lm")
        frame.paste(ov, (0, 0), ov)


# ---------- scenes ----------

def scene_sort(t):
    f = plain_bg()
    chart8(f, ramp(t, T_SORT0, T_SORT1), ramp(t, T_B1, T_B1 + 0.6), ramp(t, T_B2, T_B2 + 0.6),
           ramp(t, T_B2 + 1.5, T_B2 + 2.0))
    return f, POP_CREDIT


def scene_band(t):
    cam = cam_lerp((137.6, 36.3, 120), CAM_BAND, ramp(t, 16.4, 18.0))
    f = night(cam)
    a = ramp(t, T_BAND + 0.6, T_BAND + 1.4)
    if a > 0:
        mask = view(band_layer(), cam).point(lambda v: int(v * 0.26 * a))
        f = Image.composite(Image.new("RGB", (W, H), WHITE), f, mask)
    all_lines(f, cam, width=3, alpha=0.9, strong=B1 + B2, strong_width=4)
    # 約150km: from the 関ヶ原 bundle (関ヶ原) east to the 富士川と糸魚川 bundle
    u = ramp(t, T_150, T_150 + 0.8)
    if u > 0:
        ov, d = overlay()
        la = 35.37
        x0, y0 = to_screen(cam, 136.47, la)
        x1, _ = to_screen(cam, 138.12, la)
        xe = x0 + (x1 - x0) * ease(u)
        d.line((x0, y0, xe, y0), fill=(0, 0, 0, 170), width=10)
        d.line((x0, y0, xe, y0), fill=WHITE + (255,), width=5)
        for xx, sgn in ((x0, 1), (xe, -1)):
            d.polygon([(xx, y0), (xx + 20 * sgn, y0 - 11), (xx + 20 * sgn, y0 + 11)], fill=WHITE + (255,))
        frame_a = ramp(t, T_150 + 0.5, T_150 + 0.9)
        text_box(d, ((x0 + x1) / 2, y0 - 50), "約150km", size=46, fill=(255, 255, 255, int(255 * frame_a)),
                 bg=(22, 22, 29, int(210 * frame_a)))
        f.paste(ov, (0, 0), ov)
    for tp, name, ll in T_PREFS:
        label(f, to_screen(cam, *ll), name, ramp(t, tp, tp + 0.3), size=34)
    return f, MAP_CREDIT


def scene_card(t):
    f = plain_bg()
    tot = merid_cum()[2]
    rows = [("日本の人口 " + man(tot), WHITE)]
    a = ramp(t, T_HALF_TXT, T_HALF_TXT + 0.4)
    rows.append(("その半分 " + man(tot // 2) if a > 0 else "　", WHITE))
    card(f, rows, y=440, size=72, gap=120)
    return f, POP_CREDIT


def sweep_lon(t):
    x = min(max((t - T_SWEEP0) / (T_SWEEP1 - T_SWEEP0), 0), 1)
    u = 1 - (1 - x) ** 2.4
    return lerp(145.6, MERID_LON, u)


def scene_merid(t):
    z1 = ramp(t, T_ZOOM, T_ZOOM + 1.0)
    z2 = ramp(t, T_BUNDLE - 0.2, T_BUNDLE + 1.2)
    cam = cam_lerp(CAM_JAPAN, CAM_MERID, z1) if z2 <= 0 else cam_lerp(CAM_MERID, CAM_BUNDLE, z2)
    f = night(cam)
    bund = ramp(t, T_BUNDLE_TXT, T_BUNDLE_TXT + 0.5)
    all_lines(f, cam, width=3, alpha=lerp(0.4, 0.3, bund), strong=B1, strong_alpha=lerp(0.4, 1.0, bund),
              strong_width=lerp(3, 5, bund))
    lon = sweep_lon(t)
    meridian(f, cam, lon, alpha=ramp(t, 36.1, 36.9))
    # 東と西の人口: 画面の西と東に
    nb = ramp(t, 36.6, 37.2) * (1 - ramp(t, T_ZOOM - 0.4, T_ZOOM))
    if nb > 0:
        e, w = merid_counts(lon)
        stop = ramp(t, T_SWEEP1 - 0.1, T_SWEEP1 + 0.3)
        label2(f, (300, 560), [("南北の線の西", 34, WHITE), (man(w), 52, WHITE)], nb)
        label2(f, (1660, 600), [("南北の線の東", 34, WHITE), (man(e), 52, WHITE)], nb)
        if stop > 0:
            label(f, (960, 140), "東と西が釣り合う", stop * nb, size=40)
    # 名前と経度
    nm = ramp(t, T_ANS, T_ANS + 0.4)
    name_box(f, [("人口を半分に分ける経線", nm)])
    x, _ = to_screen(cam, MERID_LON, 0)
    label(f, (x + 170, 165), "東経138.24度", ramp(t, T_DEG, T_DEG + 0.4) * (1 - bund), size=40)
    keep = 1 - ramp(t, T_BUNDLE - 0.3, T_BUNDLE)
    for tc, name, ll, off in T_CITIES:
        city(f, cam, ll, name, off, ramp(t, tc, tc + 0.3) * keep)
    label(f, (560, 800), "富士川と糸魚川のあたりの5本の線", bund, size=38)
    return f, MAP_CREDIT


def scene_fig(t):
    f = cloud_img().copy()
    c, k, ax, *_ = diag_frame()
    pm = diag_frame()[-1]
    cx, cy = to_screen(CAM_FIG, *c)
    ov, d = overlay()
    # 北の矢印 (向きの基準)
    na = ramp(t, T_NANAME, T_NANAME + 0.5)
    if na > 0:
        d.line((cx, cy, cx, cy - 300), fill=GREY + (int(230 * na),), width=4)
        d.polygon([(cx, cy - 320), (cx - 12, cy - 296), (cx + 12, cy - 296)], fill=GREY + (int(230 * na),))
        d.text((cx, cy - 345), "北", font=font(36), fill=GREY + (int(255 * na),), anchor="mm")
    # 列島の向きの軸: 北から時計回りに回る
    ra = ramp(t, T_ROT0 - 0.5, T_ROT0)
    if ra > 0:
        ang = BEARING * ramp(t, T_ROT0, T_ROT1)
        th = math.radians(ang)
        L = 520
        dx, dy = math.sin(th) * L, -math.cos(th) * L
        d.line((cx - dx, cy - dy, cx + dx, cy + dy), fill=(0, 0, 0, int(160 * ra)), width=11)
        d.line((cx - dx, cy - dy, cx + dx, cy + dy), fill=WHITE + (int(255 * ra),), width=5)
        tip = (cx + dx * 1.04, cy + dy * 1.04)
        ux, uy = dx / L, dy / L
        d.polygon([tip, (tip[0] - ux * 30 - uy * 14, tip[1] - uy * 30 + ux * 14),
                   (tip[0] - ux * 30 + uy * 14, tip[1] - uy * 30 - ux * 14)], fill=WHITE + (int(255 * ra),))
        if ang > 1:
            d.arc((cx - 160, cy - 160, cx + 160, cy + 160), -90, -90 + ang, fill=(255, 255, 255, int(255 * ra)),
                  width=4)
        da = ramp(t, T_ROT1 - 0.2, T_ROT1 + 0.3) * (1 - ramp(t, T_PERP - 0.3, T_PERP))
        if da > 0:
            text_box(d, (cx + 330, cy - 250), f"北から時計回りに{BEARING:.1f}度", size=40,
                     fill=(255, 255, 255, int(255 * da)), bg=(22, 22, 29, int(210 * da)))
        nea = ramp(t, T_NE, T_NE + 0.4)
        if nea > 0:
            text_box(d, (tip[0] + 40, tip[1] - 40), "北東", size=44, fill=(255, 255, 255, int(255 * nea)),
                     bg=(22, 22, 29, int(210 * nea)))
    f.paste(ov, (0, 0), ov)
    lab = ramp(t, T_FIG + 0.4, T_FIG + 0.9) * (1 - ramp(t, T_ROT0 - 0.5, T_ROT0))
    label(f, (620, 200), "人の住む1kmのます", lab, size=40, colour=(150, 176, 225))
    # 直角な線: 南西の端から人口を半分に分ける所まで
    pa = ramp(t, T_PERP, T_PERP + 0.4)
    if pa > 0:
        x = min(max((t - T_PSWEEP0) / (T_PSWEEP1 - T_PSWEEP0), 0), 1)
        p = lerp(-6.5, pm, 1 - (1 - x) ** 2.2)
        diag_line(f, CAM_FIG, alpha=pa, p=p, s=7.0)
        ne, sw = diag_counts(p)
        label2(f, (330, 640), [("直角な線の南西側", 32, WHITE), (man(sw), 50, WHITE)], pa)
        label2(f, (1500, 760), [("直角な線の北東側", 32, WHITE), (man(ne), 50, WHITE)], pa)
    return f, POP_CREDIT


def scene_diag(t):
    cam = cam_lerp(CAM_FIG, CAM_DIAG, ramp(t, T_DIAGMAP, T_DIAGMAP + 1.1))
    f = night(cam)
    all_lines(f, cam, width=3, alpha=0.4)
    diag_line(f, cam)
    name_box(f, [("人口を半分に分ける斜めの線", 1.0)])
    for tc, name, ll, off in T_DCITIES:
        rows = None
        if name == "富山市" and t >= T_TOYAMA:
            rows = [(name, 34, WHITE), ("斜めの線では東日本", 34, WHITE)]
            off = (150, -75)
        if name == "熱海市" and t >= T_ATAMI:
            rows = [(name, 34, WHITE), ("斜めの線では西日本", 34, WHITE)]
            off = (190, 10)
        city(f, cam, ll, name, off, ramp(t, tc, tc + 0.3), rows)
    return f, MAP_CREDIT


def scene_end(t):
    cam = cam_lerp(CAM_DIAG, CAM_END, ramp(t, T_END - 0.2, T_END + 1.4))
    f = night(cam)
    all_lines(f, cam, width=3, alpha=0.55)
    pulse = math.sin(math.pi * ramp(t, T_CHUBU, T_CHUBU + 1.4))
    meridian(f, cam, MERID_LON, width=int(5 + 3 * pulse))
    diag_line(f, cam, width=int(5 + 3 * pulse))
    name_box(f, [("人口を半分に分ける経線", 1.0), ("人口を半分に分ける斜めの線", 1.0)])
    a = ramp(t, T_END + 0.6, T_END + 1.2)
    x, _ = to_screen(cam, MERID_LON, 0)
    label(f, (x + 70, 300), "経線", a, size=34)
    nx, ny = to_screen(cam, *DIAG_ENDS[1])
    label(f, (nx - 90, ny - 40), "斜めの線", a, size=34)
    sa = ramp(t, T_SEKI, T_SEKI + 0.3)
    pin(f, cam, *SEKI, None, colour=WHITE, alpha=sa, r=8)
    sx, sy = to_screen(cam, *SEKI)
    label(f, (sx - 110, sy + 10), "関ヶ原", sa, size=36)
    return f, MAP_CREDIT


def sub_at(t):
    """line_at, but a line too long for two rows is shown in two halves (split at the comma nearest the
    middle, timed by the pause that follows that comma)."""
    for r in LN:
        if r["start"] <= t < r["start"] + r["dur"]:
            txt = r["text"]
            if len(txt) <= 76:            # common.subtitle keeps two rows up to about 76 characters
                return txt
            mid = len(txt) // 2
            cut = min((i for i, ch in enumerate(txt) if ch == "、"), key=lambda i: abs(i - mid)) + 1
            tc = SUB_SPLIT.get(round(r["start"], 2), r["start"] + r["dur"] * cut / len(txt))
            return txt[:cut] if t < tc else txt[cut:]
    return ""


SUB_SPLIT = {76.51: 83.75}     # 「…羽咋市から、」のあとの息継ぎ


SCENES = [  # (start, function); each crossfades into the next over XF seconds before its start
    (0.0, scene_sort),
    (16.4, scene_band),
    (29.2, scene_card),
    (36.1, scene_merid),
    (63.4, scene_fig),
    (81.4, scene_diag),
    (99.6, scene_end),
]
XF = 0.4


def make_frame(t: float) -> Image.Image:
    i = max(k for k, (s, _) in enumerate(SCENES) if s <= t)
    f, cred = SCENES[i][1](t)
    if i + 1 < len(SCENES) and t > SCENES[i + 1][0] - XF:
        u = ease((t - (SCENES[i + 1][0] - XF)) / XF)
        g, cred2 = SCENES[i + 1][1](t)
        f = Image.blend(f, g, u)
        if u >= 0.5:
            cred = cred2
    panel(f, ORDER)
    subtitle(f, sub_at(t))
    credit(f, cred)
    return f


if __name__ == "__main__":
    if "--stills" in sys.argv:
        print(stills(CHAP, make_frame))
    elif "--at" in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index("--at") + 1:]]
        for x in ts:
            p = Path(__file__).resolve().parent / "candidates" / f"at_{x:05.1f}.jpg"
            p.parent.mkdir(exist_ok=True)
            make_frame(x).save(p, quality=88)
            print(p)
    else:
        print(write_video(CHAP, make_frame))
