"""Chapter 3 of the body (../../script.md, ## 3.). Rules: ../STYLE.md. Shared parts: ../common.py (read only).

usage (from this folder, under the caps in STYLE.md):
  python render.py              -> candidates/ch03.mp4
  python render.py --stills 2   -> out/stills.jpg (one frame every 2 s)

Scenes (the line numbers are ch.lines):
  journey  lines 0-4   map. The window starts on the tower and rides out along the white dashes to the ridge in
                       ときがわ町 (65 km); then it rides back with the red tip as the clock runs 6:50 -> 7:29, closing in
                       as the tip nears the city. The four stations are grey until named, then white.
  wards    lines 5-6   map, a fixed window on the north of the 23 wards (a wider, still window after the close end of
                       the journey): the path so far as a thin white line, the wards light up where the tip enters
                       them as they are named, the clock runs on to 8:03 (台東区).
  card     lines 7-8   the card of 634 m: first announced about 610 m, 2009 made 634 m after 武蔵 (6 3 4 = む さ し).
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

ch = C.Chapter(3)
K = C.kanto()
TOWER = C.SKYTREE
HILL = K.tip(410.0)                              # the tip at 6:50 (the ridge in ときがわ町, 65 km)

MAP_CREDIT = C.credits(C.CREDIT_GSI, C.CREDIT_TOWER, C.CREDIT_SUN, C.CREDIT_TERRAIN)
CARD_CREDIT = C.credits("高さの由来: 東京スカイツリー公式サイト", "イラスト: いらすとや")

T_WARDS = ch.at(5) - 0.25                       # the cut from the journey to the wards
T_CARD = ch.at(7) - 0.25                        # the cut to the card
T_RACE = ch.at(2) + 0.4                         # the tip starts back

STATIONS = [("毛呂駅", 3, "モロエキオ", "above"), ("志木駅", 3, "シキエキオ", "below"),
            ("西ケ原駅", 4, "ニシガハラエキ", "above"), ("田端駅", 4, "タバタエキ", "below")]
WARDS = [("和光市", "埼玉県", 5, "サイタマケンカラ", "above"), ("板橋区", None, 5, "イタバシク", "below"),
         ("北区", None, 5, "キタク", "above"), ("荒川区", None, 5, "アラカワクト", "below"),
         ("台東区", None, 6, "タイトオクニ", "above")]


def P_ll(key):
    return C.PLACES[key]["lon"], C.PLACES[key]["lat"]


def _tip_track():
    """The research's minute points (winter_minutes.json, via K.tip at whole minutes) with the stations of
    places.json put in as points of the path at their own pass times: near the ridges the tip jumps kilometres in a
    minute, so a straight line between minutes misses the real station (毛呂駅 by about 2 km)."""
    pts = {float(m): K.tip(float(m)) for m in range(410, 600)}
    for key, *_ in STATIONS:
        pts[float(C.PLACES[key]["jst_min"])] = P_ll(key)
    ms = sorted(pts)
    return np.array(ms), np.array([pts[m][0] for m in ms]), np.array([pts[m][1] for m in ms])


_TM, _TLON, _TLAT = _tip_track()


def tip_at(jm):
    """The tip (lon, lat) at a fractional minute, through the stations at their pass times."""
    return float(np.interp(jm, _TM, _TLON)), float(np.interp(jm, _TM, _TLAT))


# the clock (jst minutes) against the narration: the tip is at each station when its time is said
KEYS = [(0.0, 410.0), (T_RACE, 410.0),
        (ch.at(3, "サンプン"), C.PLACES["毛呂駅"]["jst_min"]),
        (ch.at(3, "ハップンニワ"), C.PLACES["志木駅"]["jst_min"]),
        (ch.at(4, "ハップン") + 0.1, C.PLACES["西ケ原駅"]["jst_min"]),
        (ch.at(4, "キュウフン") + 0.1, C.PLACES["田端駅"]["jst_min"]),
        (T_WARDS, 452.0),
        (ch.at(6, "ハチジゴロ"), 480.0),
        (ch.at(6, "タイトオクニ"), C.PLACES["台東区"]["jst_min"]),
        (999.0, C.PLACES["台東区"]["jst_min"])]


def jst(t):
    return float(np.interp(t, [k[0] for k in KEYS], [k[1] for k in KEYS]))


def km_between(a, b):
    lo1, la1 = map(math.radians, a)
    lo2, la2 = map(math.radians, b)
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 2 * 6371.0 * math.asin(math.sqrt(h))


def lerp(a, b, u):
    return a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u


PATH_MINS = np.union1d(np.arange(410.0, 484.0, 0.2), _TM[_TM < 484.0])
PATH = [tip_at(float(m)) for m in PATH_MINS]


def ride_window(tip):
    """The journey's window from the tip: wide while the tip is far, closing in as it nears; the tower is in view
    once the tip is nearer than half the window."""
    d = km_between(TOWER, tip)
    w = min(40.0, max(12.0, 1.1 * d + 9.0))
    off = min(d / 2, w * 0.25)
    return lerp(tip, TOWER, off / d if d > 0 else 0), w


def path_line(d, P, upto, alpha=0.55, width=4):
    pts = [P(*ll) for m, ll in zip(PATH_MINS, PATH) if m <= upto] + [P(*tip_at(upto))]
    if len(pts) > 1:
        d.line(pts, fill=(255, 255, 255, int(255 * alpha)), width=width, joint="curve")


def tip_dot(d, P, jm):
    trail = [P(*tip_at(max(jm - k * 0.5, 410.0))) for k in range(6)]
    for k in range(len(trail) - 1, 0, -1):
        d.line([trail[k], trail[k - 1]], fill=C.RED + (int(200 * (1 - k / 6)),), width=14)
    x, y = P(*tip_at(jm))
    d.ellipse((x - 16, y - 16, x + 16, y + 16), fill=C.RED + (255,), outline=(0, 0, 0, 255), width=5)


def distance_readout(d, km, alpha=1.0):
    """Under the clock: how far the tip is from the tower (yellow: distance)."""
    C.text(d, (C.W - 60, 300), "影の先までの距離", 36, anchor="ra", alpha=alpha, stroke=5)
    C.text(d, (C.W - 60, 395), f"{km:.1f} km", 80, fill=C.YELLOW, anchor="ra", alpha=alpha, stroke=7)


def tower_label(d, P, side="below"):
    x, y = P(*TOWER)
    C.tower_mark(d, P, label=False)
    if side == "below":
        C.text(d, (x, y + 34), "東京スカイツリー", 46, ink_at="mt", stroke=6)
    else:
        C.text(d, (x - 30, y - 4), "東京スカイツリー", 46, ink_at="rm", stroke=6)


# ---------------------------------------------------------------- scene 1: the journey out and back
def journey(t, d):
    jm = jst(t)
    tip = tip_at(jm)
    t_out0, t_out1 = ch.at(1, "スカイツリイノ"), ch.at(1, "ゴキロサキ")
    u = C.ease((t - t_out0) / (t_out1 - t_out0))                       # riding out along the dashes
    if t < T_RACE:
        c_hill, w_hill = ride_window(HILL)
        centre = lerp(TOWER, c_hill, u)
        w = 30.0 + (w_hill - 30.0) * u - 1.5 * C.ease(t / 6.0) * (1 - u)
    else:
        centre, w = ride_window(tip)
    bg, P, _ = K.view(centre, w)
    st = P(*TOWER)
    # the geometric shadow: white dashes from the tower to the tip
    if t < T_RACE:
        u2 = C.ease((t - t_out0 + 0.2) / (t_out1 - t_out0))
        if u2 > 0:
            C.dashed(d, st, lerp(st, P(*HILL), u2), C.WHITE, 8)
    else:
        path_line(d, P, jm)
        C.dashed(d, st, P(*tip), C.WHITE, 8)
    # the ridge and 65 km
    th = ch.at(1, "サイタマケン")
    if t >= th:
        a = C.ramp(t, th, 0.3) * (1 - C.ramp(t, T_RACE + 2.0, 0.6))
        C.place(d, P, "ときがわ町の尾根", label="埼玉県ときがわ町の山", alpha=a, side="below")
    tk = t_out1 - 0.1
    if tk <= t < T_RACE + 1.5:
        hx, hy = P(*HILL)
        a = C.ramp(t, tk, 0.25) * (1 - C.ramp(t, T_RACE + 0.6, 0.5))
        C.text(d, (hx + 40, hy - 40), "65 km", int(92 * C.pop(t, tk)), fill=C.YELLOW, anchor="ls", alpha=a, stroke=7)
    # the stations: grey until named, then white (popping once)
    if t >= T_RACE:
        for key, li, kana, side in STATIONS:
            tn = ch.at(li, kana)
            x, y = P(*P_ll(key))
            if not (-200 < x < C.W + 200 and -100 < y < C.H + 100):
                continue
            if t < tn:
                C.place(d, P, key, colour=C.GREY, alpha=0.9 * C.ramp(t, T_RACE, 0.5), size=40, side=side)
            else:
                C.place(d, P, key, size=int(46 * C.pop(t, tn)), side=side)
    tower_label(d, P)
    if t >= T_RACE:
        tip_dot(d, P, jm)
        distance_readout(d, km_between(TOWER, tip), alpha=C.ramp(t, T_RACE, 0.4))
    if t >= ch.at(1):
        C.clock_label(d, jm, alpha=C.ramp(t, ch.at(1, "ゴゼン") - 0.2, 0.3))
    return bg


# ---------------------------------------------------------------- scene 2: the wards of the north
def wards(t, d):
    jm = jst(t)
    tip = tip_at(jm)
    u = (t - T_WARDS) / (T_CARD - T_WARDS)
    bg, P, _ = K.view((139.74, 35.748), 26.0 - 2.0 * C.ease(u))
    path_line(d, P, jm, alpha=0.7, width=5)
    C.dashed(d, P(*TOWER), P(*tip), C.WHITE, 8)
    for key, label, li, kana, side in WARDS:
        tn = ch.at(li, kana)
        if t >= tn:
            C.place(d, P, key, label=label, size=int(54 * C.pop(t, tn)), side=side)
    tower_label(d, P, side="left")
    tip_dot(d, P, jm)
    C.clock_label(d, jm)  # noqa
    distance_readout(d, km_between(TOWER, tip))
    return bg


# ---------------------------------------------------------------- scene 3: the card of 634 m
SAMURAI = C.irasutoya("kenjutsu_samurai_man.png", 320)


def card(t, d, lay):
    C.card(d, (90, 90, C.W - 90, 930))
    a7 = C.ramp(t, T_CARD, 0.4)
    C.text(d, (170, 200), "東京スカイツリーの高さ", 56, alpha=a7, ink_at="lm")
    # 634 m: in place from the first line, not moving afterwards
    C.text(d, (170, 680), "634 m", 170, alpha=a7, ink_at="lm")
    tq = ch.at(7, "ワケデワアリマセン")
    tf = ch.at(8, "オヨソ")
    if tq <= t < tf:
        C.question(d, 760, 760, t, tq, 170)
    # first announced: about 610 m (grey)
    if t >= tf:
        a = C.ramp(t, tf, 0.3)
        C.text(d, (170, 340), "最初の発表", 44, fill=C.GREY, alpha=a, ink_at="lm")
        C.text(d, (430, 340), "約 610 m", 92, fill=C.GREY, alpha=a, ink_at="lm")
    # 2009: the arrow from 610 to 634 (the year in yellow: time)
    ty = ch.at(8, "ニセン")
    if t >= ty:
        a = C.ramp(t, ty, 0.3)
        g = C.ease((t - ty) / 0.5)
        x = 300
        d.line([(x, 410), (x, 410 + 110 * g)], fill=C.WHITE + (int(255 * a),), width=10)
        if g > 0.95:
            d.polygon([(x - 26, 515), (x + 26, 515), (x, 552)], fill=C.WHITE + (int(255 * a),))
        C.text(d, (360, 480), "2009年に決定", 56, fill=C.YELLOW, alpha=a, ink_at="lm")
    # 6 3 4 = む さ し, and a samurai for 武蔵
    tm = ch.at(8, "ムサシニ")
    if t >= tm:
        a = C.ramp(t, tm, 0.3)
        C.text(d, (1395, 200), "昔の国の名前「武蔵」", 52, alpha=a, ink_at="mm")
        for k, (n, kana) in enumerate(zip("634", "むさし")):
            x = 1160 + k * 235
            C.text(d, (x, 370), n, 190, alpha=a, ink_at="mm")
            C.text(d, (x, 520), kana, int(130 * C.pop(t, tm + 0.15 * k)), fill=C.RED,
                   alpha=C.ramp(t, tm + 0.15 * k, 0.2), ink_at="mm")
        im = SAMURAI.copy()
        if a < 0.99:
            im.putalpha(im.getchannel("A").point(lambda v: int(v * a)))
        lay.alpha_composite(im, (1395 - im.width // 2, 600 + C.bob(t)))


def frame(t):
    lay = Image.new("RGBA", (C.W, C.H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    if t < T_WARDS:
        base = journey(t, d).convert("RGBA")
        credit = MAP_CREDIT
    elif t < T_CARD:
        base = wards(t, d).convert("RGBA")
        credit = MAP_CREDIT
    else:
        base = C.dark_bg()
        card(t, d, lay)
        credit = CARD_CREDIT
    C.subtitles(d, t, ch)
    C.credit_bar(d, credit)
    base.alpha_composite(lay)
    return base


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", type=float, default=0)
    a = ap.parse_args()
    if a.stills:
        C.contact_sheet(frame, ch, HERE / "out" / "stills.jpg", step=a.stills)
    else:
        print(C.render(frame, ch, HERE / "candidates" / "ch03.mp4"))
