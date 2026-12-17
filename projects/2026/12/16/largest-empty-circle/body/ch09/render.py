"""Chapter 9 (異変の理由, the closing). Script: ../../script.md, section "9."; rules: ../STYLE.md.

    python3 render.py              # candidates/ch09.mp4
    python3 render.py --stills 2   # out/stills.jpg

Scenes (by the narration's lines):
  open  line 0       the opening's first picture (aerial, the Hidaka circle), the series' tag, 0 people, 直径 44 km
  map   lines 1-2    the CellMap zoomed to the circle and the road: the road is drawn (green, a new colour, legend row)
                     from 静内 to 中札内, then the gap between the two ends (yellow dashes, "つながらなかった 21.3 km"),
                     the cards 1984 / 2003
  aer   line 3       a new aerial cut over the gap: the road (green), the gap (yellow dashes), the circle (red); the seal
  sub   line 4       the subscribe card on the dimmed map
  com   line 5       the comment call, one large card
"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(next(p for p in HERE.parents if (p / "packages" / "pipeline").is_dir()) / ".agents/skills/geo-video-thumbnail/assets"))
import common as c  # noqa: E402
from common import W, H, ease, ramp, text, fade  # noqa: E402
from ihen_stamp import stamp  # noqa: E402

ch = c.Chapter(9)
A = ch.at
CIRC = c.data("rank")["japan_land_1km"][0]
LON, LAT, R1 = CIRC["lon"], CIRC["lat"], CIRC["r_km"] if "r_km" in CIRC else CIRC["r_land_1km"]
ROAD = c.data("road")
SZ, NK = ROAD["gap"]["shizunai_end"], ROAD["gap"]["nakasatsunai_end"]
ROAD_COL = (90, 225, 170)             # the road that was built (same as chapter 2): not red, not yellow
EDGE = (22, 22, 29)
FADE = 0.4
CREDIT_MLIT = "道の経緯: 国土交通省 北海道開発局「主要道道 静内中札内線」平成15年度再評価"

T_MAP = A(1, "コノ") - 0.3
T_AER = A(3) - 0.3
T_SUB = A(4) - 0.25
T_COM = A(5) - 0.25

# ---------------------------------------------------------------- the map view: the circle and the whole road
PPD = 1700.0
K = math.cos(math.radians(LAT))
VIEW = (142.77 - 250 / (PPD * K), 42.59 - 70 / PPD, PPD)       # road+circle centre at (1210, 470)
px = lambda lon, lat: c.CellMap.px(VIEW, lon, lat)             # noqa: E731
_cache: dict = {}


def base_map():
    if "m" not in _cache:
        _cache["m"] = c.CellMap().view(*VIEW).convert("RGB")
    return _cache["m"]


def road_layer():
    """The built road (all OSM ways of the route) on a transparent layer: black edge, then green."""
    if "r" not in _cache:
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        for ln in ROAD["lines"]:
            pts = [px(*p) for p in ln["coords"]]
            d.line(pts, fill=EDGE + (255,), width=15, joint="curve")
        for ln in ROAD["lines"]:
            pts = [px(*p) for p in ln["coords"]]
            d.line(pts, fill=ROAD_COL + (255,), width=8, joint="curve")
        _cache["r"] = lay
    return _cache["r"]


def road_x_range():
    xs = [px(*p)[0] for ln in ROAD["lines"] for p in ln["coords"]]
    return min(xs), max(xs)


def dashes(a, b, dash_km=0.55, gap_km=0.4):
    """Straight dashes between two lon/lat points: a list of ((lon, lat), (lon, lat))."""
    L = math.hypot((b[0] - a[0]) * 111.32 * K, (b[1] - a[1]) * 110.95)
    n = int(L / (dash_km + gap_km))
    out = []
    for i in range(n + 1):
        u0 = i * (dash_km + gap_km) / L
        u1 = min(1.0, u0 + dash_km / L)
        if u0 >= 1:
            break
        out.append(((a[0] + (b[0] - a[0]) * u0, a[1] + (b[1] - a[1]) * u0),
                    (a[0] + (b[0] - a[0]) * u1, a[1] + (b[1] - a[1]) * u1)))
    return out


GAP_DASHES = dashes(SZ, NK)


def circle_outline(d, alpha=1.0, label=True):
    return c.CellMap.circle(d, VIEW, LON, LAT, R1, alpha=alpha, label="直径 44 km" if label else None)


def draw_gap(im, d, u, ends=1.0):
    """The gap as yellow dashes (black edge), drawn from the 静内 end to the 中札内 end as u goes 0..1."""
    n = len(GAP_DASHES)
    for i, (p, q) in enumerate(GAP_DASHES):
        if i / n > u:
            break
        P, Q = px(*p), px(*q)
        d.line([P, Q], fill=EDGE + (255,), width=17)
    for i, (p, q) in enumerate(GAP_DASHES):
        if i / n > u:
            break
        d.line([px(*p), px(*q)], fill=c.YELLOW + (255,), width=10)
    if ends > 0:
        for e in (SZ, NK):
            x, y = px(*e)
            r = 20 * (1 + 0.5 * (1 - ease(ends)))
            d.ellipse((x - r, y - r, x + r, y + r), outline=EDGE + (255,), width=10)
            d.ellipse((x - r, y - r, x + r, y + r), outline=c.YELLOW + (255,), width=5)


def legend_card(d, rows, w=700):
    d.rounded_rectangle((48, 276, 48 + w, 276 + 62 * rows + 24), 16, fill=(22, 22, 29, 225), outline=(150, 166, 200, 255), width=2)


def legend_rows(d, t):
    """The opening's legend (two rows), then the road rows, each when the narration reaches it."""
    a = ramp(t, A(1, "ホッカイドオドオ"), 0.4)
    g = ramp(t, A(2, "ヤマノ"), 0.4)
    legend_card(d, 2 + a + g)
    c.legend(d, 72, 300)
    if a > 0.01:
        y = 300 + 2 * 62
        d.line((72, y + 19, 110, y + 19), fill=EDGE + (int(255 * a),), width=14)
        d.line((72, y + 19, 110, y + 19), fill=ROAD_COL + (int(255 * a),), width=8)
        text(d, (132, y), "道道111号 (できた区間)", 36, alpha=a, stroke=4)
    g = ramp(t, A(2, "ヤマノ"), 0.4)
    if g > 0.01:
        y = 300 + 3 * 62
        for x0 in (72, 94):
            d.line((x0, y + 19, x0 + 16, y + 19), fill=EDGE + (int(255 * g),), width=14)
            d.line((x0, y + 19, x0 + 16, y + 19), fill=c.YELLOW + (int(255 * g),), width=8)
        text(d, (132, y), "道道111号 (つながらなかった区間)", 36, alpha=g, stroke=4)


def tag_on(im):
    d = ImageDraw.Draw(im, "RGBA")
    c.tag(d)


# ---------------------------------------------------------------- scene: open (the opening's first picture)
HID = c.opening_cut("hidaka")


def s_open(t):
    im = c.aerial_frame(HID, 0.0, min(t, 8.0)).convert("RGB")
    d = ImageDraw.Draw(im, "RGBA")
    c.zero_people(d)
    a = ramp(t, A(0, "ヨンキロメエトルノ"), 0.35)
    if a > 0.01:
        text(d, (960, 205), "直径 44 km", 64, anchor="mm", alpha=a, stroke=7)
    b = ramp(t, A(0, "ヒダカ"), 0.4)
    if b > 0.01:
        text(d, (960, 840), "北海道 日高山脈", 76, anchor="mm", alpha=b, stroke=8)
    return im, c.credits(c.CREDIT_MAP, c.CREDIT_CENSUS)


# ---------------------------------------------------------------- scene: map (the road and the gap, 1984, 2003)
def map_state(t, cards=True, bare=False):
    im = base_map().copy()
    d = ImageDraw.Draw(im, "RGBA")
    circle_outline(d, label=not bare)
    # the road is drawn from 静内 (west) to 中札内 (east)
    x0, x1 = road_x_range()
    t0, t1 = A(1, "ミチワ"), A(1, "ナカサツナイセンデス") + 0.9
    xs = x0 + (x1 - x0 + 4) * ease((t - t0) / (t1 - t0))
    if t > t0:
        lay = road_layer()
        if xs < x1:
            lay = lay.copy()
            lay.paste((0, 0, 0, 0), (int(xs), 0, W, H))
        im.paste(lay, (0, 0), lay)
        d = ImageDraw.Draw(im, "RGBA")
    # names on their words
    for name, kana, p, off in (("静内", "シズナイ", (142.446733, 42.38511), (-12, 34)),
                               ("中札内", "ナカサツナイセンデス", (143.091779, 42.636061), (-30, -52))):
        a = ramp(t, A(1, kana), 0.35)
        if a > 0.01 and not bare:
            x, y = px(*p)
            text(d, (x + off[0], y + off[1]), name, 52, anchor="mm", alpha=a, stroke=6)
    # the gap, pointed at: dashes drawn on 山のまん中, the label on 21.3 km
    tg = A(2, "ヤマノ")
    if t > tg:
        draw_gap(im, d, ease((t - tg) / 1.6), ends=ease((t - tg) / 0.5))
    a = ramp(t, A(2, "ニジュウ"), 0.4)
    if a > 0.01 and not bare:
        mx, my = px((SZ[0] + NK[0]) / 2, (SZ[1] + NK[1]) / 2)
        sc = c.pop(t, A(2, "ニジュウ"), 0.35)
        d.line((mx + 16, my + 8, mx + 120, my + 120), fill=c.YELLOW + (int(255 * a),), width=4)
        text(d, (mx + 110, my + 150), "つながらなかった", int(48 * sc), fill=c.YELLOW, anchor="lm", alpha=a, stroke=6)
        text(d, (mx + 110, my + 215), "21.3 km", int(88 * sc), fill=c.YELLOW, anchor="lm", alpha=a, stroke=8)
    if not bare:
        legend_rows(d, t)
    if cards and not bare:
        a1 = ramp(t, A(2, "セン"), 0.4) * (1 - ramp(t, A(2, "ニセン") - 0.3, 0.25))
        if a1 > 0.01:
            c.card(d, 72, 620, "1984年 工事着手", "山を越える区間 (昭和59年度)", alpha=a1)
        a2 = ramp(t, A(2, "ニセン"), 0.4)
        if a2 > 0.01:
            c.card(d, 72, 620, "2003年 国の事業を中止", "北海道は「当分、新規の改築工事は行わない」と判断", alpha=a2)
    return im


def s_map(t):
    return map_state(t), c.credits(c.CREDIT_CENSUS, c.CREDIT_LAND, c.CREDIT_OSM, CREDIT_MLIT)


# ---------------------------------------------------------------- scene: aerial over the gap (line 3)
def aerial_overlays():
    ov = []
    cl = {"type": "line", "coords": c.circle_coords(LON, LAT, R1), "color": "#ff2b2b", "width": 14}
    ov.append(cl)
    for ln in ROAD["lines"]:
        ov.append({"type": "line", "coords": ln["coords"], "color": "#16161d", "width": 20})
    for ln in ROAD["lines"]:
        ov.append({"type": "line", "coords": ln["coords"], "color": "#5ae1aa", "width": 11})
    for p, q in GAP_DASHES:
        ov.append({"type": "line", "coords": [list(p), list(q)], "color": "#16161d", "width": 22})
    for p, q in GAP_DASHES:
        ov.append({"type": "line", "coords": [list(p), list(q)], "color": "#ffee54", "width": 13})
    return ov


_aer = {}
DUR_AER = T_SUB - T_AER + 0.5
SEAL = stamp("hanko", size=250, angle=-9)


def aer_frames():
    if "f" not in _aer:
        _aer["f"] = c.aerial(HERE, "gap", DUR_AER, c.cam([142.79, 42.52], 9.8, 52, 352),
                             c.cam([142.79, 42.57], 10.3, 56, 8), aerial_overlays(), exaggeration=1.6)
    return _aer["f"]


def s_aer(t):
    im = c.aerial_frame(aer_frames(), T_AER, t).convert("RGB")
    d = ImageDraw.Draw(im, "RGBA")
    a = ramp(t, T_AER + 0.1, 0.4)
    legend_card(d, 3, 720)
    y = 300
    d.line((72, y + 19, 110, y + 19), fill=EDGE + (int(255 * a),), width=14)
    d.line((72, y + 19, 110, y + 19), fill=ROAD_COL + (int(255 * a),), width=8)
    text(d, (132, y), "道道111号 (できた区間)", 36, alpha=a, stroke=4)
    y += 62
    for x0 in (72, 94):
        d.line((x0, y + 19, x0 + 16, y + 19), fill=EDGE + (int(255 * a),), width=14)
        d.line((x0, y + 19, x0 + 16, y + 19), fill=c.YELLOW + (int(255 * a),), width=8)
    text(d, (132, y), "つながらなかった 21.3 km", 36, fill=c.YELLOW, alpha=a, stroke=4)
    y += 62
    d.line((72, y + 19, 110, y + 19), fill=EDGE + (int(255 * a),), width=14)
    d.line((72, y + 19, 110, y + 19), fill=c.RED + (int(255 * a),), width=8)
    text(d, (132, y), "誰も住んでいない円 (直径 44 km)", 36, alpha=a, stroke=4)
    ti = A(3, "イヘンノ")
    s = ramp(t, ti, 0.12) * (1 - ramp(t, T_SUB - 0.1, 0.35))
    if s > 0.01:
        sc = 1 + 0.5 * (1 - ease((t - ti) / 0.25)) if t - ti < 0.25 else 1.0
        sz = int(SEAL.width * sc)
        seal = SEAL.resize((sz, round(sz * SEAL.height / SEAL.width)), Image.LANCZOS)
        seal.putalpha(seal.getchannel("A").point(lambda v: int(v * s)))
        im.paste(seal, (1450 - (sz - SEAL.width) // 2, 400), seal)
    return im, c.credits(c.CREDIT_MAP, c.CREDIT_OSM, CREDIT_MLIT)


# ---------------------------------------------------------------- scenes: the cards on the dimmed map
def dim_map():
    if "dim" not in _cache:
        im = map_state(1e9, bare=True)
        d = ImageDraw.Draw(im, "RGBA")
        _cache["dim"] = Image.alpha_composite(im.convert("RGBA"), Image.new("RGBA", (W, H), c.DARK + (185,))).convert("RGB")
    return _cache["dim"]


def bigcard(d, box, a):
    d.rounded_rectangle(box, 26, fill=(22, 22, 29, int(232 * a)), outline=(150, 166, 200, int(255 * a)), width=3)


def s_sub(t):
    im = dim_map().copy()
    d = ImageDraw.Draw(im, "RGBA")
    t0, t_like = A(4), A(4, "コオヒョオカオ")
    a = ramp(t, t0 + 0.1, 0.35)
    bigcard(d, (240, 220, 1680, 560), a)
    text(d, (960, 340), "面白いと思ったら", 56, fill=c.PALE, anchor="ms", alpha=a)
    text(d, (900, 480), "チャンネル登録", 88, anchor="rs", alpha=a)
    b = ramp(t, t_like, 0.35)
    text(d, (960, 480), "・", 88, fill=c.PALE, anchor="ms", alpha=a * b)
    text(d, (1020, 480), "高評価", int(88 * c.pop(t, t_like, 0.35)), anchor="ls", alpha=a * b)
    return im, c.credits(c.CREDIT_CENSUS, c.CREDIT_LAND, c.CREDIT_OSM)


def s_com(t):
    im = dim_map().copy()
    d = ImageDraw.Draw(im, "RGBA")
    a = ramp(t, T_COM + 0.1, 0.4)
    bigcard(d, (160, 250, 1760, 740), a)
    text(d, (960, 430), "あなたの街の異変を", 104, anchor="ms", alpha=a)
    tc = A(5, "コメントデ")
    text(d, (960, 630), "コメントで教えてください", int(116 * c.pop(t, tc, 0.35)), anchor="ms", alpha=a)
    return im, c.credits(c.CREDIT_CENSUS, c.CREDIT_LAND, c.CREDIT_OSM)


SCENES = [(0.0, s_open), (T_MAP, s_map), (T_AER, s_aer), (T_SUB, s_sub), (T_COM, s_com)]


def frame(t):
    k = max(i for i, (s, _) in enumerate(SCENES) if t >= s)
    im, cr = SCENES[k][1](t)
    s0 = SCENES[k][0]
    if k > 0 and t - s0 < FADE:
        prev, pcr = SCENES[k - 1][1](t)
        u = (t - s0) / FADE
        im = Image.blend(prev.convert("RGB"), im.convert("RGB"), ease(u))
        cr = cr if u > 0.5 else pcr
    if t < 0.4:
        im = Image.blend(Image.new("RGB", (W, H)), im.convert("RGB"), ease(t / 0.4))
    im = im.convert("RGB")
    d = ImageDraw.Draw(im, "RGBA")
    c.tag(d)
    c.subtitles(d, t, ch)
    c.credit_bar(d, cr)
    return im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", type=float)
    ap.add_argument("--at", type=float, nargs="*")
    a = ap.parse_args()
    print("scenes", [(round(s, 2), f.__name__) for s, f in SCENES], "total", round(ch.total, 2))
    if a.at:
        for t in a.at:
            frame(t).save(HERE / "out" / f"at_{t:05.1f}.png")
    elif a.stills:
        print(c.contact_sheet(frame, ch, HERE / "out" / "stills.jpg", a.stills))
    else:
        print(c.render(frame, ch, HERE / "candidates" / "ch09.mp4"))


if __name__ == "__main__":
    main()
