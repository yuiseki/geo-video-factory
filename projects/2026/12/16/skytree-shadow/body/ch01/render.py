"""Chapter 1 of the body (../../script.md, ## 1.). Rules: ../STYLE.md. Shared parts: ../common.py (read only).

usage (from this folder, under the caps in STYLE.md):
  python render.py              -> candidates/ch01.mp4
  python render.py --stills 2   -> out/stills.jpg (one frame every 2 s)

Scenes (times from the narration, out/ch01/lines.json):
  day3d    3D from above at 11:40 (the sun due south), slow push; on 1,060 the white dashes from the foot to the
           tip and "1,060 m" (the reveal: no motion after it)
  noon     chart: the noon shadows of the solstices and the equinox; then the 7.7x card (the reveal)
  ring     diagram: the Yamanote ring (30 dots), one gap; bars: the shadow 1,060 m vs a gap of about 1.15 km
  north    back to the 3D, closer: the shadow runs due north across Sumida; a red ring at the tip
  burj     photo of Burj Khalifa, full frame, slow push
  heights  chart: heights 634 / 828 m, then the winter noon shadows 1,060 / 940 m (the order reversed)
  section  cross-section: Tokyo (sun 30.9 deg) and Dubai (sun 41.4 deg) at noon, the same scale
  card     the card: the height alone does not decide the shadow's length
"""
import argparse
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import common as C  # noqa: E402

ch = C.Chapter(1)
W, H = C.W, C.H
NOON = 11 * 60 + 40                       # the sun due south at the tower on 2026-12-22 (noon_az 179.96 deg)
NOON_LEN = C.SUMMARY["winter"]["noon_len_634"]        # 1,060 m
SUMMER_LEN = C.SUMMARY["summer"]["noon_len_634"]      # 138 m
EQUINOX_LEN = C.SUMMARY["equinox"]["noon_len_634"]    # 459 m
NOON_ALT = C.SUMMARY["winter"]["noon_app_alt"]        # 30.9 deg
BURJ_H, BURJ_ALT, BURJ_LEN = 828.0, 41.4, 940.0       # findings.md (trial/compare.py), CTBUH
PHOTO = "burj_khalifa_dubai_skyline_reckmann.jpg"
CREDIT_PHOTO = "写真: Tim Reckmann / Wikimedia Commons (CC BY 2.0、切り抜き)"
CREDIT_BURJ = "ブルジュ・ハリファの高さ: CTBUH"
CREDIT_YAMANOTE = "山手線: 1 周 34.5 km、30 駅 (JR 東日本)"

# cut points (a cut starts a little before its first line)
T_NOON = ch.at(3) - 0.15
T_RING = ch.at(5) - 0.15
T_NORTH = ch.at(6) - 0.15
T_BURJ = ch.at(7) - 0.15
T_HEIGHTS = ch.at(7, "スカイツリイヨリ") - 0.25
T_SECTION = ch.at(8) - 0.15
T_CARD = ch.at(8, "カゲノ") - 0.2

# ---------------------------------------------------------------- the 3D city from above (opening/render.sh: camera)
GZ = 38.61                                 # the tower's foot on the ellipsoid (opening/prep.py)


def cam_px(e, n, z=GZ, target=(0.0, 450.0, GZ), az=170.0, el=60.0, dist=3000.0, lens=35.0):
    """A point of the scene (m east, m north of the tower, z) in the pixels of out/sun3d_day (Blender's camera:
    sun3d_blender.py places it at az/el/dist from the target, 35 mm lens, 36 mm sensor across)."""
    a, b = math.radians(az), math.radians(el)
    pos = (target[0] + math.sin(a) * math.cos(b) * dist, target[1] + math.cos(a) * math.cos(b) * dist,
           target[2] + math.sin(b) * dist)
    f = [target[i] - pos[i] for i in range(3)]
    fl = math.sqrt(sum(v * v for v in f)); f = [v / fl for v in f]
    r = [f[1], -f[0], 0.0]; rl = math.hypot(r[0], r[1]); r = [v / rl for v in r]
    u = [r[1] * f[2] - r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1] - r[1] * f[0]]
    v = [e - pos[0], n - pos[1], z - pos[2]]
    x, y, zz = (sum(v[i] * w[i] for i in range(3)) for w in (r, u, f))
    fx = lens / 36 * W
    return W / 2 + fx * x / zz, H / 2 - fx * y / zz


DAY = C.city("day").at(NOON).convert("RGBA")
FOOT = cam_px(0, 0)
TIP = cam_px(0, NOON_LEN)
BG = C.dark_bg()


def zoomed(z, cx, cy):
    """(image, map from DAY's pixels to the frame's) for C.zoom_crop(DAY, z, cx, cy)."""
    img = C.zoom_crop(DAY, z, cx, cy)
    return img.copy(), (lambda p: (cx + (p[0] - cx) * z, cy + (p[1] - cy) * z))


def shadow_line(d, M, u, alpha=1.0, label_alpha=0.0, label_size=1.0):
    """The geometric shadow at 11:40: white dashes from the foot toward the tip (u: 0..1 drawn), "1,060 m"."""
    f, tp = M(FOOT), M(TIP)
    end = (f[0] + (tp[0] - f[0]) * u, f[1] + (tp[1] - f[1]) * u)
    if u > 0.01:
        C.dashed(d, f, end, C.WHITE, 8, alpha=alpha)
    if label_alpha > 0.01:
        mx, my = (f[0] + tp[0]) / 2, (f[1] + tp[1]) / 2
        C.text(d, (mx + 50, my), "影の長さ", 52, alpha=label_alpha, stroke=6, ink_at="lb")
        C.text(d, (mx + 50, my + 14), "1,060 m", int(110 * label_size), fill=C.YELLOW, alpha=label_alpha,
               stroke=7, ink_at="lt")


def scene_day3d(d, t):
    u = C.ease(t / T_NOON)
    img, M = zoomed(1.0 + 0.35 * u, 960, 560)
    C.clock_label(d, NOON, alpha=C.ramp(t, 0.3, 0.5))
    tr = ch.at(2, "セン") - 0.4
    if t >= tr:
        shadow_line(d, M, C.ease((t - tr) / 0.6), label_alpha=C.ramp(t, tr + 0.4, 0.2),
                    label_size=C.pop(t, tr + 0.4))
    return img


def scene_north(d, t):
    a = T_NORTH
    u = C.ease((t - a) / (T_BURJ - a))
    img, M = zoomed(1.45 + 0.15 * u, 975, 470)
    C.clock_label(d, NOON)
    shadow_line(d, M, 1.0, label_alpha=1.0)
    f, tp = M(FOOT), M(TIP)
    tn = ch.at(6, "マキタニ") - 0.1                       # due north: an arrow beside the line, along it
    if t >= tn:
        al = C.ramp(t, tn, 0.3)
        dx, dy = tp[0] - f[0], tp[1] - f[1]
        L = math.hypot(dx, dy); ux, uy = dx / L, dy / L
        mx, my = f[0] + dx * 0.62 + uy * 150, f[1] + dy * 0.62 - ux * 150
        p0 = (mx - ux * 80, my - uy * 80)
        p1 = (mx + ux * 80, my + uy * 80)
        d.line([p0, p1], fill=(0, 0, 0, int(220 * al)), width=14)
        d.line([p0, p1], fill=C.WHITE + (int(255 * al),), width=7)
        hx, hy = p1[0] + ux * 26, p1[1] + uy * 26
        d.polygon([(hx, hy), (p1[0] - uy * 18, p1[1] + ux * 18), (p1[0] + uy * 18, p1[1] - ux * 18)],
                  fill=C.WHITE + (int(255 * al),), outline=(0, 0, 0, int(220 * al)))
        C.text(d, (mx - 34, my), "真北", 52, alpha=al, stroke=6, ink_at="rm")
    ts = ch.at(6, "スミダクノ") - 0.1
    if t >= ts:
        C.text(d, (1600, 700), "墨田区", 64, alpha=C.ramp(t, ts, 0.3), stroke=7, ink_at="mm")
    tr = ch.at(6, "ヒトエキブンモ") - 0.1
    if t >= tr:
        C.ring(d, tp[0], tp[1], 44 * C.pop(t, tr), alpha=C.ramp(t, tr, 0.12))
    return img


# ---------------------------------------------------------------- charts and cards
def title(d, s, alpha=1.0):
    C.text(d, (120, 150), s, 56, alpha=alpha, ink_at="lm")


def scene_noon(d, t):
    t_sum, t_eq, t_x = ch.at(3, "ヒャク") - 0.3, ch.at(3, "ヨンヒャク") - 0.3, ch.at(4, "ナナテン") - 0.2
    title(d, "スカイツリーの正午の影の長さ")
    talk = "summer" if t < t_eq else "equinox" if t < ch.at(4) - 0.1 else "both"
    rows = [("冬至", NOON_LEN, C.YELLOW if talk == "both" else C.GREY, 1.0),
            ("春分", EQUINOX_LEN, C.YELLOW if talk == "equinox" else C.GREY, C.ramp(t, t_eq, 0.6)),
            ("夏至", SUMMER_LEN, C.YELLOW if talk in ("summer", "both") else C.GREY, C.ramp(t, t_sum, 0.6))]
    if talk == "both":
        rows[1] = ("春分", EQUINOX_LEN, C.GREY, 1.0)
    x, y, w, rh, lw = 120, 250, 1680, 120, 220
    for k, (label, v, col, g) in enumerate(rows):
        if g <= 0.001:
            continue
        yy = y + k * rh
        C.text(d, (x + lw - 30, yy + rh / 2), label, 56, alpha=min(1.0, g * 3), ink_at="rm")
        bw = max(2.0, (w - lw - 260) * v / 1100 * g)
        d.rectangle((x + lw, yy + 18, x + lw + bw, yy + rh - 18), fill=col + (255,))
        C.text(d, (x + lw + bw + 24, yy + rh / 2), f"{v:,.0f} m", 56, fill=col, alpha=g, ink_at="lm")
    if t >= t_x:                                          # the reveal: the card pops once, then stays still
        k = C.pop(t, t_x, 0.35)
        al = C.ramp(t, t_x, 0.15)
        C.card(d, (560, 650, 1360, 900), al)
        C.text(d, (W / 2, 730), "冬至の影は 夏至の影の", 44, alpha=al, ink_at="mm")
        C.text(d, (W / 2, 835), "7.7 倍", int(130 * k), fill=C.YELLOW, alpha=al, ink_at="mm")


def scene_ring(d, t):
    t_ring, t_gap, t_bar, t_same = (ch.at(5, "ヤマノテセンノ") - 0.2, ch.at(5, "エキト") - 0.2,
                                    ch.at(5, "ヘエキンノ") - 0.2, ch.at(5, "ホボ") - 0.1)
    cx, cy, R = 470, 470, 290
    al = C.ramp(t, t_ring, 0.4)
    if al > 0.01:
        d.ellipse((cx - R, cy - R, cx + R, cy + R), outline=C.WHITE + (int(200 * al),), width=8)
        for k in range(30):
            a = 2 * math.pi * k / 30 - math.pi / 2
            px, py = cx + R * math.cos(a), cy + R * math.sin(a)
            d.ellipse((px - 11, py - 11, px + 11, py + 11), fill=C.WHITE + (int(255 * al),),
                      outline=(0, 0, 0, int(255 * al)), width=3)
        C.text(d, (cx, cy - 30), "山手線", 64, alpha=al, ink_at="mm")
        C.text(d, (cx, cy + 50), "30 駅", 48, alpha=al, ink_at="mm")
        C.text(d, (cx, cy + 115), "1 周 34.5 km", 48, fill=C.YELLOW, alpha=al, ink_at="mm")
    ga = C.ramp(t, t_gap, 0.4)
    if ga > 0.01:                                         # one gap between two stations, at the top right
        a0, a1 = -90 + 12 * 1, -90 + 12 * 2
        d.arc((cx - R - 3, cy - R - 3, cx + R + 3, cy + R + 3), a0, a1, fill=C.YELLOW + (int(255 * ga),), width=22)
        for a in (a0, a1):
            ar = math.radians(a)
            px, py = cx + R * math.cos(ar), cy + R * math.sin(ar)
            d.ellipse((px - 13, py - 13, px + 13, py + 13), fill=C.WHITE + (int(255 * ga),),
                      outline=(0, 0, 0, int(255 * ga)), width=3)
    # the bars: the shadow (already said) from the start, the gap when 平均 is said
    x0 = 900
    unit = 700 / 1200
    C.text(d, (x0, 300), "冬至の正午の影", 48, ink_at="lm")
    d.rectangle((x0, 340, x0 + NOON_LEN * unit, 420), fill=C.YELLOW + (255,))
    C.text(d, (x0 + NOON_LEN * unit + 20, 380), "1,060 m", 52, fill=C.YELLOW, ink_at="lm")
    ba = C.ramp(t, t_bar, 0.6)
    if ba > 0.01:
        C.text(d, (x0, 530), "山手線の駅と駅の間 (平均)", 48, alpha=min(1, ba * 2), ink_at="lm")
        gw = 1150 * unit * ba
        d.rectangle((x0, 570, x0 + gw, 650), fill=C.GREY + (255,))
        C.text(d, (x0 + gw + 20, 610), "約 1.15 km", 52, fill=C.GREY, alpha=ba, ink_at="lm")
    sa = C.ramp(t, t_same, 0.3)
    if sa > 0.01:
        C.text(d, (x0 + 410, 760), "ほぼ同じ", 72, alpha=sa, ink_at="mm")


def scene_heights(d, t):
    t_sh = ch.at(7, "トオジノ") - 0.2
    t_bj = ch.at(7, "キュウヒャク") - 0.3
    t_red = ch.at(7, "ミジカイ") - 0.1
    lw, x = 470, 110
    unit = (W - x - lw - 330) / 1100

    def bar(yy, label, v, col, g, alpha=1.0):
        C.text(d, (x + lw - 30, yy + 45), label, 48, alpha=alpha, ink_at="rm")
        bw = max(2.0, unit * v * g)
        d.rectangle((x + lw, yy + 10, x + lw + bw, yy + 80), fill=col + (int(255 * alpha),))
        C.text(d, (x + lw + bw + 22, yy + 45), f"{v:,.0f} m", 52, fill=col, alpha=alpha * min(1, g * 2),
               ink_at="lm")
        return x + lw + bw + 22

    shadows = t >= t_sh
    hc = C.GREY if shadows else C.WHITE
    C.text(d, (x, 140), "高さ", 52, fill=hc, ink_at="lm")
    bar(180, "スカイツリー", 634, hc, 1.0)
    bar(280, "ブルジュ・ハリファ", BURJ_H, hc, C.ramp(t, T_HEIGHTS, 0.6))
    if not shadows:
        ra = C.ramp(t, ch.at(7, "ヒャク") - 0.2, 0.3)
        C.text(d, (x + lw, 420), "ブルジュ・ハリファは スカイツリーより 194 m 高い", 48, alpha=ra, ink_at="lt")
    if shadows:
        C.text(d, (x, 490), "冬至の正午の影", 52, fill=C.YELLOW, ink_at="lm")
        bar(530, "スカイツリー", NOON_LEN, C.YELLOW, C.ramp(t, t_sh, 0.6))
        if t >= t_bj:
            xe = bar(630, "ブルジュ・ハリファ", BURJ_LEN, C.YELLOW, C.ramp(t, t_bj, 0.6))
            if t >= t_red:                                 # look here: the taller building's shorter shadow
                C.ring(d, xe + 75, 675, 90 * C.pop(t, t_red), alpha=C.ramp(t, t_red, 0.12))


def scene_section(d, t):
    """Noon on the winter solstice, side view, the same scale: south on the left, north on the right."""
    s = 0.45
    gy = 770
    t_sun = ch.at(8, "タイヨオガ") - 0.2
    t_sh = ch.at(8, "カゲガ") - 0.2
    panels = [("東京", "北緯 35.7 度", "スカイツリー", 634.0, NOON_LEN, NOON_ALT, 380, 290, 1.0),
              ("ドバイ", "北緯 25.2 度", "ブルジュ・ハリファ", BURJ_H, BURJ_LEN, BURJ_ALT, 1300, 240,
               C.ramp(t, ch.at(8, "ミナミニ") - 0.3, 0.4))]
    for city_name, lat, tower, h, L, alt, tx, sy, al in panels:
        if al <= 0.01:
            continue
        a8 = int(255 * al)
        C.text(d, (tx + 140, 140), f"{city_name} ({lat})", 52, alpha=al, ink_at="mm")
        d.rectangle((tx - 330, gy, tx + 560, gy + 40), fill=(81, 81, 88, a8))
        th = h * s
        top = (tx, gy - th)
        tip = (tx + L * s, gy)
        sa = C.ramp(t, t_sun, 0.4)
        sx = tx - (top[1] - sy) / math.tan(math.radians(alt))
        d.line([(sx, sy), tip], fill=C.SUN + (int((110 + 145 * sa) * al),), width=4)
        d.ellipse((sx - 34, sy - 34, sx + 34, sy + 34), fill=C.SUN + (a8,))
        if t >= t_sun:                                    # the sun's height at noon, at the shadow's tip
            d.arc((tip[0] - 110, tip[1] - 110, tip[0] + 110, tip[1] + 110), 180, 180 + alt,
                  fill=C.SUN + (int(255 * al * sa),), width=5)
            C.text(d, (tip[0] - 125, gy - 28), f"{alt:.1f}°", int(52 * C.pop(t, t_sun)), fill=C.SUN,
                   alpha=al * sa, stroke=5, ink_at="rm")
        d.rectangle((tx, gy, tip[0], gy + 22), fill=C.SHADOW + (a8,))
        d.polygon([(tx - 14, gy), (tx + 14, gy), top], fill=C.WHITE + (a8,))
        C.text(d, (tx - 26, gy - th * 0.55), tower, 40, alpha=al, ink_at="rm", stroke=5)
        C.text(d, (tx - 26, gy - th * 0.55 + 56), f"高さ {h:,.0f} m", 44, alpha=al, ink_at="rm", stroke=5)
        if t >= t_sh:
            C.text(d, ((tx + tip[0]) / 2, gy + 70), f"影 {L:,.0f} m", int(56 * C.pop(t, t_sh)), fill=C.YELLOW,
                   alpha=al * C.ramp(t, t_sh, 0.2), ink_at="mt")
    C.text(d, (60, gy + 20), "南", 40, fill=C.PALE, ink_at="lm")
    C.text(d, (W - 60, gy + 20), "北", 40, fill=C.PALE, ink_at="rm")


def scene_card(d, t):
    al = C.ramp(t, T_CARD, 0.4)
    C.card(d, (260, 300, 1660, 760), al)
    C.text(d, (W / 2, 440), "影の長さを決めるのは", 100, alpha=al, ink_at="mm")
    C.text(d, (W / 2, 620), "高さだけではない", 130, alpha=al, ink_at="mm")


# ---------------------------------------------------------------- the frame
_photo = None


def photo_img():
    global _photo
    if _photo is None:
        im = C.photo(PHOTO)
        im = im.resize((2400, int(im.height * 2400 / im.width)), Image.LANCZOS)
        y0 = int((im.height - 1350) * 0.3)              # cut to 16:9 (the tower's top stays in)
        _photo = im.crop((0, y0, 2400, y0 + 1350))
    return _photo


def scene_burj(d, t):
    base = C.photo_frame(photo_img(), t, T_BURJ, T_HEIGHTS, zoom=(1.0, 1.12), focus=(0.55, 0.3))
    tl = ch.at(7, "ドバイノ") - 0.2
    if t >= tl:
        C.text(d, (120, 170), "ブルジュ・ハリファ (ドバイ)", 64, alpha=C.ramp(t, tl, 0.3), stroke=7, ink_at="lm")
    th = ch.at(7, "タカサ") - 0.2
    if t >= th:
        C.text(d, (120, 270), "高さ 828 m", 72, alpha=C.ramp(t, th, 0.3), stroke=7, ink_at="lm")
    return base


class _Subs:
    """The chapter's lines for C.subtitles, with line 7 (too long for two rows) shown in two parts, split where
    スカイツリーより is said."""
    def __init__(self):
        l7 = ch.lines[7]
        cut = ch.at(7, "スカイツリイヨリ") - 0.1
        a, b = l7["text"].split("スカイツリーより", 1)
        self.lines = ch.lines[:7] + [
            {"text": a, "start": l7["start"], "dur": cut - l7["start"] - 0.25},
            {"text": "スカイツリーより" + b, "start": cut, "dur": l7["start"] + l7["dur"] - cut}] + ch.lines[8:]


SUBS = _Subs()


def frame(t):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    sun3d = C.credits(C.CREDIT_PP, C.CREDIT_TOWER, C.CREDIT_SUN)
    if t < T_NOON:
        base, credit = scene_day3d(d, t), sun3d
    elif t < T_RING:
        base, credit = BG.copy(), C.credits(C.CREDIT_TOWER, C.CREDIT_SUN)
        scene_noon(d, t)
    elif t < T_NORTH:
        base, credit = BG.copy(), C.credits(C.CREDIT_TOWER, C.CREDIT_SUN, CREDIT_YAMANOTE)
        scene_ring(d, t)
    elif t < T_BURJ:
        base, credit = scene_north(d, t), sun3d
    elif t < T_HEIGHTS:
        base, credit = scene_burj(d, t), C.credits(CREDIT_PHOTO, CREDIT_BURJ)
    elif t < T_SECTION:
        base, credit = BG.copy(), C.credits(C.CREDIT_TOWER, C.CREDIT_SUN, CREDIT_BURJ)
        scene_heights(d, t)
    elif t < T_CARD:
        base, credit = BG.copy(), C.credits(C.CREDIT_TOWER, C.CREDIT_SUN, CREDIT_BURJ)
        scene_section(d, t)
    else:
        base, credit = BG.copy(), C.credits()
        scene_card(d, t)
    base = base.convert("RGBA")
    C.subtitles(d, t, SUBS)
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
        print(C.render(frame, ch, HERE / "candidates" / "ch01.mp4"))
