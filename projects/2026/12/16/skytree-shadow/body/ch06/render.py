"""Chapter 6 of the body (../../script.md, ## 6.): the evening's shadow, and its tip leaving the ground.
Rules: ../STYLE.md. Shared parts: ../common.py (read only).

usage (from this folder, under the caps in STYLE.md):
  python render.py              -> candidates/ch06.mp4
  python render.py --stills 2   -> out/stills.jpg (one frame every 2 s)

Scenes:
  city    0 .. T_MAP       3D evening (city("evening")), from the south-west past the tower to the north-east,
                           clock 15:20 -> 15:58. A white tag on the tower's shadow streak, 葛飾区 beyond the 荒川.
  map     T_MAP .. T_SEC   the Kanto photo: the geometric tip (white dashes, red dot) runs north-east 16:00 -> 16:24:54,
                           the places are named as the narration names them, 80 km to the edge of 行方市, then the dashes
                           past the edge lift and fade (the tip leaves the ground), a red ring and "？" on the last point.
  section T_SEC .. T_END   a small cross-section: round ground (heights exaggerated), the horizon 0.75 degrees below
                           level from the top; the sun sinks from 1.0 to 0.6 degrees, the ray's ground point slides out
                           to the horizon and is gone; the ray flies into the sky.
  both    T_END .. end     the Kanto photo, wide: the morning's line (65 km, stops on the ridge in ときがわ町) and the
                           evening's line (80 km, then into the sky) at the same time.
"""
import argparse
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import common as C  # noqa: E402

ch = C.Chapter(6)
W, H = C.W, C.H
K = C.kanto()
CITY = C.city("evening")

# ---------------------------------------------------------------- times (phrase heads of the narration)
T_MAP = ch.at(2) - 0.3                     # 16:00, the map
T_KATSU = ch.at(1, "カツシカクニ")
T_EDO, T_EDO_X = ch.at(2, "エドガワオ"), ch.at(2, "コエテ")
T_MATSU, T_ICHI = ch.at(2, "マツドシ"), ch.at(2, "イチカワシエ")
T_KITA, T_MOTO = ch.at(3, "コクブンエキオ"), ch.at(3, "モトヤマエキオ")
T_OUT = ch.at(4) + 0.05                    # zoom out
T_KASHI, T_ABIKO = ch.at(4, "カシワシ"), ch.at(4, "アビコシオ")
T_TONE, T_IBA = ch.at(4, "トネガワオ"), ch.at(4, "イバラキケンエ")
T_425, T_80, T_NAME = ch.at(5, "ゴフン"), ch.at(5, "ハチジュッキロサキ"), ch.at(5, "ナメガタ")
T_SOON, T_GONE, T_VANISH = ch.at(6, "スグゴ"), ch.at(6, "ジメンカラ"), ch.at(6, "キエテ")
T_SEC = ch.at(7, "タカサガ") + 0.25        # the map holds still a little past the line's end, then the section
T_HOR = ch.at(7, "チヘエセンノ")
T_LOW = ch.at(7, "ヒククナルト")
T_NOGROUND, T_SKY = ch.at(7, "トドカズニ"), ch.at(7, "ソラエ")
T_END = ch.at(8) - 0.15                    # the last map
T_AM, T_AM_HIT = ch.at(8, "アサノ"), ch.at(8, "ヤマガ")
T_PM, T_PM_NE = ch.at(8, "ユウガタノ"), ch.at(8, "ホクトオニワ")

EDGE = C.PLACES["行方市の端"]                 # the last point the tip touches: 16:24:54, 79.7 km (path_and_area tip_last)
EDGE_LL = (EDGE["lon"], EDGE["lat"])
EDGE_MIN = EDGE["jst_min"]                 # 984.9
EDGE_BEARING = C.PATH_AREA["tip_last"][1]  # 60.4 degrees
RIDGE = C.PLACES["ときがわ町の尾根"]
RIDGE_LL = (RIDGE["lon"], RIDGE["lat"])


def _mid(a, b):
    return ((C.PLACES[a]["lon"] + C.PLACES[b]["lon"]) / 2, (C.PLACES[a]["lat"] + C.PLACES[b]["lat"]) / 2)


# the rivers the narration crosses: halfway between the research's points either side of them (places.json)
EDOGAWA = _mid("江戸川区", "松戸市")
TONEGAWA = _mid("我孫子市", "利根町")

CR_3D = C.credits(C.CREDIT_PP, C.CREDIT_TOWER, C.CREDIT_SUN)
CR_MAP = C.credits(C.CREDIT_GSI, C.CREDIT_TERRAIN, C.CREDIT_TOWER, C.CREDIT_SUN)
CR_SEC = C.credits(C.CREDIT_SUN)


def interp(t, keys):
    ts, vs = zip(*keys)
    return float(np.interp(t, ts, vs))


def eve_tip(jm):
    """The geometric tip on the ground: the research's minutes up to 16:24, then to the last point at 16:24:54.
    (kanto().tip after 16:24:54 is not on the ground: STYLE.md; never asked for here.)"""
    if jm <= 984.0:
        return K.tip(jm)
    u = min(1.0, (jm - 984.0) / (EDGE_MIN - 984.0))
    a = K.tip(984.0)
    return a[0] + (EDGE_LL[0] - a[0]) * u, a[1] + (EDGE_LL[1] - a[1]) * u


# ---------------------------------------------------------------- 1. the 3D evening
# where the tower's shadow streak crosses the 荒川 (image row 280), read off the renders: x 1122 at 15:40, 1185 at
# 16:00 (out/eve_zoom2.jpg). The streak reaches the river from about 15:36.
PUSH_C, PUSH_Z = (1110, 300), 0.10
KATSU_XY = (1080, 170)                     # beyond the 荒川, straight ahead of the camera (north-east of the tower)


def city_min(t):
    return 15 * 60 + 20 + 38 * C.ease(t / T_MAP) ** 0.85


def push_xy(p, z):
    cx, cy = PUSH_C
    return cx + (p[0] - cx) * z, cy + (p[1] - cy) * z


def scene_city(t, d):
    jm = city_min(t)
    z = 1 + PUSH_Z * C.ease(t / T_MAP)
    base = C.zoom_crop(CITY.at(jm), z, *PUSH_C).convert("RGBA")
    C.clock_label(d, round(jm), alpha=C.ramp(t, 0.2, 0.4))
    ta = ch.at(0, "ノビテ")
    if jm >= 15 * 60 + 37:
        a = C.ramp(t, ta, 0.4) * (1 - C.ramp(t, T_MAP - 0.4, 0.3))
        px = push_xy((1122 + (jm - 940) * 63 / 20, 280), z)
        lx, ly = px[0] + 120, px[1] + 190
        d.line([(lx - 10, ly - 30), (px[0] + 8, px[1] + 12)], fill=(0, 0, 0, int(220 * a)), width=9)
        d.line([(lx - 10, ly - 30), (px[0] + 8, px[1] + 12)], fill=C.WHITE + (int(255 * a),), width=4)
        C.text(d, (lx - 20, ly), "スカイツリーの影", 48, ink_at="lt", alpha=a, stroke=6)
    ak = C.ramp(t, T_KATSU, 0.3)
    if ak > 0:
        x, y = push_xy(KATSU_XY, z)
        C.text(d, (x, y), "葛飾区", int(56 * C.pop(t, T_KATSU)), ink_at="mm", alpha=ak, stroke=6)
    C.credit_bar(d, CR_3D)
    return base


# ---------------------------------------------------------------- 2. the map: the evening's tip runs north-east
MAP_KEYS = [(T_MAP, 960.0), (T_EDO_X + 0.3, 963.0), (T_MATSU, 964.0), (T_ICHI, 966.6), (T_KITA, 969.5),
            (T_MOTO, 976.4), (T_KASHI, 978.1), (T_ABIKO + 0.3, 981.5), (T_TONE, 981.9), (T_TONE + 0.7, 982.0),
            (T_IBA, 982.3), (T_IBA + 1.6, 983.2), (T_425, 984.0), (T_80, EDGE_MIN)]
NEAR = ((139.895, 35.752), 34.0)          # the first 17 km, close
FAR = ((140.12, 35.93), 122.0)           # the tower to the edge of 行方市
# (key, side, time named, name kept when zoomed out)
NAMED = [("葛飾区", "left", T_MAP, False), ("松戸市", "left", T_MATSU, False),
         ("市川市", "right", T_ICHI, False), ("北国分駅", "left", T_KITA, False),
         ("元山駅", "left", T_MOTO, False), ("柏市", "left", T_KASHI, True),
         ("我孫子市", "right", T_ABIKO, True)]
_view_cache: dict = {}


def map_min(t):
    return interp(t, MAP_KEYS)


def map_view(t):
    u = round(C.ease((t - T_OUT) / 2.4), 3)
    if u not in _view_cache:
        if len(_view_cache) > 4:
            _view_cache.pop(next(iter(_view_cache)))
        (c0, w0), (c1, w1) = NEAR, FAR
        centre = (c0[0] + (c1[0] - c0[0]) * u, c0[1] + (c1[1] - c0[1]) * u)
        _view_cache[u] = K.view(centre, math.exp(math.log(w0) + (math.log(w1) - math.log(w0)) * u)) + (u,)
    return _view_cache[u]


def lifted(d, P, s_max, grow, alpha, wid=10):
    """The dashes past the last point: they rise off the ground (drawn higher and higher) and thin out."""
    n = 40
    for k in range(n):
        s0, s1 = s_max * k / n, s_max * (k + 0.55) / n
        if s0 > s_max * grow:
            break
        u0, u1 = s0 / s_max, s1 / s_max
        a = alpha * (1 - u0) ** 0.8
        if a <= 0.02:
            continue
        p0 = P(*C.dest(*EDGE_LL, EDGE_BEARING, s0))
        p1 = P(*C.dest(*EDGE_LL, EDGE_BEARING, s1))
        lift0, lift1 = 90 * u0 ** 1.6, 90 * u1 ** 1.6
        seg = [(p0[0], p0[1] - lift0), (p1[0], p1[1] - lift1)]
        d.line(seg, fill=(0, 0, 0, int(160 * a)), width=wid + 6)
        d.line(seg, fill=C.WHITE + (int(255 * a),), width=max(2, int(wid * (1 - 0.5 * u0))))


def scene_map(t, d):
    bg, P, _, uz = map_view(t)
    jm = map_min(t)
    st = P(*C.SKYTREE)
    tip = P(*eve_tip(jm))
    # the clock: until a moment after the arrival (the edge sits just under it); shown as the nearest minute (16:24:54 -> 16:25, as said)
    C.clock_label(d, round(jm), alpha=1 - C.ramp(t, T_80 + 1.0, 0.5))
    # the rivers, named as they are crossed (pale: names of rivers, not points of the tip)
    ex, ey = P(*EDOGAWA)
    C.text(d, (ex - 30, ey + 40), "江戸川", 40, fill=C.PALE, ink_at="rt",
           alpha=C.ramp(t, T_EDO, 0.3) * (1 - C.ramp(t, T_OUT, 0.5)), stroke=5)
    rx, ry = P(*TONEGAWA)
    C.text(d, (rx + 10, ry + 34), "利根川", 40, fill=C.PALE, ink_at="lt", alpha=C.ramp(t, T_TONE, 0.3), stroke=5)
    # the geometric shadow: white dashes from the tower to the tip
    C.dashed(d, st, tip, C.WHITE, 8)
    # the places, white when named; the near ones keep only their dots once the map draws back
    for key, side, tn, keep in NAMED:
        if t < tn:
            continue
        a_name = 1.0 if keep else 1 - C.ramp(t, T_OUT, 0.6)
        size = int((46 if uz < 0.5 else 42) * C.pop(t, tn))
        if a_name > 0.999:
            C.place(d, P, key, size=size, side=side)
        else:                                        # the dot stays, the name fades
            C.place(d, P, key, label=" ", size=size, side="above")
            C.place(d, P, key, size=size, side=side, alpha=a_name)
    # the arrival: the edge of 行方市, 80 km (yellow), and the dashes stop there
    if t >= T_NAME:
        C.place(d, P, "行方市の端", label="茨城県行方市", size=int(50 * C.pop(t, T_NAME)), side="below")
    if t >= T_80:
        mx, my = (st[0] + tip[0]) / 2, (st[1] + tip[1]) / 2
        C.text(d, (mx + 30, my - 40), "80 km", int(110 * C.pop(t, T_80)), fill=C.YELLOW, anchor="rs",
               alpha=C.ramp(t, T_80, 0.2), stroke=8)
    # the tip leaves the ground: the dashes past the edge rise and fade, then a ring on the last point
    if t >= T_SOON:
        grow = C.ease((t - T_SOON - 0.2) / (T_GONE - T_SOON))
        lifted(d, P, 26000.0, grow, 1 - C.ramp(t, T_GONE, 0.9))
    if t >= T_VANISH:
        C.ring(d, tip[0], tip[1], 40 * C.pop(t, T_VANISH), alpha=C.ramp(t, T_VANISH, 0.15))
        C.question(d, tip[0] + 40, tip[1] - 46, t, T_VANISH, 110)
    elif t < T_SOON:
        r = 15
        d.ellipse((tip[0] - r, tip[1] - r, tip[0] + r, tip[1] + r), fill=C.RED + (255,), outline=(0, 0, 0, 255), width=5)
    C.tower_mark(d, P, label=uz < 0.05)
    if uz >= 0.2:                                    # far: the name to the left, clear of the subtitles
        C.text(d, (st[0] - 30, st[1] - 8), "東京スカイツリー", 46, ink_at="rm", stroke=6)
    C.credit_bar(d, CR_MAP)
    return bg.convert("RGBA")


# ---------------------------------------------------------------- 3. the cross-section
R_EARTH, K_REFR = 6_371_000.0, 0.13
CURV = (1 - K_REFR) / (2 * R_EARTH)         # ground falls CURV * D^2 below the level of the foot (bending inside)
TOP = 634.0
X0, X1, D_MAX = 250, 1860, 140_000.0
Y_TOP, Y_LOW = 330, 880                    # the top of the tower and the ground at D_MAX
SY = (Y_LOW - Y_TOP) / (TOP + CURV * D_MAX ** 2)
SX = (X1 - X0) / D_MAX
EXAG = SY / SX
Y_FOOT = Y_TOP + TOP * SY


def X(D):
    return X0 + D * SX


def Y(h):
    return Y_FOOT - h * SY


def ground_hit(alt):
    """Where the ray from the top at apparent altitude alt (deg) meets the round ground, or None (into the sky)."""
    ta = math.tan(math.radians(alt))
    disc = ta * ta - 4 * CURV * TOP
    if disc < 0:
        return None
    return (ta - math.sqrt(disc)) / (2 * CURV)


_sec_bg = None


def section_bg():
    global _sec_bg
    if _sec_bg is None:
        im = C.dark_bg()
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        D = np.linspace(-X0 / SX, (W + 40 - X0) / SX, 300)
        pts = [(float(X(x)), float(Y(-CURV * x * x))) for x in D]
        d.polygon(pts + [(W + 40, H + 40), (-40, H + 40)], fill=(40, 46, 60, 255))
        d.line(pts, fill=C.PALE + (255,), width=4)
        im.alpha_composite(lay)
        _sec_bg = im
    return _sec_bg


def sun_alt(t):
    return interp(t, [(T_LOW - 0.6, 1.0), (T_NOGROUND - 0.1, 0.6)])


def scene_section(t, d):
    base = section_bg().copy()
    tx, ty1 = X0, Y_TOP
    d.polygon([(tx - 10, Y_FOOT), (tx + 10, Y_FOOT), (tx, ty1)], fill=C.WHITE + (255,), outline=(0, 0, 0, 255), width=3)
    C.text(d, (tx, Y_FOOT + 30), "東京スカイツリー", 40, ink_at="mt", stroke=5)
    C.text(d, (W - 60, 64), f"模式図: 高さは約 {EXAG:.0f} 倍に強調", 40, fill=C.PALE, anchor="ra", stroke=5)
    # the horizon: 0.75 degrees below level from the top (pale dashes to the tangent point)
    hd = math.sqrt(TOP / CURV)
    hx, hy = X(hd), Y(-CURV * hd * hd)
    a_h = C.ramp(t, T_HOR - 0.2, 0.4)
    if a_h > 0:
        reach = C.ease((t - T_HOR + 0.2) / 0.8)
        C.dashed(d, (tx, ty1), (tx + (hx - tx) * reach, ty1 + (hy - ty1) * reach), C.PALE, 4, alpha=a_h)
        C.dashed(d, (tx, ty1), (X1, ty1), C.PALE, 2, alpha=a_h * 0.6)
        C.text(d, (X1, ty1 - 16), "真横", 40, fill=C.PALE, anchor="rs", alpha=a_h, stroke=5)
        av = a_h * C.ramp(t, T_HOR + 0.6, 0.3)
        C.text(d, (hx, hy + 30), "地平線", 44, ink_at="mt", alpha=av, stroke=5)
        C.text(d, (hx + 40, hy - 120), "地平線は 0.75° 下", 44, ink_at="lm", alpha=av, stroke=5)
    # the sun and the ray through the top; the sun sinks 1.0 -> 0.6 degrees
    a_r = C.ramp(t, T_SEC, 0.4)
    alt = sun_alt(t)
    ta = math.tan(math.radians(alt))
    sx = 70
    sy = Y(TOP + (X0 - sx) / SX * ta)
    for rr, al in ((52, 0.18), (40, 0.35)):
        d.ellipse((sx - rr, sy - rr, sx + rr, sy + rr), fill=C.SUN + (int(255 * al * a_r),))
    d.ellipse((sx - 30, sy - 30, sx + 30, sy + 30), fill=C.SUN + (int(255 * a_r),))
    C.text(d, (sx - 20, sy - 80), f"太陽の高さ {alt:.2f}°", 48, fill=C.SUN, ink_at="lm", alpha=a_r, stroke=5)
    hit = ground_hit(alt)
    end_d = hit if hit is not None else D_MAX * 1.2
    ex, ey = X(end_d), Y(TOP - end_d * ta)
    d.line([(sx, sy), (tx, ty1)], fill=C.SUN + (int(255 * a_r),), width=6)
    d.line([(tx, ty1), (ex, ey)], fill=C.SUN + (int(255 * a_r),), width=6)
    C.text(d, (tx + 300, Y(TOP - (300 / SX) * ta) - 22), "てっぺんを通る光の線", 40, fill=C.SUN, anchor="ls",
           alpha=a_r * C.ramp(t, ch.at(7, "テッペンオ"), 0.3), stroke=5)
    if hit is not None:
        r = 12
        d.ellipse((ex - r - 4, ey - r - 4, ex + r + 4, ey + r + 4), fill=(0, 0, 0, int(220 * a_r)))
        d.ellipse((ex - r, ey - r, ex + r, ey + r), fill=C.WHITE + (int(255 * a_r),))
        C.text(d, (ex, ey + 30), "影の先", 44, ink_at="mt", alpha=a_r, stroke=5)
    a_s = C.ramp(t, T_SKY, 0.3)
    if a_s > 0:
        C.text(d, (W - 70, Y(TOP - (W - 70 - X0) / SX * ta) - 34), "空へ抜ける", int(60 * C.pop(t, T_SKY)),
               anchor="rs", alpha=a_s, stroke=6)
    C.credit_bar(d, CR_SEC)
    return base


# ---------------------------------------------------------------- 4. both lines
BOTH = ((139.88, 35.86), 165.0)
_both = None


def scene_both(t, d):
    global _both
    if _both is None:
        _both = K.view(*BOTH)
    bg, P, _ = _both
    st = P(*C.SKYTREE)
    # the morning: to the ridge in ときがわ町, 65 km, and it stops on the mountain
    am = C.ease((t - T_AM) / max(0.3, T_AM_HIT - T_AM - 0.2))
    rg = P(*RIDGE_LL)
    if am > 0:
        C.dashed(d, st, (st[0] + (rg[0] - st[0]) * am, st[1] + (rg[1] - st[1]) * am), C.WHITE, 8)
    if t >= T_AM_HIT:
        a = C.ramp(t, T_AM_HIT, 0.3)
        C.place(d, P, "ときがわ町の尾根", label="朝: 山で止まる", size=int(46 * C.pop(t, T_AM_HIT)), side="below")
        mx, my = (st[0] + rg[0]) / 2, (st[1] + rg[1]) / 2
        C.text(d, (mx, my + 30), "65 km", 84, fill=C.YELLOW, ink_at="mt", alpha=a, stroke=7)
    # the evening: to the edge of 行方市, 80 km, then the dashes lift off into the sky
    pm = C.ease((t - T_PM) / 0.9)
    eg = P(*EDGE_LL)
    if pm > 0:
        C.dashed(d, st, (st[0] + (eg[0] - st[0]) * pm, st[1] + (eg[1] - st[1]) * pm), C.WHITE, 8)
        mx, my = (st[0] + eg[0]) / 2, (st[1] + eg[1]) / 2
        C.text(d, (mx + 20, my + 30), "80 km", 84, fill=C.YELLOW, ink_at="lt", alpha=C.ramp(t, T_PM + 0.6, 0.3), stroke=7)
    if t >= T_PM_NE:
        lifted(d, P, 22000.0, C.ease((t - T_PM_NE) / 1.0), 0.8, wid=7)
        C.place(d, P, "行方市の端", label="夕方: その後 空へ", size=int(46 * C.pop(t, T_PM_NE)), side="left")
    C.tower_mark(d, P)
    C.credit_bar(d, CR_MAP)
    return bg.convert("RGBA")


def frame(t):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    if t < T_MAP:
        base = scene_city(t, d)
    elif t < T_SEC:
        base = scene_map(t, d)
    elif t < T_END:
        base = scene_section(t, d)
    else:
        base = scene_both(t, d)
    C.subtitles(d, t, ch)
    base = base.copy()
    base.alpha_composite(lay)
    return base


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", type=float, default=0)
    ap.add_argument("--at", type=float, nargs="*")
    a = ap.parse_args()
    if a.at:
        for tt in a.at:
            frame(tt).convert("RGB").save(HERE / "out" / f"at_{tt:05.1f}.jpg", quality=88)
    elif a.stills:
        C.contact_sheet(frame, ch, HERE / "out" / "stills.jpg", step=a.stills)
    else:
        print(C.render(frame, ch, HERE / "candidates" / "ch06.mp4"))
