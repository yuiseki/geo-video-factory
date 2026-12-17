"""Chapter 10: 結び (the anomaly's result, the edge towns, what Tokyo was, subscribe and like, the comment call).

Scenes
  A  0.0-T_LOW   the Kanto map as chapter 4 left it (map 30 px up, coral floor, cyan edge 28.3 km, the label
                 「平屋の東京 半径28 km」, the 23 wards in white); the four edge towns light as the voice names them,
                 one brighter beat of the edge at 「ほぼ同時に」
  B  T_LOW-end   cross-fade at 「低い建物が」 to the opening's Nishi-Shinjuku after sinking (sink_frame(498)), a slow
                 push; at line 4 it darkens and two cards come in: subscribe + like, then the comment call.
                 Ends on the dark frame with both cards.

  python render.py            -> candidates/ch10.mp4
  python render.py --stills 2 -> out/stills.jpg
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import common as C  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

ch = C.Chapter(10)
W, H = C.W, C.H

# ---------------------------------------------------------------- timing
T_TOKORO = ch.at(1, "トコロザワ")
T_KASHIWA = ch.at(1, "カシワ")
T_YOKO = ch.at(1, "ヨコハマ")
T_CHIBA = ch.at(1, "チバノ")
T_SAME = ch.at(1, "ホボ")
T_LOW = ch.at(2, "ヒクイ")                 # cross-fade to the 3D city
T_DARK = ch.at(3) - 0.3                    # the picture sinks into the dark
T_CARD1 = ch.at(3, "チャンネルトオロクト")
T_CARD2 = ch.at(4)
XFADE = 0.9

CR_MAP = C.credits(C.CREDIT_GSI, C.CREDIT_PLATEAU, "建ぺい率: " + C.CREDIT_SURVEY, C.CREDIT_ADMIN)
CR_3D = C.credits(C.CREDIT_PP)


def bump(t, t0, d=0.45):
    u = (t - t0) / d
    return math.sin(math.pi * u) if 0 < u < 1 else 0.0


# ================================================================ scene A: the map (chapter 4's look)
SHIFT = 30        # as chapter 4: the map sits 30 px higher; the credit bar covers the gap
R_ANGLE = math.radians(-60)
R2 = C.LAYOUTS[1][2]          # 28.3 km (PLATEAU floor, today's roads and gardens)

KM = C.KantoMap()


def make_map_base():
    base = KM.base()
    KM.draw_wards(base, 1.0)
    img = Image.new("RGBA", (W, H), (16, 16, 20, 255))
    img.alpha_composite(base, (0, 0), (0, SHIFT))
    img = img.convert("RGB")
    d = ImageDraw.Draw(img, "RGBA")           # RGB under an RGBA draw: the floor blends (STYLE.md)
    cx, cy = KM.cx, KM.cy - SHIFT
    r = KM.km(R2)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=C.CORAL + (int(255 * 0.30),))
    # the radius line and the subject label, as chapter 4 left them
    ex, ey = cx + r * math.cos(R_ANGLE), cy - r * math.sin(R_ANGLE)
    d.line((cx, cy, ex, ey), fill=(0, 0, 0, 90), width=9)
    d.line((cx, cy, ex, ey), fill=C.CYAN + (255,), width=5)
    C.text(d, (ex + 22, ey + 6), "平屋の東京 半径28 km", 50, fill=C.CYAN, anchor="lm", stroke=7)
    return img, (cx, cy, r)


MAP_BASE, (CX, CY, RPX) = make_map_base()


def ring(d, width, a=1.0):
    A = int(255 * a)
    for w_, c in ((width + 5, (0, 0, 0, A // 3)), (width, C.CYAN + (A,))):
        d.ellipse((CX - RPX, CY - RPX, CX + RPX, CY + RPX), outline=c, width=w_)


def label(d, place, s, a, side, scale=1.0, lift=0.0, size=42):
    if a <= 0.01:
        return
    p = C.PLACES[place]
    x, y = KM.xy(p["lon"], p["lat"])
    y -= SHIFT
    r = 11 * scale
    d.ellipse((x - r - 4, y - r - 4, x + r + 4, y + r + 4), fill=(0, 0, 0, int(200 * a)))
    d.ellipse((x - r, y - r, x + r, y + r), fill=C.YELLOW + (int(255 * a),))
    sz = int(round(size * scale))
    if side == "above":
        C.text(d, (x, y - 26 - lift), s, sz, fill=C.YELLOW, anchor="ms", alpha=a, stroke=6)
    else:
        C.text(d, (x, y + 30 + sz * 0.8 - lift), s, sz, fill=C.YELLOW, anchor="ms", alpha=a, stroke=6)


TOWNS = [("所沢市役所", "所沢", T_TOKORO, "above"),
         ("柏市役所", "柏", T_KASHIWA, "above"),
         ("横浜市役所 (関内)", "横浜", T_YOKO, "below"),
         ("幕張 (千葉市美浜区)", "千葉", T_CHIBA, "above")]


def scene_a(t):
    im = MAP_BASE.copy()
    d = ImageDraw.Draw(im, "RGBA")
    ring(d, 7 + int(4 * bump(t, T_SAME, 0.8)))     # one brighter beat at 「ほぼ同時に」: the four share the edge
    for place, s, ts, side in TOWNS:
        u = C.ramp(t, ts, 0.35)
        label(d, place, s, u, side, 1 + 0.18 * bump(t, ts, 0.5), lift=14 * (1 - u))
    return im, CR_MAP


# ================================================================ scene B: Nishi-Shinjuku, all one storey
CITY = C.sink_frame(498).convert("RGB")
DARKEN = 0.68


def scene_b(t):
    im = C.push(CITY, t, T_LOW, ch.total, zoom=(1.0, 1.10), focus=(0.5, 0.55)).convert("RGB")
    k = DARKEN * C.ramp(t, T_DARK, 1.0)
    if k > 0:
        im = Image.blend(im, Image.new("RGB", (W, H), C.DARK), k)
    d = ImageDraw.Draw(im, "RGBA")
    a = C.ramp(t, T_CARD1, 0.5)
    if a > 0:
        C.card(d, (360, 150, 1560, 400), a)
        C.text(d, (W / 2, 250), "この動画が面白いと思ったら", 44, fill=C.PALE, alpha=a, anchor="ms", bold=True)
        C.text(d, (W / 2, 360), "チャンネル登録 と 高評価", 92, alpha=a, anchor="ms")
    b = C.ramp(t, T_CARD2, 0.5)
    if b > 0:
        C.card(d, (240, 460, 1680, 800), b)
        C.text(d, (W / 2, 590), "あなたの街を 平屋にしたら？", 88, alpha=b, anchor="ms")
        C.text(d, (W / 2, 720), "調べてほしい地理のアイデアも コメント欄へ", 56, fill=C.PALE, alpha=b, anchor="ms",
               bold=True)
    return im, CR_3D


# ================================================================ frame
def frame(t):
    if t < T_LOW:
        im, cr = scene_a(t)
    else:
        im, cr = scene_b(t)
        if t < T_LOW + XFADE:
            prev, _ = scene_a(t)
            im = Image.blend(prev, im, C.ease((t - T_LOW) / XFADE))
            cr = CR_MAP if t < T_LOW + XFADE / 2 else CR_3D
    d = ImageDraw.Draw(im, "RGBA")
    C.subtitles(d, t, ch)
    C.credit_bar(d, cr)
    return im


if __name__ == "__main__":
    if "--stills" in sys.argv:
        step = float(sys.argv[sys.argv.index("--stills") + 1])
        print(C.contact_sheet(frame, ch, HERE / "out" / "stills.jpg", step=step))
    elif "--at" in sys.argv:
        (HERE / "out").mkdir(exist_ok=True)
        for s in sys.argv[sys.argv.index("--at") + 1:]:
            frame(float(s)).convert("RGB").save(HERE / "out" / f"at_{s}.jpg", quality=88)
    else:
        print(C.render(frame, ch, HERE / "candidates" / "ch10.mp4"))
