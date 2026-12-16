"""Chapter 5 of the body (../../script.md, ## 5.). Rules: ../STYLE.md. Shared parts: ../common.py (read only).

影の先は新幹線より速く、カタツムリより遅い。いらすとや、チャート、カードだけ (地図にしない)。

usage (from this folder, under the caps in STYLE.md):
  python render.py              -> candidates/ch05.mp4
  python render.py --stills 2   -> out/stills.jpg (one frame every 2 s)
  python render.py --check      -> prints the speeds the chart uses next to the script's numbers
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

ch = C.Chapter(5)
W, H = C.W, C.H
at = ch.at

# ---------------------------------------------------------------- numbers (the script's, ../../script.md 5.)
# trial/out/winter_minutes.json: the research's minute rows (rebuilt after the earth-curve sign fix).
WM = json.loads((C.PROJ / "trial" / "out" / "winter_minutes.json").read_text())
ROW = {r["jst_min"]: r for r in WM}
T1, T2 = 415.0, 421.0                          # 6:55 (sun 1 deg) and 7:01 (sun 2 deg)
L1, L2 = ROW[T1]["terrain_634"] / 1000, ROW[T2]["terrain_634"] / 1000    # about 41 km -> about 19 km
SHINKANSEN = 320                               # 東北新幹線 はやぶさ の最高速度 (宇都宮から盛岡)
WALK = 4.0                                     # 人が歩く速さ 時速 4 km

# ---------------------------------------------------------------- the chart's curve: the tip's speed, 1-minute means
# The flat-ground tip (flat_634_lat/lon, H 634 m): the distance it moves from one minute to the next, put at the
# half minute. The terrain-traced tip jumps over ridges (30-m trace steps), so its speed is not drawn.
_KX, _KY = 111320 * math.cos(math.radians(35.7101)), 110940
SPEED_T = np.array([(a["jst_min"] + b["jst_min"]) / 2 for a, b in zip(WM, WM[1:])])
SPEED_V = np.array([math.hypot((b["flat_634_lon"] - a["flat_634_lon"]) * _KX, (b["flat_634_lat"] - a["flat_634_lat"]) * _KY)
                    * 60 / 1000 for a, b in zip(WM, WM[1:])])          # km/h
X0, X1 = 415.0, 720.0                                     # 6:55 to 12:00
YMAX = 400.0
VNOON = float(np.interp(X1, SPEED_T, SPEED_V))            # 0.30 km/h, 8 cm/s
assert round(VNOON, 1) == 0.3 and round(VNOON / 3.6 * 100) == 8 and round(WALK / VNOON) == 13
assert L1 - L2 > 20 and round(L1) == 41 and round(L2) == 19
assert 300 < float(np.interp(X0, SPEED_T, SPEED_V)) < YMAX


def speed_at(m):
    return float(np.interp(m, SPEED_T, SPEED_V))


# ---------------------------------------------------------------- scenes and their times
T_B = at(1) - 0.05                     # the shinkansen runs: 時速 300 km 超
T_C = at(2) - 0.05                     # bars: the tip and the Tohoku Shinkansen
T_D = at(3) - 0.05                     # 6 分で 20 km 以上
T_E = at(4) - 0.05                     # the chart, down to noon
T_F = at(6) - 0.05                     # walking 4 km/h against 0.3 km/h: 13 分の 1
T_G = at(7) - 0.05                     # the closing card
CUTS = [0.0, T_B, T_C, T_D, T_E, T_F, T_G]
FADE = 0.3

TRAIN = "shinkansen_e5_hayabusa.png"
SNAIL = "bug_katatsumuri.png"
_cache: dict = {}


def bg():
    if "bg" not in _cache:
        _cache["bg"] = C.dark_bg()
    return _cache["bg"].copy()


def ill(name, h):
    key = (name, h)
    if key not in _cache:
        _cache[key] = C.irasutoya(name, h)
    return _cache[key]


def paste(img, im, cx_, cy_, alpha=1.0):
    if alpha <= 0.01:
        return
    if alpha < 0.999:
        im = im.copy()
        im.putalpha(im.getchannel("A").point(lambda v: int(v * alpha)))
    x, y = int(cx_ - im.width / 2), int(cy_ - im.height / 2)
    if x >= W or x + im.width <= 0:
        return
    tmp = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    tmp.paste(im, (x, y))
    img.alpha_composite(tmp)


def hm(m):
    m = int(round(m))
    return f"{m // 60}:{m % 60:02d}"


IRASUTOYA_CREDIT = "イラスト: いらすとや"
CALC = C.credits(C.CREDIT_TOWER, C.CREDIT_SUN, IRASUTOYA_CREDIT)


def layer():
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    return lay, ImageDraw.Draw(lay)


# ---------------------------------------------------------------- A: the promise of the opening (0 to T_B)
Q2 = "どれくらいの速さで動く"


def scene_a(t):
    img = bg()
    lay, d = layer()
    C.clock_label(d, T1)
    C.text(d, (W / 2, 330), "日の出の直後、スカイツリーの影の先は", 64, ink_at="mm", alpha=C.ramp(t, 0.4, 0.5), stroke=6)
    C.text(d, (W / 2, 440), Q2, 64, ink_at="mm", alpha=C.ramp(t, at(0, "カゲノ"), 0.5), stroke=6)
    C.question(d, int(W / 2 + C.font(64).getlength(Q2) / 2 + 14), 486, t, at(0, "ハヤサデ"), size=110)
    img.alpha_composite(lay)
    # the shinkansen glides in from the right and waits (it runs in the next scene)
    ta = at(0, "シンカンセンノ")
    if t > ta:
        tr = ill(TRAIN, 230)
        u = C.ease((t - ta) / 1.6)
        paste(img, tr, W + tr.width / 2 - (W / 2 + tr.width / 2) * u, 700 + C.bob(t, amp=3), C.ramp(t, ta, 0.3))
    return img, C.credits(IRASUTOYA_CREDIT)


# ---------------------------------------------------------------- B: 時速 300 km 超 (T_B to T_C)
def streaks(d, t, t0, dur):
    """Speed lines behind the running train (white, thin, fading)."""
    u = (t - t0) / dur
    if not 0 <= u <= 1.4:
        return
    rng = np.random.default_rng(5)
    for _ in range(14):
        y = 590 + rng.uniform(0, 240)
        ln = rng.uniform(260, 620)
        x = W - (W + 900) * min(1.0, u) * rng.uniform(0.9, 1.15) + rng.uniform(0, 400)
        a = max(0.0, 1 - max(0.0, u - 0.8) / 0.6) * 0.55
        d.line([(x, y), (x + ln, y)], fill=(255, 255, 255, int(255 * a)), width=4)


def scene_b(t):
    img = bg()
    lay, d = layer()
    C.clock_label(d, T1)
    C.text(d, (W / 2, 250), "太陽の高さ 1 度のころ", 60, ink_at="mm", alpha=C.ramp(t, at(1, "タイヨオノ"), 0.4), stroke=6)
    C.text(d, (W / 2, 350), "スカイツリーの影の先は", 60, ink_at="mm", alpha=C.ramp(t, at(1, "スカイツリイノ"), 0.4), stroke=6)
    t_run = at(1, "ジソク") - 0.35
    streaks(d, t, t_run, 0.9)
    img.alpha_composite(lay)
    # the waiting train runs off to the left, fast (motion = speed); then the number stands still
    tr = ill(TRAIN, 230)
    if t < t_run:
        paste(img, tr, W / 2, 700 + C.bob(t, amp=3))
    else:
        u = ((t - t_run) / 0.9) ** 2
        paste(img, tr, W / 2 - (W / 2 + tr.width) * u, 700)
    lay, d = layer()
    tr_ = at(1, "サンビャッキロオ")
    if t > tr_ - 0.05:
        C.text(d, (W / 2, 640), "時速 300 km 超", int(150 * C.pop(t, tr_)), fill=C.YELLOW, ink_at="mm",
               alpha=C.ramp(t, tr_, 0.15), stroke=8)
    img.alpha_composite(lay)
    return img, CALC


# ---------------------------------------------------------------- C: about the same as the Tohoku Shinkansen
def scene_c(t):
    img = bg()
    paste(img, ill(TRAIN, 200), W / 2, 250 + C.bob(t, amp=4))
    lay, d = layer()
    C.clock_label(d, T1)
    g = C.ramp(t, T_C + 0.2, 0.9)
    g2 = C.ramp(t, at(2, "トオホクシンカンセンノ") + 0.4, 0.9)
    x, y0, w = 160, 450, 1640
    lw, rh = 620, 130
    rows = [("スカイツリーの影の先", 300, "時速 300 km 超", C.YELLOW, g, True),
            ("東北新幹線 はやぶさ", SHINKANSEN, f"時速 {SHINKANSEN} km", C.GREY, g2, False)]
    for k, (label, v, s, c, gg, more) in enumerate(rows):
        yy = y0 + k * rh
        C.text(d, (x + lw - 24, yy + rh / 2), label, 48, ink_at="rm", alpha=min(1.0, gg * 3))
        bw = (w - lw - 330) * v / YMAX * gg
        if gg > 0:
            x1 = x + lw + max(2, bw)
            d.rectangle((x + lw, yy + 24, x1, yy + rh - 24), fill=c + (255,))
            if more:                                     # 300 km and more: an arrowhead past the 300 mark
                d.polygon([(x1, yy + 14), (x1 + 46 * gg, yy + rh / 2), (x1, yy + rh - 14)], fill=c + (255,))
                x1 += 46 * gg
            C.text(d, (x1 + 22, yy + rh / 2), s, 52, fill=c, ink_at="lm", alpha=gg)
    d.line([(x + lw, y0 + 10), (x + lw, y0 + 2 * rh)], fill=(200, 210, 230, 255), width=3)
    C.text(d, (x + lw, y0 + 2 * rh + 14), "0", 34, fill=C.PALE, anchor="ma")
    C.text(d, (W / 2, 850), "ほぼ同じ速さ", 64, ink_at="mm", alpha=C.ramp(t, at(2, "ホボ"), 0.3), stroke=6)
    img.alpha_composite(lay)
    return img, C.credits(C.CREDIT_TOWER, C.CREDIT_SUN, "東北新幹線の最高速度: JR東日本",
                          IRASUTOYA_CREDIT)


# ---------------------------------------------------------------- D: 6 分で 20 km 以上 (a schematic, not a map)
def scene_d(t):
    img = bg()
    lay, d = layer()
    s0, s1 = at(3, "タッタ"), at(3, "サキワ") + 0.3
    u = C.ease((t - s0) / (s1 - s0))
    C.clock_label(d, T1 + (T2 - T1) * u)
    C.text(d, (120, 130), f"太陽の高さ {1 + u:.1f} 度", 56, ink_at="lm", stroke=6)
    # the tower at the right, the morning shadow runs to the left (west-north-west), drawn to scale
    tx, gy = 1760, 540
    px_km = 1520 / 43.0
    Lk = L1 + (L2 - L1) * u
    tip = tx - Lk * px_km
    d.line([(160, gy), (tx, gy)], fill=(60, 70, 90, 255), width=3)
    if u > 0:                                                                            # where the tip was
        C.dashed(d, (tx - L1 * px_km, gy), (tip, gy), C.GREY, 6, alpha=0.9)
        C.text(d, (tx - L1 * px_km, gy + 36), f"約 {L1:.0f} km", 44, fill=C.GREY, ink_at="mt")
    C.dashed(d, (tip, gy), (tx, gy), C.WHITE, 8)
    d.ellipse((tip - 16, gy - 16, tip + 16, gy + 16), fill=C.RED + (255,), outline=(0, 0, 0, 255), width=4)
    C.text(d, (max(tip, 330), gy - 40), f"影の先まで 約 {Lk:.0f} km", 52, fill=C.YELLOW, anchor="ms", stroke=6)
    d.polygon([(tx, gy - 150), (tx - 22, gy), (tx + 22, gy)], fill=C.WHITE + (255,), outline=(0, 0, 0, 255), width=4)
    C.text(d, (tx - 40, gy + 36), "東京スカイツリー", 40, ink_at="mt", stroke=6)
    tr = at(3, "ニジュッキロ")
    if t > tr - 0.05:
        a = C.ramp(t, tr, 0.15)
        C.card(d, (330, 690, 1590, 890), a)
        C.text(d, (W / 2, 790), "6 分で 20 km 以上 縮む", int(110 * C.pop(t, tr)), fill=C.YELLOW, ink_at="mm", alpha=a,
               stroke=4)
    img.alpha_composite(lay)
    return img, C.credits(C.CREDIT_TOWER, C.CREDIT_SUN, C.CREDIT_TERRAIN)


# ---------------------------------------------------------------- E: the chart, 6:55 to 12:00
PX0, PX1, PY0, PY1 = 330, 1780, 260, 860


def cx(m):
    return PX0 + (m - X0) / (X1 - X0) * (PX1 - PX0)


def cy(v):
    return PY1 - v / YMAX * (PY1 - PY0)


def chart_axes():
    if "axes" not in _cache:
        lay, d = layer()
        C.text(d, (100, 130), "スカイツリーの影の先の速さ", 52, ink_at="lm", stroke=5)
        for v in (100, 200, 300, 400):
            d.line([(PX0, cy(v)), (PX1, cy(v))], fill=(60, 70, 92, 255), width=2)
            C.text(d, (PX0 - 18, cy(v)), f"時速 {v} km", 36, fill=C.PALE, ink_at="rm")
        C.text(d, (PX0 - 18, cy(0)), "0", 36, fill=C.PALE, ink_at="rm")
        d.line([(PX0, PY0 - 10), (PX0, PY1)], fill=(200, 210, 230, 255), width=3)
        d.line([(PX0, PY1), (PX1, PY1)], fill=(200, 210, 230, 255), width=3)
        for m in (420, 480, 540, 600, 660, 720):
            d.line([(cx(m), PY1), (cx(m), PY1 + 12)], fill=(200, 210, 230, 255), width=3)
            C.text(d, (cx(m), PY1 + 22), hm(m), 38, fill=C.PALE, anchor="ma")
        _cache["axes"] = lay
    return _cache["axes"]


def scene_e(t):
    img = bg()
    img.alpha_composite(chart_axes())
    lay, d = layer()
    d0, d1 = T_E + 0.2, at(4, "オソクナリマス") + 1.0
    head = X0 + (X1 - X0) * C.ease((t - d0) / (d1 - d0))
    if head > X0:
        sel = (SPEED_T > X0) & (SPEED_T < head)
        pts = [(cx(X0), cy(speed_at(X0)))] + [(cx(m), cy(v)) for m, v in zip(SPEED_T[sel], SPEED_V[sel])]
        pts.append((cx(head), cy(speed_at(head))))
        d.line(pts, fill=C.YELLOW + (255,), width=7, joint="curve")
    C.clock_label(d, max(X0, min(X1, head)))
    img.alpha_composite(lay)
    # the shinkansen rides above the top of the curve, the snail waits at noon
    paste(img, ill(TRAIN, 90), cx(X0) + 240, cy(370), C.ramp(t, d0, 0.4))
    tn = at(5, "ショオゴ")
    if t > tn - 0.05:
        paste(img, ill(SNAIL, int(130 * C.pop(t, tn))), cx(X1) - 90, cy(0) - 80 + C.bob(t, amp=3))
    lay, d = layer()
    if t > tn - 0.05:
        x, y = cx(X1), cy(VNOON)
        d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=C.RED + (255,), outline=(0, 0, 0, 255), width=4)
    tl = at(5, "レエテン")
    if t > tl - 0.05:
        a = C.ramp(t, tl, 0.15)
        C.card(d, (1060, 360, 1760, 650), a)
        C.text(d, (1410, 420), "正午", 48, ink_at="mm", alpha=a)
        C.text(d, (1410, 510), "時速 0.3 km", int(96 * C.pop(t, tl)), fill=C.YELLOW, ink_at="mm", alpha=a, stroke=4)
    ts = at(5, "ハッセンチシカ")
    if t > ts - 0.05:
        C.text(d, (1410, 600), "秒速 8 cm", int(60 * C.pop(t, ts)), fill=C.YELLOW, ink_at="mm",
               alpha=C.ramp(t, ts, 0.15), stroke=4)
    img.alpha_composite(lay)
    return img, CALC


# ---------------------------------------------------------------- F: 13 分の 1 of walking
def scene_f(t):
    img = bg()
    paste(img, ill(SNAIL, 280), 1360 - (t - T_F) * 6, 380 + C.bob(t, amp=3))     # it hardly moves
    lay, d = layer()
    C.clock_label(d, 720)
    x, y0, w, lw, rh = 120, 560, 1700, 620, 120
    g1, g2 = C.ramp(t, at(6, "ヒトガ"), 0.6), C.ramp(t, at(6, "ハヤサノ"), 0.6)
    rows = [("人が歩く速さ", WALK, "時速 4 km", C.GREY, g1), ("正午の影の先", VNOON, "時速 0.3 km", C.YELLOW, g2)]
    for k, (label, v, s, c, gg) in enumerate(rows):
        yy = y0 + k * rh
        C.text(d, (x + lw - 24, yy + rh / 2), label, 50, ink_at="rm", alpha=min(1.0, gg * 3))
        bw = (w - lw - 330) * v / 4.4 * gg
        if gg > 0:
            d.rectangle((x + lw, yy + 22, x + lw + max(3, bw), yy + rh - 22), fill=c + (255,))
            C.text(d, (x + lw + bw + 22, yy + rh / 2), s, 50, fill=c, ink_at="lm", alpha=gg)
    d.line([(x + lw, y0 + 10), (x + lw, y0 + 2 * rh - 10)], fill=(200, 210, 230, 255), width=3)
    C.text(d, (x + lw, y0 + 2 * rh + 6), "0", 34, fill=C.PALE, anchor="ma")
    tr = at(6, "ジュウサンブンノ")
    if t > tr - 0.05:
        C.text(d, (600, 320), "約 13 分の 1", int(140 * C.pop(t, tr)), fill=C.YELLOW, ink_at="mm",
               alpha=C.ramp(t, tr, 0.15), stroke=6)
    img.alpha_composite(lay)
    return img, C.credits(C.CREDIT_TOWER, C.CREDIT_SUN, IRASUTOYA_CREDIT)


# ---------------------------------------------------------------- G: the closing card
def scene_g(t):
    img = bg()
    ta, tb = at(7, "アサワ"), at(7, "ショオゴワ")
    paste(img, ill(TRAIN, 190), 560, 330 + C.bob(t, amp=4), C.ramp(t, ta, 0.4))
    paste(img, ill(SNAIL, 230), 1380, 320 + C.bob(t, 0.4, amp=4), C.ramp(t, tb, 0.4))
    lay, d = layer()
    C.card(d, (140, 560, W - 140, 820), C.ramp(t, T_G, 0.4))
    f = C.font(104)
    s1, s2 = "朝は新幹線、", "正午は秒速 8 cm"
    x0 = (W - f.getlength(s1 + s2)) / 2
    C.text(d, (x0, 690), s1, 104, ink_at="lm", alpha=C.ramp(t, ta, 0.3))
    C.text(d, (x0 + f.getlength(s1), 690), s2, 104, ink_at="lm", alpha=C.ramp(t, tb, 0.3))
    img.alpha_composite(lay)
    return img, C.credits(IRASUTOYA_CREDIT)


SCENES = [scene_a, scene_b, scene_c, scene_d, scene_e, scene_f, scene_g]


def frame(t):
    k = max(i for i in range(len(SCENES)) if CUTS[i] <= t)
    base, credit = SCENES[k](t)
    if k > 0 and t < CUTS[k] + FADE:                       # a short crossfade from the scene before
        prev, _ = SCENES[k - 1](t)
        base = Image.blend(prev, base, C.ease((t - CUTS[k]) / FADE))
    lay, d = layer()
    C.subtitles(d, t, ch)
    C.credit_bar(d, credit)
    base.alpha_composite(lay)
    return base


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", type=float, default=0)
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    if a.check:
        print(f"tip {hm(T1)} {L1:.2f} km -> {hm(T2)} {L2:.2f} km ({L1 - L2:.2f} km), noon {VNOON:.3f} km/h")
        for m in (415, 415.5, 418, 421, 425, 430, 439.6, 450, 470.5, 500, 540, 600, 660, 720):
            print(f"  chart {hm(m)} ({m:.1f}): {speed_at(m):7.2f} km/h")
        print(f"  chart max {SPEED_V.max():.1f} km/h at {hm(SPEED_T[SPEED_V.argmax()])}")
    elif a.stills:
        C.contact_sheet(frame, ch, HERE / "out" / "stills.jpg", step=a.stills)
    else:
        print(C.render(frame, ch, HERE / "candidates" / "ch05.mp4"))
