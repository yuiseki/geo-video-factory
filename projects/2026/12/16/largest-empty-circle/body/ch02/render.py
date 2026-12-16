"""Chapter 2 (日本でいちばん大きな空白). Script: ../../script.md, section "2."; rules: ../STYLE.md.

    python3 render.py              # candidates/ch02.mp4
    python3 render.py --stills 2   # out/stills.jpg

Scenes (by the narration's lines):
  0  aerial   the opening's close look at the circle pulls out to Hokkaido (renderer cut), 北海道 / 日高山脈 cards
  1  map      CellMap Hokkaido (cross-fade), 新ひだか町 card, a push to the circle, "直径 44 km"
  2  map      the circle and 大阪府 (N03) at the same scale, 約1,490 km2 / 約8割
  3  card     1 km cells -> 250 m cells: two circles on dark, 直径 44 km -> 45 km
  4  aerial   push in to 幌尻岳, "標高 2,052 m" then "幌尻岳 2,052 m"
  5  aerial   a drift south along the ridge, two cards (登山道と避難小屋が少ない / 沢登り)
  6  card     the national park card
  7  maps     four small Hokkaido maps (2005 2010 2015 2020) each with that year's own first circle
  8  map      the circle with the road (a new colour, faded near the gap so the gap is not seen)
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
from common import W, H, ease, ramp, text, blend, fade  # noqa: E402

ch = c.Chapter(2)
CIRC = c.data("rank")["japan_land_1km"][0]
LON, LAT, R1, R250 = CIRC["lon"], CIRC["lat"], CIRC["r_land_1km"], CIRC["r_land_250m"]
PEAK = (142.6827, 42.7200)                      # 幌尻岳 (OSM node 1366603199, wikidata Q3091748)
ROAD_COL = (90, 225, 170)                       # new meaning: the road (not red, not yellow, not the chart blue)
CH = HERE                                       # chapter dir (aerial cuts are cached under CH/out, CH/shots)

A = lambda i, k=None: ch.at(i, k)               # noqa: E731

# ---------------------------------------------------------------- aerial cuts
CIRCLE_OV = [{"type": "line", "coords": c.circle_coords(LON, LAT, R1), "color": "#ff2b2b", "width": 12}]
T0 = 0.0
T_A1 = 9.5
T_A2a, T_A2b = A(4, "エンノ") - 0.4, A(5, "ヒダカ") - 0.2
T_A2e = A(6, "ニセン") - 0.1
CAM_END0 = c.cam([142.735, 42.575], 10.15, 54, 338)         # where the opening's cut ended


def aerials():
    f1 = c.aerial(CH, "pullout", T_A1, CAM_END0, c.cam([142.95, 43.45], 6.55, 8, 0), CIRCLE_OV)
    peak_cam = c.cam(PEAK, 12.3, 62, 205)
    # the peak's ring is drawn by the renderer itself, so it sits on the real peak (projected with the terrain)
    def ring(draw):
        o = {"type": "line", "coords": c.circle_coords(PEAK[0], PEAK[1], 0.45), "color": "#ffe228", "width": 9}
        if draw:
            o["draw"] = draw
        return o
    t_name = (A(4, "ポロシリダケガ") - T_A2a) / (T_A2b - T_A2a)
    f2a = c.aerial(CH, "peak", T_A2b - T_A2a, c.cam([142.70, 42.62], 9.7, 50, 20), peak_cam,
                   CIRCLE_OV + [ring([t_name, min(0.98, t_name + 0.1)])])
    f2b = c.aerial(CH, "ridge", T_A2e - T_A2b, peak_cam, c.cam([142.665, 42.60], 11.5, 60, 188),
                   CIRCLE_OV + [ring(None)])
    return f1, f2a, f2b


# ---------------------------------------------------------------- maps (cached)
_cache: dict = {}
CM = None


def cmap():
    global CM
    if CM is None:
        CM = c.CellMap()
    return CM


def mapview(view):
    k = tuple(round(v, 3) for v in view)
    if k not in _cache:
        if len(_cache) > 6:
            _cache.pop(next(iter(_cache)))
        _cache[k] = cmap().view(*view)
    return _cache[k]


def view_with_circle_at(px_x, px_y, ppd):
    """A view whose centre puts the circle's centre at pixel (px_x, px_y)."""
    k = math.cos(math.radians(LAT))
    return (LON - (px_x - W / 2) / (ppd * k), LAT + (px_y - H / 2) / ppd, ppd)


HOKK = c.HOKKAIDO
V2 = view_with_circle_at(940, 560, 600.0)
T_ZOOM0, T_ZOOM1 = A(1, "ヤマノ"), A(1) + 8.2

PAST = c.data("past_years")
YEARS = ["2005", "2010", "2015", "2020"]
TILE_VIEW = (142.6, 43.4, 92.0)
TW, TH = 440, 392


def tile_times():
    ps = [(k, ch.lines[7]["start"] + t) for k, t in ch.phrases[7]]
    nen = [t for k, t in ps if k in ("ニセン", "ニセンジュウ", "ニセンニ")]
    return nen                                  # 2005, 2010, 2015, 2020 in the order they are said


def tiles_bg():
    if "tiles" not in _cache:
        full = cmap().view(*TILE_VIEW)
        cx, cy = W // 2, H // 2
        _cache["tiles"] = full.crop((cx - TW // 2, cy - TH // 2, cx + TW // 2, cy + TH // 2))
    return _cache["tiles"]


# ---------------------------------------------------------------- road
def road_segments():
    """(lon, lat, alpha) polylines of the road inside the circle, faded within 9 km of the two ends of the gap so the
    gap itself is never seen (chapter 9 shows it)."""
    r = c.data("road")
    ends = [r["gap"]["shizunai_end"], r["gap"]["nakasatsunai_end"]]
    out = []
    for ln in r["lines"]:
        co = ln["coords"]
        for p, q in zip(co[:-1], co[1:]):
            m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
            dc = math.hypot((m[0] - LON) * 111.32 * math.cos(math.radians(LAT)), (m[1] - LAT) * 110.95)
            if dc > R1:
                continue
            dg = min(math.hypot((m[0] - e[0]) * 111.32 * math.cos(math.radians(LAT)), (m[1] - e[1]) * 110.95)
                     for e in ends)
            a = min(1.0, max(0.0, (dg - 1.5) / 4.0))
            if a > 0.02:
                out.append((p, q, a, dg))
    return out


ROAD = None


# ---------------------------------------------------------------- pieces
def layer():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im, "RGBA")


def scene_dark():
    return c.canvas()[0]


def card_at(d, x, y, title, t, a, col=c.WHITE, size=52):
    al = ramp(t, a, 0.3)
    if al > 0.01:
        c.card(d, x, y, title, alpha=al, title_col=col, size=size)


def osaka_rings(view, ox, oy):
    """大阪府's outline at the view's scale, its bounding-box centre moved to pixel (ox, oy)."""
    rings = c.pref_outline(27)
    pts = [[c.CellMap.px(view, lon, lat) for lon, lat in r] for r in rings]
    allp = [p for r in pts for p in r]
    x0, x1 = min(p[0] for p in allp), max(p[0] for p in allp)
    y0, y1 = min(p[1] for p in allp), max(p[1] for p in allp)
    dx, dy = ox - (x0 + x1) / 2, oy - (y0 + y1) / 2
    return [[(x + dx, y + dy) for x, y in r] for r in pts], (x0 + dx, y0 + dy, x1 + dx, y1 + dy)


def draw_circle_label(d, view, r_km, t, a, label):
    al = ramp(t, a, 0.3)
    return c.CellMap.circle(d, view, LON, LAT, r_km, alpha=1.0, label=label if al > 0.01 else None)


# ---------------------------------------------------------------- the frames
def build():
    f1, f2a, f2b = aerials()
    ts = tile_times()
    osaka_view = V2
    orings, obox = osaka_rings(osaka_view, 1560, 600)
    road = road_segments()
    return dict(f1=f1, f2a=f2a, f2b=f2b, ts=ts, orings=orings, obox=obox, road=road)


HOK = HOKK


def frame_factory():
    S = build()
    t_l1, t_l2, t_l3, t_l4, t_l5, t_l6, t_l7, t_l8 = [ch.at(i) for i in range(1, 9)]
    tag_on = True

    def frame(t):
        credit = c.credits(c.CREDIT_MAP)
        L, d = layer()
        # ---------------- 0: aerial pull-out, then cross-fade to the map
        if t < t_l1 + 0.4:
            im = c.aerial_frame(S["f1"], 0.0, t)
            if t > t_l1 - 0.9:
                u = (t - (t_l1 - 0.9)) / 1.3
                im = blend(im, mapview(HOK), u)
                if u > 0.5:
                    credit = c.credits(c.CREDIT_CENSUS, c.CREDIT_LAND, c.CREDIT_MAP)
            card_at(d, 72, 330, "北海道", t, A(0, "ホッカイドオノ"))
            card_at(d, 72, 440, "日高山脈", t, A(0, "ヒダカ"))
        # ---------------- 1: Hokkaido, push to the circle
        elif t < t_l2 - 0.3:
            u = (t - T_ZOOM0) / (T_ZOOM1 - T_ZOOM0)
            if u <= 0:
                view = HOK
                im = mapview(HOK)
            else:
                view = c.lerp_view(HOK, V2, u)
                im = cmap().view(*view) if u < 1 else mapview(V2)
            credit = c.credits(c.CREDIT_CENSUS, c.CREDIT_LAND)
            lab = "直径 44 km" if t > A(1, "チョッケエワ") else None
            c.CellMap.circle(d, view, LON, LAT, R1, label=lab)
            card_at(d, 72, 330, "北海道", t, 0)
            card_at(d, 72, 440, "日高山脈", t, 0)
            card_at(d, 72, 550, "新ひだか町", t, A(1, "シンヒダカチョオ"))
        # ---------------- 2: the circle and Osaka
        elif t < t_l3 - 0.2:
            im = mapview(V2)
            credit = c.credits(c.CREDIT_CENSUS, c.CREDIT_LAND, c.CREDIT_N03)
            c.CellMap.circle(d, V2, LON, LAT, R1, label="直径 44 km")
            if t > A(2, "オオサカフノ") - 0.1:
                al = ramp(t, A(2, "オオサカフノ"), 0.4)
                for r in S["orings"]:
                    d.polygon(r, fill=c.YELLOW + (int(70 * al),))
                    d.line(r + [r[0]], fill=(0, 0, 0, int(210 * al)), width=11, joint="curve")
                    d.line(r + [r[0]], fill=c.YELLOW + (int(255 * al),), width=6, joint="curve")
                x0, y0, x1, y1 = S["obox"]
                text(d, ((x0 + x1) / 2, y0 - 22), "大阪府", 56, fill=c.YELLOW, anchor="ms", alpha=al, stroke=6)
            card_at(d, 72, 330, "円の面積 約 1,490 km²", t, A(2, "セン"), size=48)
            card_at(d, 72, 450, "大阪府の約8割", t, A(2, "ハチワリノ"), col=c.YELLOW, size=64)
        # ---------------- 3: 1 km cells and 250 m cells on dark
        elif t < t_l4 - 0.2:
            im = scene_dark()
            credit = c.credits(c.CREDIT_CENSUS, c.CREDIT_LAND)
            sc = 14.5                                     # px per km: the 250 m circle (r 22.6 km) is 328 px
            cx, cy = 500, 470
            a_new = ramp(t, A(3, "ハカリナオシテモ"), 0.5)
            for rr, al, wd in ((R1, 1.0, 8), (R250, a_new, 8)):
                if al > 0.01:
                    rpx = rr * sc
                    d.ellipse((cx - rpx, cy - rpx, cx + rpx, cy + rpx), outline=(0, 0, 0, int(210 * al)), width=wd + 5)
                    d.ellipse((cx - rpx, cy - rpx, cx + rpx, cy + rpx), outline=c.RED + (int(255 * al),), width=wd)
            # the 1 km circle stays as a thin pale ring once the 250 m one is drawn
            if a_new > 0.01:
                rpx = R1 * sc
                d.ellipse((cx - rpx, cy - rpx, cx + rpx, cy + rpx), outline=c.PALE + (int(200 * a_new),), width=2)
            x = 960
            # rows: 1 km, then 250 m
            text(d, (x, 250), "1 km 四方のマス", 56, alpha=1.0)
            text(d, (x, 340), "直径 44 km", 100, fill=c.WHITE, alpha=1.0)
            al2 = ramp(t, A(3, "ハカリナオシテモ"), 0.4)
            text(d, (x, 520), "250 m 四方のマス", 56, alpha=al2)
            text(d, (x, 610), "直径 45 km", 100, fill=c.WHITE, alpha=ramp(t, A(3, "チョッケエワ"), 0.4))
            al3 = ramp(t, A(3, "イチイワ"), 0.4)
            text(d, (x, 760), "1位は変わらず", 64, fill=c.YELLOW, alpha=al3)
        # ---------------- 4, 5: aerial
        elif t < T_A2e:
            if t < T_A2b:
                im = c.aerial_frame(S["f2a"], T_A2a, t) if t >= T_A2a else c.aerial_frame(S["f2a"], T_A2a, T_A2a)
                if t < T_A2a + 0.5 and t >= T_A2a - 0.0:
                    pass
            else:
                im = c.aerial_frame(S["f2b"], T_A2b, t)
            if t < T_A2a + 0.0:
                im = c.aerial_frame(S["f2a"], T_A2a, T_A2a)
            if t < T_A2a + 0.6:
                prev = mapview(V2)
                im = blend(prev, im, (t - (T_A2a - 0.1)) / 0.7)
            credit = c.credits(c.CREDIT_MAP)
            tp = A(4, "ポロシリダケガ")
            if t < tp:
                card_at(d, 72, 330, "標高 2,052 m", t, A(4, "ヒョオコオ"))
            else:
                card_at(d, 72, 330, "幌尻岳 2,052 m", t, tp - 0.01)
            card_at(d, 72, 560, "登山道と避難小屋が少ない", t, A(5, "トザンドオヤ"), size=48)
            card_at(d, 72, 680, "多くは沢登り", t, A(5, "サワオ"), size=48)
        # ---------------- 6: national park card
        elif t < t_l7 - 0.2:
            im = scene_dark()
            credit = c.credits("国立公園: 環境省")
            text(d, (W / 2, 250), "2024年6月25日 指定", 64, fill=c.PALE, anchor="mm", alpha=ramp(t, A(6, "ニセン"), 0.4))
            al = ramp(t, A(6, "ヒダカ"), 0.4)
            text(d, (W / 2, 420), "日高山脈襟裳十勝国立公園", 104, anchor="mm", alpha=al)
            al = ramp(t, A(6, "ワガクニサイダイノ"), 0.45)
            text(d, (W / 2, 640), "我が国最大の国立公園", 88, fill=c.YELLOW, anchor="mm", alpha=al)
            text(d, (W / 2, 745), "(環境省)", 44, fill=c.PALE, anchor="mm", alpha=al)
        # ---------------- 7: four years
        elif t < t_l8 - 0.2:
            im = scene_dark()
            credit = c.credits(c.CREDIT_CENSUS_PAST, c.CREDIT_LAND)
            bg = tiles_bg()
            gap = 40
            x0 = (W - (4 * TW + 3 * gap)) // 2
            y0 = 210
            for k, y in enumerate(YEARS):
                tk = S["ts"][k]
                al = ramp(t, tk - 0.05, 0.4)
                x = x0 + k * (TW + gap)
                if al > 0.01:
                    tile = fade(bg, al)
                    L.alpha_composite(tile, (x, y0))
                    b = PAST[y]["best"]
                    px, py = c.CellMap.px(TILE_VIEW, b["lon"], b["lat"])
                    px += x - (W // 2 - TW // 2)
                    py += y0 - (H // 2 - TH // 2)
                    rpx = b["r"] / 110.95 * TILE_VIEW[2]
                    for wd, col in ((8, (0, 0, 0, int(220 * al))), (5, c.RED + (int(255 * al),))):
                        d.ellipse((px - rpx - wd / 4, py - rpx - wd / 4, px + rpx + wd / 4, py + rpx + wd / 4), outline=col, width=wd // 2 + 1)
                    text(d, (x + TW / 2, y0 - 22), f"{y}年", 64, anchor="ms", alpha=al)
                    text(d, (x + TW / 2, y0 + TH + 62), f"直径 {c.diameter(b['r'])} km", 52, anchor="ms", alpha=al)
                    d.rectangle((x, y0, x + TW, y0 + TH), outline=(150, 166, 200, int(255 * al)), width=2)
            al = ramp(t, A(7, "イチイワ"), 0.4)
            text(d, (W / 2, 800), "1位は、どの年も日高山脈", 72, fill=c.YELLOW, anchor="mm", alpha=al)
        # ---------------- 8: the road teaser
        else:
            im = mapview(V3())
            credit = c.credits(c.CREDIT_CENSUS, c.CREDIT_LAND, c.CREDIT_OSM)
            v = V3()
            c.CellMap.circle(d, v, LON, LAT, R1, label="直径 44 km")
            u = ramp(t, A(8, "ミチガ"), 1.6)
            for p, q, a, dg in S["road"]:
                aa = a * u
                if aa < 0.02:
                    continue
                P = c.CellMap.px(v, *p)
                Q = c.CellMap.px(v, *q)
                d.line([P, Q], fill=ROAD_COL + (int(255 * aa),), width=9)
            lg = ramp(t, A(8, "イッポンノ"), 0.4)
            c.legend(d, 72, 330, alpha=lg)
            yy = 330 + 2 * 62
            if lg > 0.01:
                d.line((72, yy + 19, 72 + 38, yy + 19), fill=ROAD_COL + (int(255 * lg),), width=8)
                text(d, (132, yy), "道 (北海道道111号)", 36, alpha=lg, stroke=4)
        # ---------------- furniture
        if im.mode != "RGBA":
            im = im.convert("RGBA")
        im = im.copy()                              # never draw on a cached background
        im.alpha_composite(L)
        L2, d2 = layer()
        c.tag(d2)
        im.alpha_composite(L2)
        d3 = ImageDraw.Draw(im, "RGBA")
        c.subtitles(d3, t, ch)
        c.credit_bar(d3, credit)
        return im

    return frame


def V3():
    return view_with_circle_at(1000, 470, 1000.0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", type=float)
    a = ap.parse_args()
    frame = frame_factory()
    if a.stills:
        print(c.contact_sheet(frame, ch, HERE / "out" / "stills.jpg", a.stills))
    else:
        print(c.render(frame, ch, HERE / "candidates" / "ch02.mp4"))


if __name__ == "__main__":
    main()
