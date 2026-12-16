"""Chapter 4 of the body (../../script.md, ## 4.). Rules: ../STYLE.md. Shared parts: ../common.py (read only).

Why the tip of the shadow stops at 65 km: one wide cross-section (no map), then the number card.

  0.0  question card      "スカイツリーの影の先 約 65 km ？ で止まった"
  5.1  cross-section      flat ground: the sun's ray from the tower top lands 157 km away (white dashes on the ground)
 15.1                     the ground bends down (the Earth is round): the straight ray no longer lands
 23.4                     level line from the top, the horizon 96 km and 0.75 degrees below level
 33.2                     the ray only 0.2 degrees below level: shallower than the horizon, it goes to the sky
 47.2                     even with the air's bending, the ray stays above about 575 m (lowest about 29 km away)
 58.2                     the real ground profile toward the north-west rises (GSI dem_png z12, along bearing 299.09)
 61.4                     the ray is drawn again and hits the ridge in ときがわ町 at 64.9 km (ring, "約 65 km"), held
 71.0  number card        平らなら 157 km / 丸い地面では低地に届かない / 山の尾根に当たって 約 65 km

The section is drawn in the research's own frame (../../trial/shadow.py trace): the ray straight, and the ground
falling away as d^2 (1 - k) / 2R (the Earth with the air's bending, k = 0.13) plus the real heights; heights are
exaggerated about 24 times, so the angles on screen are steeper than the true ones written beside them.

usage (from this folder, under the caps in STYLE.md):
  python render.py              -> candidates/ch04.mp4
  python render.py --stills 2   -> out/stills.jpg (one frame every 2 s)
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

ch = C.Chapter(4)
W, H = C.W, C.H

# ---------------------------------------------------------------- the research's numbers
WF = C.SUMMARY["winter_first"]
ALT = WF["app_alt"]                       # 0.2315 degrees, 6:50
BEARING = WF["bearing"]                   # 299.09 degrees (north-west)
FLAT_M = WF["flat_634"]                   # 156.9 km
HIT_M = WF["terrain_634"]                 # 64.9 km
HIT_Z = WF["terrain_634_pt"][2]           # 662.1 m (the ridge in ときがわ町)
R_EARTH, K_REFR = 6371000.0, 0.13
CURV = (1 - K_REFR) / (2 * R_EARTH)       # metres of drop per metre^2 (horizon 96.4 km from 634.8 m)
TOP = 634.0 + C.SUMMARY["base_ground_m"]
HORIZON_M = math.sqrt(TOP / CURV)         # 96.4 km
TAN = math.tan(math.radians(ALT))

# ---------------------------------------------------------------- the drawing's scales
X0, KM = 150, 10.375                      # x of the tower, px per km (0 to 160 km across)
Y0, PXM = 440, 0.25                       # y of sea level at the tower, px per metre (heights x24)
EXAG = PXM / (KM / 1000)                  # 24.1
STEP = 30.0
DS = np.arange(0.0, 166000.0, STEP)


def X(dm):
    return X0 + np.asarray(dm) / 1000.0 * KM


def Y(m):
    return Y0 - np.asarray(m) * PXM


def profile():
    """The ground's height along the morning's bearing from the tower, every 30 m (the research's step) (GSI dem_png z12, the research's
    own cached tiles in <repo>/tmp/.cache/gsi; nothing is fetched)."""
    R = 6371000.0
    la0, lo0, b = map(math.radians, (C.SKYTREE[1], C.SKYTREE[0], BEARING))
    dd = DS / R
    la = np.arcsin(math.sin(la0) * np.cos(dd) + math.cos(la0) * np.sin(dd) * math.cos(b))
    lo = lo0 + np.arctan2(math.sin(b) * np.sin(dd) * math.cos(la0), np.cos(dd) - math.sin(la0) * np.sin(la))
    la, lo = np.degrees(la), np.degrees(lo)
    n = 2 ** 12
    xf = (lo + 180) / 360 * n
    yf = (1 - np.log(np.tan(np.radians(la)) + 1 / np.cos(np.radians(la))) / math.pi) / 2 * n
    tx, ty = xf.astype(int), yf.astype(int)
    z = np.zeros(len(DS))
    for key in set(zip(tx.tolist(), ty.tolist())):
        a = np.asarray(Image.open(C.REPO / "tmp" / ".cache" / "gsi" / "dem_png" / "12" / str(key[0]) / f"{key[1]}.png")
                       .convert("RGB")).astype(np.int64)
        v = a[..., 0] * 65536 + a[..., 1] * 256 + a[..., 2]
        h = np.where(v < 2 ** 23, v * 0.01, np.where(v == 2 ** 23, 0.0, (v - 2 ** 24) * 0.01))
        m = (tx == key[0]) & (ty == key[1])
        z[m] = h[np.clip(((yf[m] - key[1]) * 256).astype(int), 0, 255), np.clip(((xf[m] - key[0]) * 256).astype(int), 0, 255)]
    return z


Z = profile()
assert abs(Z[int(round(HIT_M / STEP))] - HIT_Z) < 1.0, (Z[int(round(HIT_M / STEP))], HIT_Z)
PEAK_I = int(np.argmax(Z))
DIP = math.degrees(math.atan(math.sqrt(2 * TOP * CURV)))      # 0.754 degrees
LOW_M = TAN / (2 * CURV)                                      # 29.6 km: where the ray is nearest the round ground
LOW_H = TOP - TAN * TAN / (4 * CURV)                          # 575 m


def ground(uc, ut):
    """Ground height (drawing metres) along DS: curved by uc (0 flat .. 1 round), terrain raised by ut."""
    return ut * Z - uc * CURV * DS * DS


RAY = TOP - DS * TAN                      # the ray from the tower top, straight (the bending is in CURV)


def hit_index(g):
    i = np.nonzero((RAY <= g) & (DS > 1000))[0]
    return int(i[0]) if len(i) else None


# ---------------------------------------------------------------- times (phrase heads of the narration)
T_SEC = ch.at(1) - 0.35                   # the section comes in
T_RAY0, T_RAY1 = ch.at(1, "スカイツリイノ"), ch.at(1, "ナナキロサキマデ")
T_ROUND = ch.at(2, "マルイ")
T_AWAY = ch.at(2, "シタエ")
T_LEVEL, T_HOR, T_HOR_KM, T_DIP = ch.at(3, "テッペンカラ"), ch.at(3, "オヨソ"), ch.at(3, "キュウジュウ"), ch.at(3, "レエテン")
T_RAYHI, T_RAYDEG = ch.at(4, "テッペンオ"), ch.at(4, "レエテン")
T_SKY = ch.at(5, "ソラエ")
T_AIR, T_LOW, T_LOW_M = ch.at(6), ch.at(6, "ヒョオコオ"), ch.at(6, "ゴヒャク")
T_NW, T_MTN = ch.at(7, "ホクセエニワ"), ch.at(7, "チチブノ")
T_RAY2, T_RIDGE, T_HIT = ch.at(8), ch.at(8, "トキガワマチノ"), ch.at(8, "ブツカッテ")
T_CARD = ch.at(9) + 0.2

CR_CARD = C.credits(C.CREDIT_TERRAIN, C.CREDIT_SUN)
CR_SEC = C.credits(C.CREDIT_TERRAIN, C.CREDIT_TOWER, C.CREDIT_SUN)

BG = C.dark_bg()


def poly_line(d, xs, ys, col, width, alpha=1.0, outline=True):
    pts = list(zip(np.asarray(xs, float).tolist(), np.asarray(ys, float).tolist()))
    if len(pts) < 2 or alpha <= 0.01:
        return
    if outline:
        d.line(pts, fill=(0, 0, 0, int(200 * alpha)), width=width + 6, joint="curve")
    d.line(pts, fill=tuple(col[:3]) + (int(255 * alpha),), width=width, joint="curve")


def dashed_path(d, xs, ys, col, width, alpha=1.0, dash=26, gap=18):
    """Dashes along a polyline (white: the geometric shadow on the ground)."""
    xs, ys = np.asarray(xs, float), np.asarray(ys, float)
    if len(xs) < 2:
        return
    s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(xs), np.diff(ys)))])
    a = 0.0
    while a < s[-1]:
        ss = np.linspace(a, min(a + dash, s[-1]), 6)
        poly_line(d, np.interp(ss, s, xs), np.interp(ss, s, ys), col, width, alpha)
        a += dash + gap


def arrow2(d, x, y0, y1, alpha):
    """A vertical double arrow (grey pen) from y0 (top) to y1 (bottom)."""
    poly_line(d, [x, x], [y0 + 14, y1 - 14], C.PALE, 4, alpha)
    for yy, s in ((y0 + 4, 1), (y1 - 4, -1)):
        d.polygon([(x, yy), (x - 12, yy + 20 * s), (x + 12, yy + 20 * s)], fill=C.PALE + (int(255 * alpha),))


def arc(d, cx, cy, r, ang, col, alpha):
    """An angle mark from level (to the right) down to ang degrees on screen."""
    d.arc((cx - r, cy - r, cx + r, cy + r), 0, ang, fill=(0, 0, 0, int(200 * alpha)), width=10)
    d.arc((cx - r, cy - r, cx + r, cy + r), 0, ang, fill=tuple(col[:3]) + (int(255 * alpha),), width=4)


def section(t, lay):
    d = ImageDraw.Draw(lay)
    uc = C.ease((t - T_ROUND) / 2.2)
    ut = C.ease((t - T_MTN + 0.5) / 1.8)
    g = ground(uc, ut)
    gx, gy = X(DS), Y(g)

    # the ground: the Earth's body below the line
    pts = [(0, Y0)] + list(zip(gx.tolist(), gy.tolist())) + [(W, H), (0, H)]
    d.polygon(pts, fill=C.CARD + (255,))
    poly_line(d, [0, X0], [Y0, Y0], C.PALE, 3, outline=False)
    poly_line(d, gx, gy, C.PALE, 3, outline=False)
    sea = Y(-CURV * DS * DS)
    if ut > 0:                                            # sea level, kept as a ghost once the land rises
        for k in range(0, len(DS) - 27, 53):
            d.line([(gx[k], sea[k]), (gx[k + 27], sea[k + 27])], fill=C.PALE + (int(110 * ut),), width=2)

    # the tower and the sun
    tx, ty0, ty1 = X0, float(Y(C.SUMMARY["base_ground_m"])), float(Y(TOP))
    d.polygon([(tx - 10, ty0), (tx + 10, ty0), (tx, ty1)], fill=C.WHITE + (255,), outline=(0, 0, 0, 255), width=3)
    C.text(d, (tx - 60, Y0 + 36), "東京スカイツリー", 40, ink_at="lt", stroke=5)
    C.text(d, (tx - 18, (ty0 + ty1) / 2), "634 m", 40, ink_at="rm", stroke=5)
    sx = 66
    sy = float(Y(TOP + (X0 - sx) / KM * 1000 * TAN))
    for rr, al in ((52, 0.18), (40, 0.35)):
        d.ellipse((sx - rr, sy - rr, sx + rr, sy + rr), fill=C.SUN + (int(255 * al),))
    d.ellipse((sx - 30, sy - 30, sx + 30, sy + 30), fill=C.SUN + (255,))
    poly_line(d, [sx, tx], [sy, ty1], C.SUN, 5)

    # the exaggeration, said once and kept in place
    C.text(d, (W - 60, 64), f"模式図: 高さは約 {EXAG:.0f} 倍に強調", 40, fill=C.PALE, anchor="ra", stroke=5)

    hi = hit_index(g)
    a_geo = 1 - C.ramp(t, T_NW - 1.2, 0.6)               # the level line, angles and the lowest point leave
    # 1) flat ground: the ray grows to 157 km, the shadow on the ground with it; 2) round ground: it flies over
    if t < T_RAY2:
        a_ray = 1 - C.ramp(t, T_NW - 0.4, 0.6)
        grow = C.ease((t - T_RAY0) / (T_RAY1 - T_RAY0))
        end = FLAT_M * grow
        if uc > 0:
            end = DS[hi] if hi is not None else DS[-1]
        n = min(len(DS), max(2, int(end / STEP) + 1))
        wid = 6 + int(4 * C.ramp(t, T_RAYHI, 0.3) * (1 - C.ramp(t, T_RAYDEG + 1.5, 0.5)))
        if grow > 0:
            poly_line(d, X(DS[:n]), Y(RAY[:n]), C.SUN, wid, a_ray)
        a_flat = 1 - C.ramp(t, T_ROUND - 0.2, 0.6)
        if grow > 0 and a_flat > 0:
            dashed_path(d, X(DS[:n]), Y(g[:n]) - 8, C.WHITE, 6, a_flat)
            C.text(d, (X(FLAT_M), Y0 - 60), "平らなら 157 km", int(56 * C.pop(t, T_RAY1)), fill=C.YELLOW, anchor="rs",
                   alpha=C.ramp(t, T_RAY1, 0.2) * a_flat, stroke=6)
        a_sky = C.ramp(t, T_SKY, 0.3) * a_ray
        if a_sky > 0:
            C.text(d, (W - 60, float(Y(RAY[-1])) - 30), "空へ抜ける", int(52 * C.pop(t, T_SKY)), anchor="rs",
                   alpha=a_sky, stroke=6)

    # 2) the ground falls away from the straight ray
    a_away = C.ramp(t, T_AWAY, 0.3) * (1 - C.ramp(t, T_LEVEL - 0.5, 0.5))
    if a_away > 0:
        i = int(135000 / STEP)
        x = float(X(DS[i]))
        arrow2(d, x, float(Y(RAY[i])), float(Y(g[i])), a_away)
        C.text(d, (x + 24, (float(Y(RAY[i])) + float(Y(g[i]))) / 2), "地面は下へ離れる", 40, ink_at="lm", alpha=a_away, stroke=5)

    # 3) level from the top, and the horizon 0.75 degrees below it
    a_lvl = C.ramp(t, T_LEVEL, 0.4) * a_geo
    if a_lvl > 0:
        C.dashed(d, (tx, ty1), (X(158000), ty1), C.PALE, 3, alpha=a_lvl * 0.8)
        C.text(d, (X(158000), ty1 - 18), "真横", 40, fill=C.PALE, anchor="rs", alpha=a_lvl, stroke=5)
    a_hor = C.ramp(t, T_HOR, 0.4) * (1 - 0.55 * ut)
    hx, hy = float(X(HORIZON_M)), float(Y(-CURV * HORIZON_M ** 2))
    if a_hor > 0:
        reach = C.ease((t - T_HOR) / 0.8)
        C.dashed(d, (tx, ty1), (tx + (hx - tx) * reach, ty1 + (hy - ty1) * reach), C.PALE, 3, alpha=a_hor * 0.9)
        av = a_hor * C.ramp(t, T_HOR + 0.6, 0.2)
        rr = 12 * C.pop(t, T_HOR + 0.6)
        d.ellipse((hx - rr - 4, hy - rr - 4, hx + rr + 4, hy + rr + 4), fill=(0, 0, 0, int(220 * av)))
        d.ellipse((hx - rr, hy - rr, hx + rr, hy + rr), fill=C.YELLOW + (int(255 * av),))
        C.text(d, (hx, hy + 34), "地平線", 44, ink_at="mt", alpha=av, stroke=5)
        C.text(d, (hx, hy + 96), "約 96 km", 56, fill=C.YELLOW, ink_at="mt", alpha=a_hor * C.ramp(t, T_HOR_KM, 0.25), stroke=6)
    a_dip = C.ramp(t, T_DIP, 0.3) * (1 - C.ramp(t, T_AIR - 0.3, 0.5))
    if a_dip > 0:
        ang = math.degrees(math.atan2(hy - ty1, hx - tx))
        arc(d, tx, ty1, 560, ang, C.WHITE, a_dip)
        ex, ey = tx + 560 * math.cos(math.radians(ang)), ty1 + 560 * math.sin(math.radians(ang))
        C.text(d, (ex + 16, ey + 8), "地平線は 0.75° 下", 44, ink_at="lt", alpha=a_dip, stroke=5)

    # 4) the ray: 0.2 degrees below level
    a_rdeg = C.ramp(t, T_RAYDEG, 0.3) * (1 - C.ramp(t, T_AIR - 0.3, 0.5))
    if a_rdeg > 0:
        i = int(108000 / STEP)
        rx, ry = float(X(DS[i])), float(Y(RAY[i]))
        ang = math.degrees(math.atan2(ry - ty1, rx - tx))
        arc(d, tx, ty1, 960, ang, C.SUN, a_rdeg)
        C.text(d, (rx, ty1 - 18), "光の線は 0.2° 下", 44, fill=C.SUN, anchor="ms", alpha=a_rdeg, stroke=5)

    # 6) even with the air's bending, the ray stays above about 575 m
    a_air = C.ramp(t, T_AIR, 0.4) * a_geo
    if a_air > 0:
        C.text(d, (X(36000), float(Y(TOP)) - 70), "空気の曲がりも入れた光の線", 40, ink_at="lm", alpha=a_air, stroke=5)
    a_low = C.ramp(t, T_LOW, 0.3) * a_geo
    if a_low > 0:
        i = int(round(LOW_M / STEP))
        x = float(X(DS[i]))
        arrow2(d, x, float(Y(RAY[i])), float(sea[i]), a_low)
        C.text(d, (x + 22, (float(Y(RAY[i])) + float(sea[i])) / 2 - 4), "標高 約 575 m", 48, fill=C.WHITE, ink_at="lb",
               alpha=C.ramp(t, T_LOW_M, 0.25) * a_geo, stroke=6)
        C.text(d, (x + 22, (float(Y(RAY[i])) + float(sea[i])) / 2 + 10), "いちばん低い所 (約 29 km 先)", 36, fill=C.PALE,
               ink_at="lt", alpha=C.ramp(t, T_LOW_M, 0.25) * a_geo, stroke=5)

    # 7) the real ground toward the north-west
    C.text(d, (W - 60, 132), "北西へ →", 44, anchor="ra", alpha=C.ramp(t, T_NW - 0.3, 0.4), stroke=5)
    a_mtn = C.ramp(t, T_MTN + 0.6, 0.4)
    if a_mtn > 0:
        C.text(d, (X(DS[PEAK_I]), Y(g[PEAK_I]) - 26), "秩父の山", 48, anchor="ms", alpha=a_mtn, stroke=6)

    # 8) the ray again, to the ridge in ときがわ町, and it stops there
    if t >= T_RAY2 and hi is not None:
        grow = C.ease((t - T_RAY2 - 0.3) / (T_HIT - T_RAY2 - 0.3))
        n = max(2, int(DS[hi] * grow / STEP) + 1)
        poly_line(d, X(DS[:n]), Y(RAY[:n]), C.SUN, 6)
        dashed_path(d, X(DS[:n]), Y(g[:n]) - 8, C.WHITE, 6)
        hx, hy = float(X(DS[hi])), float(Y(g[hi]))
        a_r = C.ramp(t, T_RIDGE, 0.3)
        C.text(d, (hx, hy + 44), "ときがわ町の尾根", 44, ink_at="mt", alpha=a_r, stroke=5)
        C.text(d, (hx, hy + 104), "標高 約 660 m", 40, ink_at="mt", alpha=a_r, stroke=5)
        if t >= T_HIT:
            C.ring(d, hx, hy, 34 * C.pop(t, T_HIT), alpha=C.ramp(t, T_HIT, 0.15))
            C.text(d, (hx - 40, hy - 60), "約 65 km", int(110 * C.pop(t, T_HIT)), fill=C.YELLOW, anchor="rs",
                   alpha=C.ramp(t, T_HIT, 0.2), stroke=8)


def question_card(t, lay, a):
    d = ImageDraw.Draw(lay)
    C.text(d, (W / 2, 400), "スカイツリーの影の先", 72, anchor="ms", alpha=a, stroke=6)
    C.text(d, (W / 2 - 40, 630), "約 65 km", 170, fill=C.YELLOW, anchor="ms", alpha=a, stroke=8)
    C.text(d, (W / 2, 770), "で止まった", 64, anchor="ms", alpha=a * C.ramp(t, ch.at(0, "トマッタ"), 0.3), stroke=6)
    if a > 0.5:
        C.question(d, W / 2 + 350, 630, t, ch.at(0, "ノデショオカ"), size=170)


def number_card(t, lay, a):
    d = ImageDraw.Draw(lay)
    C.card(d, (200, 150, 1720, 880), a)
    C.text(d, (W / 2, 250), "スカイツリーの影の先 (冬至の日の出の直後)", 52, anchor="ms", alpha=a)
    rows = [("平らな地面なら", "157 km", 110, 0.0), ("丸い地面では", "低地に届かない", 84, 0.35),
            ("山の尾根に当たって", "約 65 km", 150, 0.7)]
    for k, (lab, val, size, dt) in enumerate(rows):
        al = a * C.ramp(t, T_CARD + dt, 0.3)
        y = 420 + k * 175 + (20 if k == 2 else 0)
        sz = int(size * (C.pop(t, T_CARD + dt) if k == 2 else 1.0))
        C.text(d, (840, y), lab, 56 if k == 2 else 50, anchor="rs", alpha=al, fill=C.WHITE if k == 2 else C.PALE)
        C.text(d, (890, y + (12 if k == 2 else 6)), val, sz, fill=C.WHITE if k == 1 else C.YELLOW, anchor="ls", alpha=al)


def frame(t):
    base = BG.copy()
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    a_sec = C.ramp(t, T_SEC, 0.5) * (1 - C.ramp(t, T_CARD - 0.4, 0.4))
    if t < T_SEC + 0.5:
        question_card(t, lay, 1 - C.ramp(t, T_SEC, 0.4))
    if a_sec > 0.01:
        sl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        section(t, sl)
        if a_sec < 0.999:
            sl.putalpha(sl.getchannel("A").point(lambda v: int(v * a_sec)))
        lay.alpha_composite(sl)
    if t >= T_CARD - 0.4:
        number_card(t, lay, C.ramp(t, T_CARD - 0.4, 0.4))
    d = ImageDraw.Draw(lay)
    C.subtitles(d, t, ch)
    C.credit_bar(d, CR_CARD if (t < T_SEC or t >= T_CARD) else CR_SEC)
    base.alpha_composite(lay)
    return base


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", type=float, default=0)
    a = ap.parse_args()
    if a.stills:
        C.contact_sheet(frame, ch, HERE / "out" / "stills.jpg", step=a.stills)
    else:
        print(C.render(frame, ch, HERE / "candidates" / "ch04.mp4"))
