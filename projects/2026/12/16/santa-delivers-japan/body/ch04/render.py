"""Chapter 4 (サンタの道の長さ). Script: ../../script.md, section "4."; rules: ../STYLE.md.

    python3 render.py              # candidates/ch04.mp4
    python3 render.py --stills 2   # out/stills.jpg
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
from common import W, H, RED, YELLOW, HILITE, GREY, WHITE, PALE, DARK, text, ease, ramp, pop  # noqa: E402

ch = c.Chapter(4)
A = lambda i, k=None: ch.at(i, k)  # noqa: E731

# ---------------------------------------------------------------- the timeline (from the voice)
T_ROAD0, T_ROAD1 = A(1), A(1, "ナナキロメエトル") + 0.2      # the road is drawn while the voice says the number
T_EARTH0, T_MOON0, T_FROM0 = A(2), A(3), A(4)
T_CHART0, T_STEP0 = A(5), A(6, "トナリノ") - 0.4
T_KANTO0 = A(7) - 0.6
T_JAPAN0 = A(7, "ニホンジュウニ") - 1.0
T_HOUSE0 = A(8) - 0.3
T_FINAL = ch.end(8) - 1.0

LAPS = c.ROAD_KM / c.LAP_KM            # 4.925

# ---------------------------------------------------------------- cached pictures (drawn once)
JP = c.japan()
_jp = {}
_maps = {}


def flat(name, lon_c, lat_c, km):
    if name not in _maps:
        m = c.FlatMap(lon_c, lat_c, km)
        base = m.base()
        base.alpha_composite(m.children())
        _maps[name] = (m, base)
    return _maps[name]


def japan_scene(t, km_now=None, children=False, dim_road=False):
    m, base = flat("jp", JP.lon_c, JP.lat_c, 4500)
    if children:
        im = base.copy()
    else:
        im = m.base()
    d = ImageDraw.Draw(im, "RGBA")
    return m, im, d


_road_layers = {}


def road_layer(m, upto, width=2, alpha=0.9):
    """Santa's road on Japan from the start to square `upto`, as a transparent layer (cached by 600-square step)."""
    q = (upto // 1500) * 1500 if upto < len(c.route()[0]) - 1 else upto
    key = (q, width)
    if key not in _road_layers:
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        m.road(ImageDraw.Draw(lay, "RGBA"), upto=q, width=width, alpha=alpha)
        _road_layers.clear() if len(_road_layers) > 3 else None
        _road_layers[key] = lay
    return _road_layers[key]


def road_on(im, m, upto, width=2, alpha=0.9):
    n = len(c.route()[0]) - 1
    if upto >= n:
        upto = n
    lay = road_layer(m, upto, width, alpha)
    im.alpha_composite(lay)
    # the tail since the cached layer
    q = (upto // 1500) * 1500 if upto < n else upto
    if upto > q:
        d = ImageDraw.Draw(im, "RGBA")
        m.road(d, upto=upto, start=q, width=width, alpha=alpha)


# ---------------------------------------------------------------- the Earth wound round 4.92 times
_earth = {}


def earth_scene(prog):
    if "e" not in _earth:
        _earth["e"] = c.big_earth(cx=W / 2, cy=H / 2 - 10, r=400, lon0=137.0, lat0=20.0, lift=1.5)
    img, proj = _earth["e"]
    im = img.copy()
    d = ImageDraw.Draw(im, "RGBA")
    n = max(2, int(2600 * prog))
    inc = math.radians(62)
    pts = []
    for k in range(n):
        u = 2 * math.pi * LAPS * prog * k / (n - 1)
        om = 0.28 * u
        a = np.array([math.cos(om), math.sin(om), 0.0])
        b = np.array([-math.sin(om) * math.cos(inc), math.cos(om) * math.cos(inc), math.sin(inc)])
        v = math.cos(u) * a + math.sin(u) * b
        lat = math.degrees(math.asin(max(-1, min(1, v[2]))))
        lon = math.degrees(math.atan2(v[1], v[0]))
        x, y, seen = proj(lon, lat)
        pts.append((x, y) if seen else None)
    seg = []
    for p in pts + [None]:
        if p is None:
            if len(seg) >= 2:
                d.line(seg, fill=RED + (255,), width=8, joint="curve")
            seg = []
        else:
            seg.append(p)
    return im, d


# ---------------------------------------------------------------- Earth and Moon on one scale
_em = {}


def moon_scene(prog, t):
    if "m" not in _em:
        _em["m"] = c.earth_and_moon(ex=240.0, mx=1700.0, ey=520.0, lift=2.0)
    img, km_to_x = _em["m"]
    im = img.copy()
    d = ImageDraw.Draw(im, "RGBA")
    ey = 520
    x0, xm = km_to_x(0), km_to_x(c.MOON_KM) - 6.5
    # the whole way to the Moon, dotted
    for x in np.arange(x0, xm, 22):
        d.line((x, ey, min(x + 10, xm), ey), fill=(120, 130, 160, 200), width=3)
    x1 = km_to_x(c.ROAD_KM * prog)
    d.line((x0, ey, x1, ey), fill=RED + (255,), width=10)
    d.ellipse((x1 - 12, ey - 12, x1 + 12, ey + 12), fill=RED + (255,))
    text(d, (240, ey - 70), "地球", 52, anchor="mm", stroke=4)
    text(d, (1700, ey - 70), "月", 52, anchor="mm", stroke=4)
    return im, d, x1, ey


# ---------------------------------------------------------------- the chart
BINS = c.data("legs")["bins"]
LABELS = ["1.7 km まで", "1.7〜5 km", "5〜50 km", "50 km より長い"]
AXMAX = 150_000
X0, X1 = 520, 1760


def chart_scene(t, hi):
    """hi: which bar is HILITE (3 = the longest legs, 0 = the shortest); None = all grey."""
    im, d = c.canvas()
    text(d, (80, 120), "サンタの道を、区間の長さで分けた合計", 48, bold=True, stroke=3)
    for i, tk in enumerate([0, 50_000, 100_000, 150_000]):
        x = X0 + (X1 - X0) * tk / AXMAX
        d.line((x, 320, x, 820), fill=(87, 87, 94, 255), width=2)
        text(d, (x, 855), f"{tk:,}" + (" km" if tk == 150_000 else ""), 36, fill=PALE, anchor="mm")
    for i, b in enumerate(BINS):
        y = 340 + i * 125
        g = ramp(t, T_CHART0 + 0.5 + 0.18 * i, 0.9)
        w = (X1 - X0) * b["km"] / AXMAX * g
        col = HILITE if hi == i else GREY
        d.rectangle((X0, y, X0 + max(w, 0), y + 96), fill=col + (255,))
        text(d, (X0 - 24, y + 48), LABELS[i], 42, anchor="rm", bold=True, stroke=3)
        if g > 0.99:
            text(d, (X0 + w + 20, y + 48), f"{b['km']:,.0f} km", 42, anchor="lm", stroke=3)
    return im, d


def stat_card(d, t, a, big, small):
    """A number card top right (HILITE outline), popping in at time a."""
    u = ramp(t, a, 0.2)
    if u <= 0:
        return
    k = pop(t, a, 0.35)
    cx, cy, w, h = 1560, 170, 500 * k, 210 * k
    c.card(d, (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), alpha=u, outline=HILITE)
    text(d, (cx, cy - 20 * k), big, int(104 * k), anchor="mm", bold=True, alpha=u, stroke=4)
    text(d, (cx, cy + 66 * k), small, int(40 * k), fill=PALE, anchor="mm", alpha=u)


# ---------------------------------------------------------------- the close-up and the houses
I0, NSTEP = 4072, 62


def closeup_scene(t, upto):
    m, base = flat("close", 139.44, 35.71, 30)
    im = base.copy()
    d = ImageDraw.Draw(im, "RGBA")
    i = int(upto)
    frac = upto - i
    lon, lat, _, _ = c.route()
    m.road(d, upto=i, start=I0, width=9)
    x, y = m.xy(lon[i:i + 2], lat[i:i + 2])
    hx, hy = x[0] + (x[1] - x[0]) * frac, y[0] + (y[1] - y[0]) * frac
    d.line((x[0], y[0], hx, hy), fill=RED + (255,), width=9)
    s = c.santa(190)
    im.alpha_composite(s, (int(hx - s.width / 2 + 40), int(hy - s.height + 20 + c.bob(t, amp=5))))
    # a 1 km scale bar
    km = m.ppd / (111.32 * m.k)
    d.line((120, 880, 120 + km, 880), fill=WHITE + (255,), width=6)
    d.line((120, 868, 120, 892), fill=WHITE + (255,), width=6)
    d.line((120 + km, 868, 120 + km, 892), fill=WHITE + (255,), width=6)
    text(d, (120 + km / 2, 840), "1 km", 44, anchor="mm", stroke=4, bold=True)
    return im, d


HOUSES = [(0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (2, 1)]      # a grid of houses in a square


def house_pts():
    """The houses of two squares: points (x, y) and the square boxes."""
    boxes = [(190, 190, 890, 830), (1030, 190, 1730, 830)]
    pts = []
    for (bx0, by0, bx1, by1) in boxes:
        for gx, gy in HOUSES:
            pts.append((bx0 + 120 + gx * 230 + (35 if gy else 0), by0 + 140 + gy * 320 + (-10 if gx == 1 else 0)))
    return boxes, pts


def houses_scene(t):
    im, d = c.canvas()
    boxes, pts = house_pts()
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(lay)
    for (bx0, by0, bx1, by1) in boxes:
        ld.rectangle((bx0, by0, bx1, by1), fill=YELLOW + (40,), outline=YELLOW + (230,), width=4)
    im.alpha_composite(lay)
    hs = c.irasutoya("house_2f.png", 150)
    for (x, y) in pts:
        im.alpha_composite(hs, (int(x - hs.width / 2), int(y - hs.height / 2 + 30)))
    centres = [((b[0] + b[2]) / 2, (b[1] + b[3]) / 2) for b in boxes]
    # the road as it is: square centre to square centre
    t_line = A(8, "マンナカカラ")
    t_house = A(8, "イエオ")
    u = ramp(t, t_line, 0.9)
    la = 1.0 - ramp(t, t_house + 0.2, 0.5)
    if u > 0 and la > 0:
        (ax, ay), (bx, by) = centres
        d = ImageDraw.Draw(lay2 := Image.new("RGBA", (W, H), (0, 0, 0, 0)))
        d.line((ax, ay, ax + (bx - ax) * u, ay + (by - ay) * u), fill=RED + (int(255 * la),), width=10)
        for (px, py) in centres:
            d.ellipse((px - 14, py - 14, px + 14, py + 14), fill=RED + (int(255 * la),))
        im.alpha_composite(lay2)
        d = ImageDraw.Draw(im, "RGBA")
    # Santa visiting the houses one by one
    t1 = T_FINAL - 0.3
    n = len(pts)
    v = (t - t_house) / max(0.1, t1 - t_house)
    sx, sy = None, None
    if v > 0:
        ordr = [0, 1, 2, 5, 4, 3, 6, 7, 8, 11, 10, 9]
        path = [pts[i] for i in ordr]
        f = min(v, 1.0) * (len(path) - 1)
        k = min(int(f), len(path) - 2)
        fr = f - k
        seg = path[:k + 1] + [(path[k][0] + (path[k + 1][0] - path[k][0]) * fr,
                               path[k][1] + (path[k + 1][1] - path[k][1]) * fr)]
        d.line([(x, y + 40) for x, y in seg], fill=RED + (255,), width=7, joint="curve")
        sx, sy = seg[-1]
        s = c.irasutoya("santa_tonakai_sori.png", 190)
        im.alpha_composite(s, (int(sx - s.width / 2), int(sy - s.height + 10 + c.bob(t, amp=6))))
    return im, d


# ---------------------------------------------------------------- the frame
def counter_km(t):
    u = ease((t - T_ROAD0) / (T_ROAD1 - T_ROAD0))
    return c.ROAD_KM * u


def road_index(km):
    return c.order_at_km(min(km, c.route()[3][-1])) if km > 0 else 0


def mix(a, b, u):
    return Image.blend(a, b, min(max(u, 0), 1))


def frame(t: float):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    credit = c.credits(c.CREDIT_EARTH, c.CREDIT_ROUTE)
    n_last = len(c.route()[0]) - 1
    if t < T_EARTH0 + 0.3:
        # --- Japan: the question, then the road drawn all at once
        m, im, d = japan_scene(t)
        km = counter_km(t)
        road_on(im, m, n_last if km >= c.ROAD_KM else road_index(km), width=2)
        d = ImageDraw.Draw(im, "RGBA")
        c.legend(od, children=False)
        if t > T_ROAD0 - 0.4:
            c.road_counter(od, km, alpha=ramp(t, T_ROAD0 - 0.4, 0.4))
        qa = 1.0 - ramp(t, A(0, "ナンキロメエトルニ") + 1.0, 0.5) if t < T_ROAD0 else 0.0
        if qa > 0:
            c.mysteries(od, answers={1: "小笠原諸島の母島"}, highlight=2, alpha=min(qa, ramp(t, 0.0, 0.5)))
        if t >= T_EARTH0 - 0.1:
            pass
        credit = c.credits(c.CREDIT_EARTH, c.CREDIT_ROUTE)
        if t >= T_EARTH0:
            e, _ = earth_scene(0.0001)
            im = mix(im, e.copy(), (t - T_EARTH0) / 0.3)
    elif t < T_MOON0:
        # --- the Earth wound 4.92 times
        prog = ease((t - T_EARTH0 - 0.2) / (A(3) - T_EARTH0 - 1.0))
        im, d = earth_scene(max(prog, 0.0001))
        laps = LAPS * prog
        text(od, (W / 2, 120), "サンタの道の長さ", 48, anchor="mm", fill=PALE, stroke=3)
        u = ramp(t, A(2, "オヨソ"), 0.3)
        if u > 0:
            k = pop(t, A(2, "オヨソ"), 0.35)
            c.card(od, (1180, 400, 1800, 640), alpha=u, outline=RED)
            text(od, (1490, 480), "地球を", 44, anchor="mm", fill=PALE, alpha=u)
            text(od, (1490, 575), f"{laps:.2f} 周", int(108 * k), anchor="mm", bold=True, alpha=u, stroke=4)
        credit = c.credits(c.CREDIT_EARTH, c.CREDIT_ROUTE)
    elif t < T_FROM0:
        # --- the Earth and the Moon to one scale
        prog = ease((t - T_MOON0 - 0.3) / 2.2)
        im, d, x1, ey = moon_scene(prog, t)
        text(od, (W / 2, 150), "サンタの道を、まっすぐ月へ向けると", 52, anchor="mm", stroke=4, fill=WHITE,
             alpha=ramp(t, T_MOON0 + 0.1, 0.4))
        ua = ramp(t, A(3, "ハンブンホドデス") - 0.4, 0.4)
        if ua > 0:
            text(od, (x1, ey + 90), "197,367 km", 56, anchor="mm", fill=RED, alpha=ua, bold=True, stroke=4)
            text(od, (x1 + 330, ey + 175), "月までのおよそ半分", 52, anchor="mm", alpha=ua, bold=True, stroke=4)
        credit = c.credits(c.CREDIT_MOON, c.CREDIT_EARTH)
    elif t < T_CHART0 - 0.1:
        # --- where does the length come from: the few very long legs
        m, im, d = japan_scene(t)
        road_on(im, m, n_last, width=2, alpha=0.35)
        d = ImageDraw.Draw(im, "RGBA")
        legs = c.data("legs")["longest"]
        k = ramp(t, T_FROM0 + 0.5, 0.8)
        for lg in legs[:3]:
            (x0, y0), (x1, y1) = [tuple(float(v) for v in m.xy(*p)) for p in (lg["from"], lg["to"])]
            d.line((x0, y0, x0 + (x1 - x0) * k, y0 + (y1 - y0) * k), fill=RED + (255,), width=7)
        c.legend(od, children=False)
        c.road_counter(od, c.ROAD_KM)
        if t > A(4, "オガサワラエノ"):
            px, py = [float(v) for v in m.xy(142.16, 26.64)]
            u = ramp(t, A(4, "オガサワラエノ"), 0.3)
            text(od, (px + 40, py - 130), "小笠原諸島", 52, anchor="lm", bold=True, stroke=5, alpha=u)
        credit = c.credits(c.CREDIT_EARTH, c.CREDIT_ROUTE)
    elif t < T_STEP0 + 0.8:
        # --- the chart
        hi = None
        if t > A(5, "ゴジュッキロメエトルオ"):
            hi = 3
        if t > A(6, "ナナワリワ") - 0.3:
            hi = 0
        im, d = chart_scene(t, hi)
        if t > A(5, "ナナパアセントデス") - 0.4 and t < A(6, "ナナワリワ") - 0.3:
            stat_card(od, t, A(5, "ナナパアセントデス") - 0.4, "1.7 %", "50 km より長い区間")
        if t >= A(6, "ナナワリワ") - 0.3:
            stat_card(od, t, A(6, "ナナワリワ") - 0.3, "7割", "1.7 km までの区間")
        credit = c.credits(c.CREDIT_CENSUS, c.CREDIT_ROUTE)
        if t > T_STEP0:
            cl, _ = closeup_scene(t, 0)
            im = mix(im, cl, (t - T_STEP0) / 0.8)
            d = ImageDraw.Draw(im, "RGBA")
    elif t < T_HOUSE0:
        # --- the one-step close-up, zooming out to all of Japan
        if t < T_KANTO0 + 0.7:
            u = ease((t - T_STEP0 - 0.8) / (T_KANTO0 - T_STEP0 - 0.8))
            im, d = closeup_scene(t, I0 + (NSTEP * u))
            if t > T_KANTO0:
                _, kb = flat("kanto", 139.7, 35.9, 420)
                im = mix(im, kb.copy(), (t - T_KANTO0) / 0.7)
        elif t < T_JAPAN0 + 0.7:
            _, kb = flat("kanto", 139.7, 35.9, 420)
            im = kb.copy()
            if t > T_JAPAN0:
                _, jb = flat("jp", JP.lon_c, JP.lat_c, 4500)
                im = mix(im, jb.copy(), (t - T_JAPAN0) / 0.7)
        else:
            _, im = flat("jp", JP.lon_c, JP.lat_c, 4500)
            im = im.copy()
        d = ImageDraw.Draw(im, "RGBA")
        if t > T_KANTO0 + 0.4:
            c.legend(od, road=False)
        ua = ramp(t, A(7, "ジュウ") - 0.3, 0.3)
        if ua > 0:
            k = pop(t, A(7, "ジュウ") - 0.3, 0.35)
            c.card(od, (1060, 380, 1800, 660), alpha=ua, outline=YELLOW)
            text(od, (1430, 450), "子どものいるマス", 48, anchor="mm", alpha=ua, bold=True)
            text(od, (1430, 565), "127,058個", int(112 * k), anchor="mm", fill=YELLOW, alpha=ua, bold=True, stroke=4)
        credit = c.credits(c.CREDIT_EARTH, c.CREDIT_CENSUS)
    else:
        # --- squares and houses
        im, d = houses_scene(t)
        if t < T_HOUSE0 + 0.4:
            _, jb = flat("jp", JP.lon_c, JP.lat_c, 4500)
            im = mix(jb.copy(), im, (t - T_HOUSE0) / 0.4)
            d = ImageDraw.Draw(im, "RGBA")
        if t >= T_FINAL:
            ua = ramp(t, T_FINAL, 0.35)
            im = Image.blend(im, Image.new("RGBA", (W, H), DARK + (255,)), 1.0 * ua)
            c.mysteries(od, answers={1: "小笠原諸島の母島"}, highlight=2, alpha=ua, veil=False)
            ka = ramp(t, T_FINAL + 0.35, 0.2)
            if ka > 0:
                _fill_answer(od, t, T_FINAL + 0.35)
        credit = c.credits(c.CREDIT_IRASUTOYA, c.CREDIT_ROUTE)
    im.alpha_composite(ov)
    d = ImageDraw.Draw(im, "RGBA")
    c.subtitles(d, t, ch)
    c.credit_bar(d, credit)
    return im


def _fill_answer(d, t, a):
    """Fill the 2nd mystery's answer box with 197,367 km (popping once)."""
    y = 230 + 160
    ans = "197,367 km"
    k = pop(t, a, 0.4)
    bw = max(230, c.font(46).getlength(ans) + 60) * k
    x1 = W - 330
    d.rounded_rectangle((x1 - bw, y + 22, x1, y + 106), 12, fill=(14, 28, 25, 255), outline=RED + (255,), width=4)
    text(d, (x1 - bw / 2, y + 66), ans, int(46 * k), anchor="mm", bold=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", type=float)
    a = ap.parse_args()
    if a.stills:
        print(c.contact_sheet(frame, ch, HERE / "out" / "stills.jpg", a.stills))
    else:
        print(c.render(frame, ch, HERE / "candidates" / "ch04.mp4"))


if __name__ == "__main__":
    main()
