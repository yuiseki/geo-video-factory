"""Chapter 7 of the body (../../script.md, ## 7.). Rules: ../STYLE.md. Shared parts: ../common.py (read only).

usage (from this folder, under the caps in STYLE.md):
  python render.py              -> candidates/ch07.mp4
  python render.py --stills 2   -> out/stills.jpg (one frame every 2 s)

Scenes (the times come from the narration's accent phrases):
  A  head - 23.1  diagram: the two shadows straightened out (morning 65 km, evening 80 km, the seen black fades)
  B  - 満月       photo: crescent suns under a tree during the 2017 eclipse (the sun has a shape)
  C  - 35.5       diagram: the full moon and the sun, two equal discs (0.52 and 0.53 degrees)
  D  - およそ     diagram: the cross-section of umbra (black) and penumbra (grey), angles exaggerated
  E  - 72.2       card: umbra length = width x 107, then width 1 m -> 107 m with a strip drawn to scale
  F  - end        card: what sets how long the black shadow is: the width
  The tag 理由 1/2 stands from 「2つ」 to the end, unmoved.
"""
import argparse
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import common as C  # noqa: E402

ch = C.Chapter(7)
W, H = C.W, C.H
LIT = (226, 218, 198)          # sunlit ground in the diagrams (the light the shadows are cut from)

# ---------------------------------------------------------------- times
T_TWO = ch.at(2, "フタツ")
T_B = ch.lines[3]["start"] - 0.2
T_C = ch.at(4, "マンゲツト") - 0.15
T_D = ch.lines[5]["start"] - 0.2
T_UMBRA = ch.at(5, "マックラナ")
T_PEN = ch.lines[6]["start"] + 0.1
T_SWEEP0, T_SWEEP1 = ch.lines[7]["start"], ch.end(7)
T_RING = ch.at(8, "キエル")
T_E = ch.at(8, "オヨソ") - 0.15
T_E2 = ch.lines[9]["start"]
T_F = ch.lines[10]["start"] - 0.2

CR_SHADOW = C.credits(C.CREDIT_TOWER, C.CREDIT_SUN)
CR_PHOTO = C.credits("写真: Jarek Tuszyński / Wikimedia Commons (CC BY 4.0)、切り抜き")
CR_DISC = C.credits("太陽と月の見かけの大きさ: NASA Sun Fact Sheet、Moon Fact Sheet")
CR_UMBRA = C.credits("太陽の見かけの直径 0.533 度: NASA Sun Fact Sheet")


def fade(img, a):
    """The same RGBA layer with its alpha scaled (no dark fringe, unlike Image.blend with a clear image)."""
    if a >= 0.999:
        return img
    out = img.copy()
    out.putalpha(img.getchannel("A").point(lambda v: int(v * a)))
    return out


def disc_fraction(a, b):
    """Share of a unit disc between the horizontal lines y=a and y=b (a<b, in radii): what a long bar hides."""
    def F(u):
        u = np.clip(u, -1, 1)
        return (u * np.sqrt(1 - u * u) + np.arcsin(u)) / math.pi + 0.5
    return np.clip(F(b) - F(a), 0, 1)


def shade(frac):
    """RGBA from the hidden share: penumbra grey (PEN) in shades over the lit ground, umbra black (SHADOW)."""
    lit = np.array(LIT, float)
    pen = np.array(C.PEN, float)
    k = np.clip(frac, 0, 1) ** 0.85
    rgb = lit * (1 - k[..., None]) + pen * k[..., None]
    a = (frac > 0.002) * 255.0
    um = frac > 0.999
    rgb[um] = C.SHADOW
    return Image.fromarray(np.dstack([rgb, a]).astype(np.uint8))


_SUN_CACHE: dict = {}


def sun_disc(lay, cx, cy, r, alpha=1.0):
    """The sun's disc with a soft glow (SUN), drawn once on its own layer and blended."""
    if alpha <= 0.01:
        return
    key = (cx, cy, r)
    if key not in _SUN_CACHE:
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        gd = ImageDraw.Draw(g)
        gd.ellipse((cx - r * 1.5, cy - r * 1.5, cx + r * 1.5, cy + r * 1.5), fill=C.SUN + (90,))
        g = g.filter(ImageFilter.GaussianBlur(r * 0.35))
        gd = ImageDraw.Draw(g)
        gd.ellipse((cx - r, cy - r, cx + r, cy + r), fill=C.SUN + (255,))
        gd.ellipse((cx - r * 0.62, cy - r * 0.62, cx + r * 0.62, cy + r * 0.62), fill=(255, 196, 110, 255))
        _SUN_CACHE[key] = g
    lay.alpha_composite(fade(_SUN_CACHE[key], alpha))


# ---------------------------------------------------------------- A: the two shadows straightened out
A_X0, A_X1 = 250, 1800                     # 0 km and 80 km
A_KM = (A_X1 - A_X0) / 80.0
A_ROWS = [("朝", 400, 421, 65), ("夕方", 650, 977, 80)]     # label, y, minute (darkest seen shadow), km of the tip
A_HALF = 46


def build_a():
    img = C.dark_bg()
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    xs = np.arange(A_X0, A_X1 + 1)
    band = Image.new("RGBA", (W, H), (0, 0, 0, 0))      # the black on its own layer, so its alpha blends
    bd = ImageDraw.Draw(band)
    for label, y, m, km in A_ROWS:
        d.rounded_rectangle((A_X0 - 20, y - A_HALF - 16, A_X1 + 40, y + A_HALF + 16), 14, fill=LIT + (255,))
        alt = C.kanto().row(m)["app_alt"]
        f = C.seen_darkness((xs - A_X0) / A_KM * 1000.0, alt)
        for x, ff in zip(xs, f):
            if ff > 0.02:
                bd.line([(x, y - A_HALF), (x, y + A_HALF)], fill=(0, 0, 0, int(255 * min(1.0, ff * 1.15))))
    lay.alpha_composite(band)
    for label, y, m, km in A_ROWS:
        C.text(d, (A_X0 - 50, y), label, 52, ink_at="rm", stroke=6)
        d.polygon([(A_X0, y - 30), (A_X0 - 18, y + 14), (A_X0 + 18, y + 14)], fill=C.WHITE + (255,),
                  outline=(0, 0, 0, 255), width=5)
    C.text(d, (A_X0 - 20, 200), "スカイツリーの影 (まっすぐに伸ばした図)", 46, fill=C.PALE, ink_at="lm")
    img.alpha_composite(lay)
    return img


A_BASE = build_a()


def scene_a(t, lay, d):
    base = A_BASE.copy()
    for k, (label, y, m, km) in enumerate(A_ROWS):
        ta = ch.at(1, "ロクジュウ" if k == 0 else "ハチジュッキロマデ") - 0.9
        u = C.ease((t - ta) / 1.0)
        if u > 0:
            xe = A_X0 + km * A_KM * u
            C.dashed(d, (A_X0 + 20, y), (xe, y), C.WHITE, 6)
            x_tip = A_X0 + km * A_KM
            al = C.ramp(t, ta + 0.8, 0.3)
            d.line([(x_tip, y - A_HALF - 10), (x_tip, y + A_HALF + 10)], fill=C.WHITE + (int(255 * al),), width=5)
            C.text(d, (x_tip, y - A_HALF - 30), f"{km} km", 56, fill=C.YELLOW, anchor="ms", alpha=al, stroke=6)
    al = C.ramp(t, ch.at(1, "ケエサンジョオ"), 0.4)
    C.text(d, (A_X0, 850), "白の点線: 計算上の影の先", 44, alpha=al, ink_at="lm", stroke=5)
    al = C.ramp(t, ch.at(1, "メニ"), 0.4)
    C.text(d, (A_X0 + 720, 850), "黒: 目に見える影", 44, alpha=al, ink_at="lm", stroke=5)
    # where the seen black fades on the morning row: first a 「？」, then the ring at 「ぼやけて」
    fx = A_X0 + 10.0 * A_KM
    if t < ch.lines[1]["start"]:
        C.question(d, fx - 30, A_ROWS[0][1] - A_HALF - 24, t, ch.lines[0]["start"] + 0.8, size=120)
    tr = ch.at(1, "ボヤケテ")
    if tr <= t < T_TWO + 0.5:
        C.ring(d, fx, A_ROWS[0][1], 80 * min(1.0, C.pop(t, tr)), alpha=C.ramp(t, tr, 0.2) * (1 - C.ramp(t, T_TWO, 0.5)))
    return base, CR_SHADOW


# ---------------------------------------------------------------- B: crescent suns under a tree
PHOTO = C.photo("eclipse_crescents_kentucky_2017.jpg")


def scene_b(t, lay, d):
    base = C.photo_frame(PHOTO, t, T_B, T_C, zoom=(1.0, 1.10), focus=(0.5, 0.45))
    al = C.ramp(t, T_B + 0.6, 0.4)
    f = C.font(48, True)
    s = "木もれ日に映った、欠けた太陽の形 (2017 年の日食)"
    x0, y0, x1, y1 = C.ink(s, f)
    bw = x1 - x0 + 60
    d.rounded_rectangle((W / 2 - bw / 2, 210, W / 2 + bw / 2, 300), 16, fill=C.CARD + (int(225 * al),))
    C.text(d, (W / 2, 255), s, 48, ink_at="mm", alpha=al, bold=True)
    return base, CR_PHOTO


# ---------------------------------------------------------------- C: the full moon and the sun
def scene_c(t, lay, d):
    base = C.dark_bg()
    r = 170
    cy = 480
    am = C.ramp(t, T_C, 0.4)
    asun = C.ramp(t, T_C + 0.5, 0.4)
    mx, sx = 620, 1300
    d.ellipse((mx - r, cy - r, mx + r, cy + r), fill=(226, 228, 236, int(255 * am)))
    for ox, oy, rr in ((-50, -40, 55), (40, 30, 40), (-10, 70, 30), (70, -60, 25)):
        d.ellipse((mx + ox - rr, cy + oy - rr, mx + ox + rr, cy + oy + rr), fill=(186, 190, 204, int(255 * am)))
    sun_disc(lay, sx, cy, r, asun)
    C.text(d, (mx, cy + r + 80), "満月 約 0.52 度", 56, anchor="ms", alpha=am, stroke=5)
    C.text(d, (sx, cy + r + 80), "太陽 0.53 度", 56, anchor="ms", alpha=asun, stroke=5)
    ta = ch.at(4, "オナジ")
    C.text(d, (W / 2, 250), "満月と太陽の見かけの大きさは、ほぼ同じ", 64, anchor="ms", alpha=C.ramp(t, ta, 0.4), bold=True)
    ta = ch.at(4, "マルイ")
    C.text(d, (W / 2, cy + r + 170), "太陽は、点ではなく円盤", 60, fill=C.SUN, anchor="ms", alpha=C.ramp(t, ta, 0.4),
           bold=True, stroke=5)
    return base, CR_DISC


# ---------------------------------------------------------------- D: the cross-section (angles exaggerated)
D_SX, D_CY, D_R = 230, 520, 80            # the sun's disc
D_RX, D_W = 790, 40                       # the bar (half width) and where it stands
D_GX0, D_GX1, D_GY0, D_GY1 = D_RX + 12, 1880, 200, 840     # the lit ground
D_APEX = D_RX + D_W * (D_RX - D_SX) / (D_R - D_W)


def build_d():
    ys, xs = np.mgrid[D_GY0:D_GY1, D_GX0:D_GX1].astype(float)
    k = (xs - D_SX) / (xs - D_RX)
    ya = ys + ((D_CY - D_W) - ys) * k      # the bar's edges, seen back on the sun's plane
    yb = ys + ((D_CY + D_W) - ys) * k
    lo, hi = np.minimum(ya, yb), np.maximum(ya, yb)
    frac = disc_fraction((lo - D_CY) / D_R, (hi - D_CY) / D_R)

    def layer(fr):
        im = shade(fr)
        out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        out.paste(im, (D_GX0, D_GY0))
        return out
    return layer(np.where(frac > 0.999, 1.0, 0.0)), layer(np.where(frac > 0.999, 0.0, frac))


D_UMBRA, D_PEN = build_d()
D_GROUND = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ImageDraw.Draw(D_GROUND).rounded_rectangle((D_GX0 - 6, D_GY0 - 6, D_GX1 + 6, D_GY1 + 6), 16, fill=LIT + (255,))


def ray(d, p0, p1, x_end, alpha):
    """A sun ray from p0 through p1, carried on to x_end (SUN, thin)."""
    if alpha <= 0.01:
        return
    (x0, y0), (x1, y1) = p0, p1
    ye = y0 + (y1 - y0) * (x_end - x0) / (x1 - x0)
    d.line([(x0, y0), (x_end, ye)], fill=C.SUN + (int(255 * alpha),), width=4)


def scene_d(t, lay, d):
    base = C.dark_bg()
    base.alpha_composite(D_GROUND)
    a_pen = C.ramp(t, T_PEN + 0.6, 0.8)
    if a_pen > 0:
        base.alpha_composite(fade(D_PEN, a_pen))
    a_um = C.ramp(t, T_UMBRA, 0.6)
    if a_um > 0:
        base.alpha_composite(fade(D_UMBRA, a_um))
    sun_disc(lay, D_SX, D_CY, D_R, C.ramp(t, T_D, 0.4))
    top, bot = (D_SX, D_CY - D_R), (D_SX, D_CY + D_R)
    btop, bbot = (D_RX, D_CY - D_W), (D_RX, D_CY + D_W)
    a_r1 = C.ramp(t, ch.at(5, "テラスト"), 0.5)
    ray(d, top, btop, D_APEX, a_r1)               # umbra edges, meet at the apex
    ray(d, bot, bbot, D_APEX, a_r1)
    a_r2 = C.ramp(t, T_PEN + 0.3, 0.5)
    ray(d, top, bbot, D_GX1, a_r2)                # penumbra edges, spreading
    ray(d, bot, btop, D_GX1, a_r2)
    a_bar = C.ramp(t, ch.at(5, "ホソイ"), 0.3)
    d.rectangle((D_RX - 10, D_CY - D_W, D_RX + 10, D_CY + D_W), fill=C.WHITE + (int(255 * a_bar),),
                outline=(0, 0, 0, int(255 * a_bar)), width=3)
    C.text(d, (D_RX - 30, D_CY + D_W + 80), "細い物", 46, anchor="rs", alpha=a_bar, stroke=6)
    C.text(d, (D_SX, D_CY + D_R + 80), "太陽 (円盤)", 46, fill=C.SUN, anchor="ms", alpha=C.ramp(t, T_D, 0.4), stroke=5)
    C.text(d, (D_GX1 - 24, D_GY0 + 52), "地面", 44, fill=(70, 70, 82), anchor="rs", alpha=C.ramp(t, T_D, 0.4))
    C.text(d, (120, 880), "※ 角度は大きく誇張しています", 40, fill=C.PALE, alpha=C.ramp(t, T_D + 0.5, 0.4), ink_at="lm")
    a = C.ramp(t, ch.at(5, "ホンエイト"), 0.4)
    C.text(d, (D_RX + 60, D_CY - 150), "本影", 60, alpha=a, stroke=7, ink_at="lm")
    d.line([(D_RX + 120, D_CY - 112), (D_RX + 170, D_CY - 12)], fill=C.WHITE + (int(255 * a),), width=6)
    a = C.ramp(t, ch.at(6, "ハンエイト"), 0.4)
    C.text(d, (1560, 300), "半影", 60, alpha=a, stroke=7, ink_at="lm")
    # farther away: the umbra narrows, the penumbra widens (a white line sweeps across)
    if T_SWEEP0 <= t < T_RING:
        u = C.ease((t - T_SWEEP0) / (T_SWEEP1 - T_SWEEP0))
        x = D_RX + 60 + (D_GX1 - 60 - D_RX - 60) * u
        al = C.ramp(t, T_SWEEP0, 0.3) * (1 - C.ramp(t, T_RING - 0.3, 0.3))
        C.dashed(d, (x, D_GY0 + 10), (x, D_GY1 - 10), C.WHITE, 4, dash=18, gap=12, alpha=al)
        C.text(d, (900, 780), "本影は細く", 48, alpha=al * C.ramp(t, ch.at(7, "ホソクナリ"), 0.3), stroke=6, ink_at="lm")
        C.text(d, (1400, 780), "半影は広く", 48, alpha=al * C.ramp(t, ch.at(7, "ヒロガリマス"), 0.3), stroke=6,
               ink_at="lm")
    if t >= T_RING:
        C.ring(d, D_APEX, D_CY, 54 * min(1.0, C.pop(t, T_RING)), alpha=C.ramp(t, T_RING, 0.2))
        a = C.ramp(t, ch.at(8, "モノノ"), 0.3)
        yb = D_CY + 230
        d.line([(D_RX, yb), (D_APEX, yb)], fill=C.YELLOW + (int(255 * a),), width=6)
        for xx in (D_RX, D_APEX):
            d.line([(xx, yb - 20), (xx, yb + 20)], fill=C.YELLOW + (int(255 * a),), width=6)
        C.text(d, ((D_RX + D_APEX) / 2, yb - 26), "本影の長さ", 46, fill=C.YELLOW, anchor="ms", alpha=a, stroke=6)
    return base, CR_UMBRA


# ---------------------------------------------------------------- E: the number card, then a strip to scale
S_X0, S_PX = 230, 13.6                    # the bar's place and pixels per metre (both ways: to scale)
S_Y0, S_Y1 = 700, 830
S_CY = (S_Y0 + S_Y1) / 2


def build_strip():
    half = math.radians(0.533 / 2)
    x1 = 1820
    ys, xs = np.mgrid[S_Y0:S_Y1, S_X0 + 4:x1].astype(float)
    dist = (xs - S_X0) / S_PX                     # metres behind the bar
    off = (ys - S_CY) / S_PX                      # metres to the side
    a = np.arctan((off - 0.5) / dist) / half      # the bar's edges in sun radii
    b = np.arctan((off + 0.5) / dist) / half
    frac = disc_fraction(np.minimum(a, b), np.maximum(a, b))
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dd = ImageDraw.Draw(im)
    dd.rounded_rectangle((S_X0 - 40, S_Y0 - 6, x1 + 20, S_Y1 + 6), 14, fill=LIT + (255,))
    sh = shade(frac)
    im.alpha_composite(sh, (S_X0 + 4, S_Y0))
    dd.rectangle((S_X0 - 3, S_CY - 0.5 * S_PX, S_X0 + 3, S_CY + 0.5 * S_PX), fill=C.WHITE + (255,),
                 outline=(0, 0, 0, 255))
    return im


STRIP = build_strip()


def scene_e(t, lay, d):
    base = C.dark_bg()
    a = C.ramp(t, T_E, 0.4)
    C.card(d, (240, 150, 1380, 420), a)
    C.text(d, (310, 290), "本影の長さ = 幅 x", 100, alpha=a, ink_at="lm", bold=True)
    x0, y0, x1, y1 = C.ink("本影の長さ = 幅 x", C.font(100, True))
    C.text(d, (310 + (x1 - x0) + 36, 290), "107", int(130 * C.pop(t, ch.at(8, "ヒャク"))), fill=C.YELLOW, alpha=a,
           ink_at="lm", bold=True)
    if t >= T_E2:
        a2 = C.ramp(t, T_E2, 0.4)
        C.text(d, (310, 560), "幅 1 m", 92, alpha=a2, ink_at="lm", bold=True)
        a3 = C.ramp(t, ch.at(9, "ヒャク"), 0.3)
        C.text(d, (680, 560), "→", 92, alpha=a3, ink_at="lm", bold=True)
        C.text(d, (820, 560), "107 m", 120, fill=C.YELLOW, alpha=a3, ink_at="lm", bold=True)
        lay.alpha_composite(fade(STRIP, a2))
        xe = S_X0 + 107 * S_PX
        d.line([(xe, S_Y0 - 30), (xe, S_Y1 + 20)], fill=C.YELLOW + (int(255 * a3),), width=5)
        C.text(d, (xe, S_Y0 - 40), "107 m", 48, fill=C.YELLOW, anchor="ms", alpha=a3, stroke=6)
        C.text(d, (S_X0 - 10, S_Y0 - 40), "幅 1 m の棒", 44, anchor="ls", alpha=a2, stroke=6)
        C.text(d, (S_X0 - 40, S_Y1 + 50), "縦も横も縮尺どおり", 40, fill=C.PALE, alpha=a2, ink_at="lm")
    return base, CR_UMBRA


# ---------------------------------------------------------------- F: the closing card
def scene_f(t, lay, d):
    base = C.dark_bg()
    a = C.ramp(t, T_F, 0.4)
    C.card(d, (300, 200, 1620, 820), a)
    C.text(d, (W / 2, 330), "黒い影の長さを決めるのは", 76, anchor="ms", alpha=a, bold=True)
    ta = ch.at(10, "タカサデワナク")
    ah = C.ramp(t, ta, 0.3)
    C.text(d, (620, 660), "高さ", 130, fill=C.GREY, anchor="ms", alpha=ah, bold=True)
    sk = C.ease((t - ta - 0.4) / 0.4)
    if sk > 0:
        d.line([(480, 612), (480 + 280 * sk, 612)], fill=C.GREY + (int(255 * ah),), width=12)
    tb = ch.at(10, "ハバデ")
    C.text(d, (1240, 700), "幅", int(220 * C.pop(t, tb)), anchor="ms", alpha=C.ramp(t, tb, 0.2), bold=True)
    return base, C.credits()


# ---------------------------------------------------------------- the frame
def frame(t):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    if t < T_B:
        base, cr = scene_a(t, lay, d)
    elif t < T_C:
        base, cr = scene_b(t, lay, d)
    elif t < T_D:
        base, cr = scene_c(t, lay, d)
    elif t < T_E:
        base, cr = scene_d(t, lay, d)
    elif t < T_F:
        base, cr = scene_e(t, lay, d)
    else:
        base, cr = scene_f(t, lay, d)
    if t >= T_TWO:
        C.proof_tag(d, 1, alpha=C.ramp(t, T_TWO, 0.3))
    C.subtitles(d, t, ch)
    C.credit_bar(d, cr)
    base = base.convert("RGBA")
    base.alpha_composite(lay)
    return base


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", type=float, default=0)
    a = ap.parse_args()
    if a.stills:
        C.contact_sheet(frame, ch, HERE / "out" / "stills.jpg", step=a.stills)
    else:
        print(C.render(frame, ch, HERE / "candidates" / "ch07.mp4"))
