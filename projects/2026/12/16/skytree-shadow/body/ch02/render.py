"""Chapter 2 of the body (../../script.md, ## 2.). Rules: ../STYLE.md. Shared parts: ../common.py (read only).

usage (from this folder, under the caps in STYLE.md):
  python render.py              -> candidates/ch02.mp4
  python render.py --stills 2   -> out/stills.jpg (one frame every 2 s)
  python render.py --at 3 30    -> out/at_003.0.jpg ... (single frames, for checking one scene)

Scenes (line numbers of out/ch02/lines.json):
  day3d    0-3   the PLATEAU++ city from above, 8:10 -> 15:50, the clock runs with the narration (morning, noon, evening)
  compass  4     a compass: the sun (SUN) and the shadow (black) for morning, noon, evening, then the sweep on the north
  curve    5     the Kanto map: the shadow's tip (red) runs through the day, leaving its line (white): a hyperbola
  dial     6     a sundial seen from the north: one stick, the sun crossing the sky, the shadow turning, the hours
  erato    7     Eratosthenes (irasutoya) and the two towns: the stick's angle 7.2 degrees, the same at the earth's centre
  tower    8     the same sundial with the Skytree as the stick (634 m)
The sun's azimuth and altitude are the research's own minutes (../../trial/out/winter_minutes.json).
"""
import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import common as C  # noqa: E402
from common import W, H, WHITE, YELLOW, RED, SUN, PALE, ease, ramp, pop, text  # noqa: E402

ch = C.Chapter(2)
LEAD = 0.25
WM = json.loads((C.PROJ / "trial" / "out" / "winter_minutes.json").read_text())
WM_T = np.array([r["jst_min"] for r in WM], float)


def sun_at(jm):
    """(sun azimuth, apparent altitude, shadow bearing) at a fractional minute (winter_minutes.json)."""
    az = float(np.interp(jm, WM_T, [r["sun_az"] for r in WM]))
    alt = float(np.interp(jm, WM_T, [r["app_alt"] for r in WM]))
    return az, alt, (az + 180) % 360


S1 = ch.at(4) - LEAD            # compass
S2 = ch.at(5) - LEAD            # curve (map)
S3 = ch.at(6) - LEAD            # sundial
S4 = ch.at(7) - LEAD            # Eratosthenes
S5 = ch.at(8) - LEAD            # the Skytree as a sundial
CR_3D = C.credits(C.CREDIT_PP, C.CREDIT_TOWER, C.CREDIT_SUN)
CR_SUN = C.credits(C.CREDIT_SUN)
CR_MAP = C.credits(C.CREDIT_GSI, C.CREDIT_TOWER, C.CREDIT_SUN)
CR_IRA = C.credits("イラスト: いらすとや")


def layer():
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    return lay, ImageDraw.Draw(lay)


def pol(cx, cy, r, bearing):
    """The point r px from (cx, cy) toward a compass bearing (0 = up)."""
    b = math.radians(bearing)
    return cx + r * math.sin(b), cy - r * math.cos(b)


def sun_disc(d, x, y, r, alpha=1.0):
    a = int(255 * alpha)
    for k in range(12):
        p0, p1 = pol(x, y, r + 10, k * 30), pol(x, y, r + 24, k * 30)
        d.line([p0, p1], fill=SUN + (a,), width=5)
    d.ellipse((x - r, y - r, x + r, y + r), fill=SUN + (a,), outline=(0, 0, 0, a), width=3)


# ---------------------------------------------------------------- 1. the city from above, the clock runs
def day_min(t):
    """8:10 on the question; to 9:00 on the morning line; to noon (11:39) on 真北; to 15:50 on the evening line."""
    k = [(0, 490), (ch.at(1, "タイヨオワ"), 490), (ch.at(1, "ホクセエエ"), 540),
         (ch.at(2), 540), (ch.at(2, "マキタオ"), 699), (ch.at(3), 699), (ch.at(3, "ホクトオエ"), 950), (999, 950)]
    for (t0, m0), (t1, m1) in zip(k, k[1:]):
        if t0 <= t < t1:
            return m0 + (m1 - m0) * ease((t - t0) / (t1 - t0))
    return 950


def scene_day3d(t, d):
    jm = day_min(t)
    base = C.zoom_crop(C.city("day").at(jm), 1 + 0.10 * ease(t / S1), 900, 700).convert("RGBA")
    C.clock_label(d, jm)
    return base, CR_3D


# ---------------------------------------------------------------- 2. the compass
CX, CY, CRAD = 960, 450, 260
SUN_EVENTS = [("朝", 118.7), ("正午", 180.0), ("夕方", 241.4)]     # sunrise, noon, sunset azimuths (findings.md)
_compass_bg = None


def compass_bg():
    global _compass_bg
    if _compass_bg is None:
        img = C.dark_bg()
        lay, d = layer()
        d.ellipse((CX - CRAD, CY - CRAD, CX + CRAD, CY + CRAD), fill=(91, 91, 98, 255), outline=(170, 180, 200, 255),
                  width=4)
        for b in range(0, 360, 45):
            d.line([pol(CX, CY, CRAD - 22, b), pol(CX, CY, CRAD, b)], fill=(170, 180, 200, 255), width=4)
        for name, b in [("北", 0), ("東", 90), ("南", 180), ("西", 270)]:
            text(d, pol(CX, CY, CRAD + 50, b), name, 52, ink_at="mm", stroke=5)
        for name, b in [("北西", 315), ("北東", 45)]:
            text(d, pol(CX, CY, CRAD + 62, b), name, 44, ink_at="mm", stroke=5)
        img.alpha_composite(lay)
        _compass_bg = img
    return _compass_bg


def shadow_arrow(d, bearing, length, alpha=1.0, width=30):
    """A black shadow from the centre toward bearing, with a pointed end."""
    a = int(255 * alpha)
    tip = pol(CX, CY, length, bearing)
    back = pol(CX, CY, length - 46, bearing)
    l, r = pol(back[0], back[1], 34, bearing - 90), pol(back[0], back[1], 34, bearing + 90)
    d.line([(CX, CY), back], fill=(0, 0, 0, a), width=width)
    d.polygon([tip, l, r], fill=(0, 0, 0, a))


def scene_compass(t, d):
    base = compass_bg().copy()
    # the sweep over the north: a translucent black sector from 299 to 61 degrees, drawn on 北側を
    tg = ch.at(4, "キタガワオ")
    u = ease((t - tg) / 1.6)
    a0 = 299.0
    if u > 0:
        sw, sd = layer()
        a1 = a0 + (421.4 - a0) * u
        sd.pieslice((CX - CRAD + 6, CY - CRAD + 6, CX + CRAD - 6, CY + CRAD - 6), a0 - 90, a1 - 90, fill=(0, 0, 0, 120))
        base.alpha_composite(sw)
    # the three suns and their shadows, one on each word (北西から, 北, 北東へと)
    keys = ["ホクセエカラ", "キタ", "ホクトオエト"]
    for (name, az), kana in zip(SUN_EVENTS, keys):
        ta = ch.at(4, kana) - 0.2
        al = ramp(t, ta, 0.3)
        if al <= 0:
            continue
        sx, sy = pol(CX, CY, CRAD + 150, az)
        sun_disc(d, sx, sy, 34, al)
        lx = sx + 74 if az == 180 else sx + (90 if az < 180 else -90)
        text(d, (lx, sy), name, 44, ink_at="lm" if az <= 180 else "rm", alpha=al, stroke=5)
        d.line([pol(CX, CY, CRAD + 100, az), pol(CX, CY, 30, az)], fill=SUN + (int(170 * al),), width=4)
        shadow_arrow(d, (az + 180) % 360, CRAD - 50, al)
    # the turning arrow along the rim (white), on ぐるりと
    if u > 0.05:
        a1 = a0 + (421.4 - a0) * u
        pts = [pol(CX, CY, CRAD + 18, a) for a in np.linspace(a0, a1, 50)]
        d.line(pts, fill=(0, 0, 0, 220), width=16)
        d.line(pts, fill=WHITE + (255,), width=8)
        end, pre = pts[-1], pts[-4]
        ang = math.degrees(math.atan2(end[0] - pre[0], -(end[1] - pre[1])))
        d.polygon([pol(end[0], end[1], 30, ang), pol(end[0], end[1], 20, ang + 125), pol(end[0], end[1], 20, ang - 125)],
                  fill=WHITE + (255,), outline=(0, 0, 0, 255))
    # the tower at the centre (white)
    d.ellipse((CX - 16, CY - 16, CX + 16, CY + 16), fill=WHITE + (255,), outline=(0, 0, 0, 255), width=4)
    return base, CR_SUN


# ---------------------------------------------------------------- 3. the curve on the map
MAP_CENTRE, MAP_KM = (139.815, 35.742), 26.0
M0, M1 = 7 * 60 + 5, 16 * 60 + 25
_map = None


def map_view():
    global _map
    if _map is None:
        _map = C.kanto().view(MAP_CENTRE, MAP_KM)
    return _map


def scene_curve(t, d):
    bg, P, _ = map_view()
    t0, t1 = ch.at(5) + 0.2, ch.at(5, "ソオキョクセント") - 0.3
    jm = M0 + (M1 - M0) * ease((t - t0) / (t1 - t0))
    st = P(*C.SKYTREE)
    # the tip on flat ground (winter_minutes.json flat_634), the line it leaves, and the tip at this moment
    lon = float(np.interp(jm, WM_T, [r["flat_634_lon"] for r in WM]))
    lat = float(np.interp(jm, WM_T, [r["flat_634_lat"] for r in WM]))
    tip = P(lon, lat)
    pts = [P(r["flat_634_lon"], r["flat_634_lat"]) for r in WM if M0 <= r["jst_min"] <= jm] + [tip]
    done = t >= t1
    if not done:
        C.dashed(d, st, tip, WHITE, 6)          # the geometric shadow now
    if len(pts) > 1:
        d.line(pts, fill=(0, 0, 0, 220), width=16, joint="curve")
        d.line(pts, fill=WHITE + (255,), width=8, joint="curve")
    C.tower_mark(d, P)
    if not done:
        r = 18
        d.ellipse((tip[0] - r, tip[1] - r, tip[0] + r, tip[1] + r), fill=RED + (255,), outline=(0, 0, 0, 255), width=5)
        C.clock_label(d, jm)
    else:
        ts = ch.at(5, "ソオキョクセント")
        k = pop(t, ts)
        text(d, (st[0], 300), "双曲線", int(110 * k), ink_at="mm", alpha=ramp(t, ts, 0.15), stroke=8)
        text(d, (st[0], 400), "影の先が冬至の 1 日に描く線", 46, ink_at="mm", alpha=ramp(t, ts + 0.3, 0.3), stroke=6)
    return bg.convert("RGBA"), CR_MAP


# ---------------------------------------------------------------- 4 and 6. the sundial seen from the north
HOR = 420                       # the horizon
GX, GY = 960, 560               # the foot of the stick
SC, FORE = 300.0, 0.32          # px per stick height; the ground's depth is foreshortened
PROFILE = [(0, 34), (100, 26), (300, 18), (340, 24), (365, 24), (370, 15), (445, 15), (450, 18), (455, 18), (460, 9),
           (500, 7), (634, 2)]  # a simple side outline of the tower (height m, half width m, drawn 1.2 times wider)


def ground(e, n):
    """Ground (east, north) in stick heights -> px. We look south: east is to the left, north toward us (down)."""
    return GX - e * SC, GY + n * SC * FORE


def sky(az, alt):
    return 960 - math.sin(math.radians(az)) * 820, HOR - alt * 9.5


def tip_en(m):
    az, alt, bearing = sun_at(m)
    L = 1 / math.tan(math.radians(alt))
    return L * math.sin(math.radians(bearing)), L * math.cos(math.radians(bearing))


_dial_bg = None


def dial_bg():
    global _dial_bg
    if _dial_bg is None:
        img = C.dark_bg()
        g = np.linspace(0, 1, H - HOR)[:, None]
        top, bot = np.array([77, 77, 84]), np.array([49, 49, 56])
        arr = (top * (1 - g) + bot * g)[:, None, :].repeat(W, 1).astype(np.uint8)
        img.paste(Image.fromarray(arr.reshape(H - HOR, W, 3)).convert("RGBA"), (0, HOR))
        lay, d = layer()
        d.line([(0, HOR), (W, HOR)], fill=(150, 160, 185, 255), width=3)
        for m in range(7 * 60, 16 * 60 + 30, 6):      # the sun's path across the sky (faint dots)
            az, alt, _ = sun_at(m)
            if alt > 0:
                x, y = sky(az, alt)
                d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=SUN + (110,))
        for name, az in [("南東", 135), ("南西", 225)]:
            text(d, (960 - math.sin(math.radians(az)) * 820, HOR + 36), name, 40, fill=PALE, ink_at="mt", stroke=4)
        img.alpha_composite(lay)
        _dial_bg = img
    return _dial_bg


def scene_dial(t, d, tower=False):
    base = dial_bg().copy()
    t0, t1 = (S5 + 0.3, ch.total - 1.2) if tower else (S3 + 0.4, S4 - 0.4)
    m0, m1 = 9 * 60, 14 * 60 + 30
    jm = m0 + (m1 - m0) * ease((t - t0) / (t1 - t0))
    az, alt, bearing = sun_at(jm)
    L = 1 / math.tan(math.radians(alt))
    ub = (math.sin(math.radians(bearing)), math.cos(math.radians(bearing)))
    pb = (math.cos(math.radians(bearing)), -math.sin(math.radians(bearing)))
    tipg = ground(L * ub[0], L * ub[1])
    # the line the tip has drawn (white) and the hours (white dots, the hour in yellow)
    trail = [ground(*tip_en(m)) for m in np.arange(m0, jm + 0.01, 3)] + [tipg]
    if len(trail) > 1:
        d.line(trail, fill=WHITE + (210,), width=4, joint="curve")
    for hh in range(9, 15):
        if m0 <= hh * 60 <= jm + 0.01:
            x, y = ground(*tip_en(hh * 60))
            d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=WHITE + (255,), outline=(0, 0, 0, 255), width=3)
            text(d, (x, y + 22), f"{hh}時", 38, fill=YELLOW, ink_at="mt", stroke=5)
    # the shadow on the ground (black): the stick's line, or the tower's outline laid along the bearing
    sh, sd = layer()
    if tower:
        pl, pr = [], []
        for h, w in PROFILE:
            Dg, ww = h / 634.0 * L, w * 1.2 / 634.0
            pl.append(ground(Dg * ub[0] + ww * pb[0], Dg * ub[1] + ww * pb[1]))
            pr.append(ground(Dg * ub[0] - ww * pb[0], Dg * ub[1] - ww * pb[1]))
        sd.polygon(pl + pr[::-1], fill=(0, 0, 0, 245))
    else:
        sd.line([(GX, GY), tipg], fill=(0, 0, 0, 245), width=14)
    base.alpha_composite(sh)
    # the sun and its ray past the top to the tip
    sx, sy = sky(az, alt)
    d.line([(sx, sy), (GX, GY - SC), tipg], fill=SUN + (130,), width=3)
    sun_disc(d, sx, sy, 38)
    if tower:
        s = SC / 634.0
        outline = [(GX - w * s * 1.2, GY - h * s) for h, w in PROFILE] + \
                  [(GX + w * s * 1.2, GY - h * s) for h, w in reversed(PROFILE)]
        d.polygon(outline, fill=WHITE + (255,), outline=(0, 0, 0, 255), width=3)
        text(d, (GX - 60, GY - SC * 0.62), "東京スカイツリー", 50, ink_at="rm", alpha=ramp(t, S5 + 0.1, 0.3), stroke=6)
        tn = ch.at(8, "タカサ")
        al = ramp(t, tn, 0.3)
        xd = GX + 80
        d.line([(xd, GY), (xd, GY - SC)], fill=YELLOW + (int(255 * al),), width=5)
        for yy in (GY, GY - SC):
            d.line([(xd - 16, yy), (xd + 16, yy)], fill=YELLOW + (int(255 * al),), width=5)
        text(d, (xd + 30, GY - SC * 0.62), "高さ 634 m", 60, fill=YELLOW, ink_at="lm", alpha=al, stroke=6)
        tk = ch.at(8, "キョダイナ")
        k = pop(t, tk)
        text(d, (W / 2, 90), "巨大な日時計の棒", int(72 * k), ink_at="mm", alpha=ramp(t, tk, 0.2), stroke=7)
    else:
        tb = ch.at(6, "ボオオ")
        k = pop(t, tb)
        d.line([(GX, GY), (GX, GY - SC * k)], fill=(0, 0, 0, 255), width=16)
        d.line([(GX, GY), (GX, GY - SC * k)], fill=WHITE + (255,), width=9)
        text(d, (GX + 40, GY - SC * 0.75), "棒 1 本", 54, ink_at="lm", alpha=ramp(t, tb, 0.3), stroke=6)
        th = ch.at(6, "ヒドケエデス")
        text(d, (W / 2, 90), "日時計", int(80 * pop(t, th)), ink_at="mm", alpha=ramp(t, th, 0.2), stroke=7)
    return base, CR_SUN


# ---------------------------------------------------------------- 5. Eratosthenes
EC, ER, ANG = (1240, 920), 540, 7.2     # the earth's centre and radius (px); the angle (trivia.md)
_greek = None


def greek():
    global _greek
    if _greek is None:
        _greek = C.irasutoya("ancient_greece_man.png", 560)
    return _greek


_dark = None


def scene_erato(t, d):
    global _dark
    if _dark is None:
        _dark = C.dark_bg()
    base = _dark.copy()
    tz, tn, tc = ch.at(7, "ボオノ"), ch.at(7, "ナナテン"), ch.at(7, "チキュウノ")
    d.ellipse((EC[0] - ER, EC[1] - ER, EC[0] + ER, EC[1] + ER), fill=(33, 124, 159, 255), outline=(150, 180, 220, 255),
              width=5)
    for x in range(620, 1900, 100):             # sunlight: parallel rays from above
        d.line([(x, 50), (x, 150)], fill=SUN + (170,), width=4)
        d.polygon([(x, 164), (x - 10, 142), (x + 10, 142)], fill=SUN + (170,))
    text(d, (1870, 190), "太陽の光", 44, fill=SUN, anchor="ra", stroke=5)
    stick = 160
    for name, a in [("シエネ", 0.0), ("アレクサンドリア", -ANG)]:
        foot, top = pol(EC[0], EC[1], ER, a), pol(EC[0], EC[1], ER + stick, a)
        d.line([foot, top], fill=(0, 0, 0, 255), width=13)
        d.line([foot, top], fill=WHITE + (255,), width=7)
        if a == 0:
            text(d, (top[0] + 30, top[1] + 50), name, 48, ink_at="lm", stroke=5)
            text(d, (top[0] + 30, top[1] + 110), "影がない", 44, ink_at="lm", stroke=5, alpha=ramp(t, tz, 0.3))
            continue
        text(d, (foot[0] - 30, foot[1] + 40), name, 48, ink_at="rm", stroke=5)
        al = ramp(t, tz, 0.4)
        sh_end = pol(foot[0], foot[1], stick * math.tan(math.radians(ANG)), a - 90)
        d.line([foot, sh_end], fill=(0, 0, 0, int(255 * al)), width=10)                  # the stick's shadow
        d.line([(top[0], top[1] - 160), top, sh_end], fill=SUN + (int(255 * al),), width=4)  # the ray past the top
        col = RED if t < tc else WHITE
        an = ramp(t, tn, 0.2)
        r = 230
        d.pieslice((top[0] - r, top[1] - r, top[0] + r, top[1] + r), 90 - ANG, 90, fill=col + (int(255 * an),))
        text(d, (top[0] - 50, top[1] + 10), "7.2度", 64, fill=col, ink_at="rm", alpha=an, stroke=6)
    ac = ramp(t, tc, 0.4)
    if ac > 0:                                  # the same 7.2 degrees at the earth's centre (on 地球の大きさ)
        for a in (0.0, -ANG):
            C.dashed(d, EC, pol(EC[0], EC[1], ER, a), WHITE, 4, alpha=ac)
        d.pieslice((EC[0] - 400, EC[1] - 400, EC[0] + 400, EC[1] + 400), 270 - ANG, 270, fill=RED + (int(255 * ac),))
        text(d, (EC[0] - 70, EC[1] - 250), "7.2度 = 円の 1/50", 56, ink_at="rm", alpha=ac, stroke=6)
    g = greek()
    gx = 110
    base.alpha_composite(g, (gx, 360 + C.bob(t)))
    text(d, (gx + g.width / 2, 170), "エラトステネス", 56, ink_at="mm", stroke=6)
    text(d, (gx + g.width / 2, 250), "約 2,200 年前", 46, fill=PALE, ink_at="mm", stroke=5)
    return base, CR_IRA


# ---------------------------------------------------------------- the frame
def frame(t):
    lay, d = layer()
    if t < S1:
        base, cr = scene_day3d(t, d)
    elif t < S2:
        base, cr = scene_compass(t, d)
    elif t < S3:
        base, cr = scene_curve(t, d)
    elif t < S4:
        base, cr = scene_dial(t, d)
    elif t < S5:
        base, cr = scene_erato(t, d)
    else:
        base, cr = scene_dial(t, d, tower=True)
    C.subtitles(d, t, ch)
    C.credit_bar(d, cr)
    base.alpha_composite(lay)
    return base


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", type=float, default=0)
    ap.add_argument("--at", type=float, nargs="*")
    a = ap.parse_args()
    if a.at:
        (HERE / "out").mkdir(exist_ok=True)
        for x in a.at:
            frame(x).convert("RGB").save(HERE / "out" / f"at_{x:05.1f}.jpg", quality=85)
    elif a.stills:
        C.contact_sheet(frame, ch, HERE / "out" / "stills.jpg", step=a.stills)
    else:
        print(C.render(frame, ch, HERE / "candidates" / "ch02.mp4"))
