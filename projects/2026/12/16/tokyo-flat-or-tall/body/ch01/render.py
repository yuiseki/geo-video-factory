"""Chapter 1 「東京の床を数える」: how the floor of the 23 wards was counted, the PLATEAU pitfall, 689 km² and 731 km².

    python render.py              # candidates/ch01.mp4 (1920x1080, 30 fps, H.264 + MP3, as long as out/ch01/voice.wav)
    python render.py --stills 2   # out/stills.jpg (one frame every 2 s)

Scenes (the cuts follow the narration's lines):
  1  3D       Nishi-Shinjuku before it sinks (the opening's first frame), slow push
  2  diagram  a two-storey house in section; both floors coral, then side by side: 延べ床面積 = 1階 + 2階
  3  diagram  the formula row (真上から見た面積 x 階数, then x 係数 0.4〜0.9) over a box building, then a tower
              whose upper floors are slimmer; then PLATEAU and the Tokyo survey under the same formula
  4  3D       Nishi-Shinjuku close (packaging still), slow push; 落とし穴が 1つ
  5  diagram  one building cracks into 3 parts, each wearing the whole building's 4,000 m²; summed it is 3x;
              +27 % card; the parts join again
  6  card     23区の床 689 km²
  7  shapes   the floor (a 23-wards-shaped plate of 689 km²) and Lake Biwa at the same scale; then the floor as
              plates stacked inside the buildings, on the 23 wards
  8  card     PLATEAU 689 km² and the Tokyo survey 731 km² as bars from 0; 差 6 %

Lake Biwa's outline: GSI vector tiles (experimental_bvmap z9, waterarea), cached in REPO/tmp/.cache/tokyo-flat-or-tall/
biwa/biwa.geojson (Seta river cut at 35.0 N). The shape is drawn only; the number on screen is the official 669 km².
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import common as C  # noqa: E402
from common import (CORAL, CARD, GREY, H, PALE, W, WHITE, card, credit_bar, credits, ease, font, ramp,  # noqa: E402
                    subtitles, text)

ch = C.Chapter(1)
BIWA = C.REPO / "tmp" / ".cache" / "tokyo-flat-or-tall" / "biwa" / "biwa.geojson"
WARDS = C.REPO / "tmp" / ".cache" / "tokyo-flat-or-tall" / "packaging" / "wards23.geojson"
CREDIT_BIWA = "琵琶湖の形: 国土地理院 ベクトルタイル (地理院タイル) をもとに作成"
FADE = 0.4

# ---------------------------------------------------------------- times
T = {
    "floor": ch.at(1, "ノベユカ"), "f1": ch.at(1, "イッカイト"), "f2": ch.at(1, "ニカイノ"), "sum": ch.at(1, "タシタ"),
    "foot": ch.at(2, "マウエカラ"), "storeys": ch.at(2, "カイスウオ"),
    "slim": ch.at(3, "ホソクナル"), "survey": ch.at(3, "トオキョオトノ"), "fac": ch.at(3, "レイテン"),
    "less": ch.at(3, "スクナメニ"),
    "pl": ch.at(4, "プラトオノ"), "same": ch.at(4, "オナジ"),
    "pit": ch.at(5, "オトシアナガ"),
    "parts": ch.at(6, "ブブンニ"), "each": ch.at(6, "ドノ"),
    "add": ch.at(7, "タスト"), "p27": ch.at(7, "ニジュウ"), "back": ch.at(7, "ヒトツニ"),
    "n689": ch.at(8, "ロッピャク"),
    "biwa": ch.at(9, "ビワコト"), "stack": ch.at(9, "ビワコホドノ"), "many": ch.at(9, "ナンマイニモ"),
    "n731": ch.at(10, "ナナヒャク"), "diff": ch.at(10, "ロクパアセントホドデシタ"),
}
CUTS = [ch.at(i) - 0.25 for i in (1, 2, 5, 6, 8, 9, 10)]   # scene k runs from CUTS[k-1] to CUTS[k]

BG = C.dark_bg()
SINK0 = C.sink_frame(0)
NEAR = C.still("shinjuku-near")


def canvas(base=None):
    # RGB: Pillow 11 does not blend translucent fills into an RGBA image (it replaces the pixels), only into RGB
    im = (base or BG).convert("RGB")
    return im, ImageDraw.Draw(im, "RGBA")


def rgba(c, a):
    return tuple(c[:3]) + (int(255 * max(0.0, min(1.0, a))),)


def pop(t, t0, d=0.45):
    """1 -> 1.12 -> 1 over d seconds from t0 (for the thing to look at)."""
    u = (t - t0) / d
    return 1.0 + 0.12 * math.sin(math.pi * u) if 0 <= u <= 1 else 1.0


def tag(d, cx, y, s, size, alpha, colour=CORAL, fill=CARD):
    """A rounded label centred at (cx, y) (y is the middle)."""
    if alpha <= 0.01:
        return
    f = font(size)
    w = f.getlength(s) + size * 0.9
    h = size * 1.45
    d.rounded_rectangle((cx - w / 2, y - h / 2, cx + w / 2, y + h / 2), 12, fill=rgba(fill, 0.92 * alpha),
                        outline=rgba(colour, alpha), width=3)
    text(d, (cx, y), s, size, fill=colour, anchor="mm", alpha=alpha)


# ---------------------------------------------------------------- 1. 3D Nishi-Shinjuku
def s_3d_start(t):
    im = C.push(SINK0, t, 0.0, CUTS[0] + FADE, zoom=(1.0, 1.07), focus=(0.45, 0.45)).convert("RGB")
    return im, credits(C.CREDIT_PP)


# ---------------------------------------------------------------- 2. the two-storey house
HX0, HX1, GROUND = 260, 860, 800
SLAB_1F = (HX0 + 14, GROUND - 22, HX1 - 14, GROUND - 2)
SLAB_2F = (HX0 + 14, 548, HX1 - 14, 568)


def s_house(t):
    im, d = canvas()
    text(d, (W / 2, 120), "数えるのは 床の広さ (延べ床面積)", 60, anchor="mm", alpha=ramp(t, T["floor"] - 0.1))
    # the house in section: walls and roof pale, the floors coral
    d.line((120, GROUND, 980, GROUND), fill=rgba(GREY, 1), width=4)
    d.rectangle((HX0, 330, HX1, GROUND), outline=rgba(PALE, 1), width=6)
    d.polygon([(HX0 - 50, 334), ((HX0 + HX1) / 2, 190), (HX1 + 50, 334)], outline=rgba(PALE, 1), width=6)
    d.rectangle((HX0 + 80, 400, HX0 + 200, 480), outline=rgba(PALE, 0.7), width=4)       # windows
    d.rectangle((HX1 - 200, 400, HX1 - 80, 480), outline=rgba(PALE, 0.7), width=4)
    d.rectangle((HX1 - 190, 640, HX1 - 100, GROUND - 22), outline=rgba(PALE, 0.7), width=4)  # door
    a1, a2 = ramp(t, T["f1"] - 0.1), ramp(t, T["f2"] - 0.1)
    for slab, a, lab, t0 in ((SLAB_1F, a1, "1階の床", T["f1"]), (SLAB_2F, a2, "2階の床", T["f2"])):
        if a > 0:
            d.rectangle(slab, fill=rgba(CORAL, 0.35 + 0.65 * a))
            text(d, ((slab[0] + slab[2]) / 2, slab[1] - 26), lab, int(44 * pop(t, t0)), fill=CORAL, anchor="ms",
                 alpha=a, stroke=4)
    # both floors fly out to the right and lie side by side
    u = ease((t - T["sum"]) / 0.9)
    if t >= T["sum"]:
        sw = 380
        targets = [(1040, 700), (1040 + sw + 40, 700)]
        for slab, (tx, ty) in zip((SLAB_1F, SLAB_2F), targets):
            x0 = slab[0] + (tx - slab[0]) * u
            y0 = slab[1] + (ty - slab[1]) * u
            w = (slab[2] - slab[0]) + (sw - (slab[2] - slab[0])) * u
            d.rectangle((x0, y0, x0 + w, y0 + 36), fill=rgba(CORAL, 1))
        a = ramp(t, T["sum"] + 0.7)
        text(d, (1040 + sw / 2, 680), "1階", 44, fill=CORAL, anchor="ms", alpha=a)
        text(d, (1040 + sw + 40 + sw / 2, 680), "2階", 44, fill=CORAL, anchor="ms", alpha=a)
        text(d, (1040 + sw + 20, 690), "+", 56, anchor="ms", alpha=a)
        text(d, (1040 + sw + 20, 520), "延べ床面積 = 1階 + 2階", int(60 * pop(t, T["sum"] + 0.7)), anchor="mm",
             alpha=a)
    return im, credits()


# ---------------------------------------------------------------- 3. the formula
TERMS = [("床の広さ", WHITE), ("=", None), ("真上から見た面積", CORAL), ("×", None), ("階数", CORAL),
         ("×", None), ("係数", CORAL)]


def formula(d, t):
    size = 58
    f = font(size)
    widths = [f.getlength(s) + (60 if c else 30) for s, c in TERMS]
    appear = [CUTS[1], CUTS[1], T["foot"], T["storeys"], T["storeys"], T["fac"], T["fac"]]
    shown = [ramp(t, a - 0.1) for a in appear]
    total = sum(widths[:5]) + (sum(widths[5:]) * ease((t - T["fac"] + 0.1) / 0.4) if t >= T["fac"] - 0.1 else 0)
    x = (W - total) / 2
    y = 170
    for (s, c), w, a, t0 in zip(TERMS, widths, shown, appear):
        if a > 0:
            if c:
                d.rounded_rectangle((x + 8, y - 50, x + w - 8, y + 50), 14, fill=rgba(CARD, a),
                                    outline=rgba(c, a), width=3)
            text(d, (x + w / 2, y), s, int(size * (pop(t, t0) if c and t0 != CUTS[1] else 1)),
                 fill=c or WHITE, anchor="mm", alpha=a)
        x += w
        if s == "係数":
            a = ramp(t, T["fac"] + 0.3)
            text(d, (x - w / 2, y + 100), "0.4〜0.9", 48, fill=CORAL, anchor="mm", alpha=a)


def box_building(d, t, alpha):
    """A plain box building in section: 6 floors of the same width; the footprint on top, the count on the side."""
    if alpha <= 0.01:
        return
    x0, x1, n, fh = 700, 1220, 6, 72
    for k in range(n):
        y = GROUND - k * fh
        d.rectangle((x0, y - fh, x1, y), outline=rgba(PALE, alpha * 0.8), width=3)
        a = alpha * ramp(t, T["storeys"] + 0.1 * k, 0.25)
        d.rectangle((x0 + 6, y - 16, x1 - 6, y - 2), fill=rgba(CORAL, a))
    d.line((80, GROUND, W - 80, GROUND), fill=rgba(GREY, alpha), width=4)
    a = alpha * ramp(t, T["foot"])
    top = GROUND - n * fh
    d.polygon([(x0, top), (x1, top), (x1 + 70, top - 60), (x0 + 70, top - 60)], fill=rgba(CORAL, 0.85 * a))
    text(d, (x0 - 40, top - 20), "真上から見た面積", 48, fill=CORAL, anchor="rm", alpha=a)
    a = alpha * ramp(t, T["storeys"] + 0.6)
    text(d, (x1 + 60, GROUND - n * fh / 2), f"階数 {n}", 52, fill=CORAL, anchor="lm", alpha=a)


def tower(d, t, alpha):
    """A tower whose upper floors are slimmer: footprint x storeys would count the ghost floors (dashed)."""
    if alpha <= 0.01:
        return
    cx, fh = 900, 40
    pod, top = (560, 1240), (790, 1010)
    n_pod, n_top = 3, 11
    ghost = alpha * (1 - ramp(t, T["less"] - 0.2, 0.6))
    for k in range(n_pod + n_top):
        y = GROUND - k * fh
        x0, x1 = pod if k < n_pod else top
        d.rectangle((x0, y - fh, x1, y), outline=rgba(PALE, alpha * 0.8), width=3)
        d.rectangle((x0 + 5, y - 10, x1 - 5, y - 2), fill=rgba(CORAL, alpha))
        if k >= n_pod and ghost > 0.01:     # the floor that 真上から見た面積 x 階数 would add
            for xa, xb in ((pod[0], top[0]), (top[1], pod[1])):
                for xs in range(int(xa) + 4, int(xb) - 4, 26):
                    d.line((xs, y - 6, min(xs + 14, xb - 4), y - 6), fill=rgba(GREY, ghost), width=4)
    d.line((80, GROUND, W - 80, GROUND), fill=rgba(GREY, alpha), width=4)
    text(d, (pod[1] + 60, 380), "上の階ほど細い", 50, anchor="lm", alpha=alpha)
    a = alpha * ramp(t, T["survey"])
    text(d, (pod[1] + 60, 480), "東京都の調査は", 44, fill=PALE, anchor="lm", alpha=a)
    a = alpha * ramp(t, T["fac"])
    text(d, (pod[1] + 60, 570), "係数 0.4〜0.9 で", 50, fill=CORAL, anchor="lm", alpha=a)
    a = alpha * ramp(t, T["less"])
    text(d, (pod[1] + 60, 660), "少なめに数える", 50, fill=CORAL, anchor="lm", alpha=a)


def two_sources(d, t, alpha):
    if alpha <= 0.01:
        return
    y0, y1 = 430, 700
    for k, (title, sub, t0) in enumerate((("PLATEAU の建物", "係数が付いている", T["pl"]),
                                           ("東京都の調査", "土地利用現況調査", T["pl"] + 0.5))):
        a = alpha * ramp(t, t0)
        x0 = 260 + k * 760
        card(d, (x0, y0, x0 + 640, y1), a)
        text(d, (x0 + 320, y0 + 110), title, 58, anchor="mm", alpha=a)
        text(d, (x0 + 320, y0 + 200), sub, 44, fill=PALE, anchor="mm", alpha=a)
        # an arrow up to the formula
        ax = x0 + 320
        d.line((ax, y0 - 20, ax, 320), fill=rgba(CORAL, a), width=6)
        d.polygon([(ax - 18, 330), (ax + 18, 330), (ax, 300)], fill=rgba(CORAL, a))
    a = alpha * ramp(t, T["same"])
    tag(d, W / 2, 790, "同じ式で数えた", int(56 * pop(t, T["same"])), a, colour=WHITE)


def s_formula(t):
    im, d = canvas()
    formula(d, t)
    a_box = 1 - ramp(t, T["slim"] - 0.5, 0.4)
    a_tow = ramp(t, T["slim"] - 0.3, 0.4) * (1 - ramp(t, T["pl"] - 0.45, 0.4))
    box_building(d, t, a_box)
    tower(d, t, a_tow)
    two_sources(d, t, ramp(t, T["pl"] - 0.1, 0.4))
    cr = credits(C.CREDIT_SURVEY) if t < T["pl"] - 0.2 else credits(C.CREDIT_PLATEAU, C.CREDIT_SURVEY)
    return im, cr


# ---------------------------------------------------------------- 4. 3D, the pitfall
def s_3d_pit(t):
    im = C.push(NEAR, t, CUTS[2], CUTS[3] + FADE, zoom=(1.0, 1.08), focus=(0.5, 0.45)).convert("RGB")
    d = ImageDraw.Draw(im, "RGBA")
    a = ramp(t, T["pit"] - 0.15)
    if a > 0:
        s = pop(t, T["pit"])
        card(d, (W / 2 - 560, 110, W / 2 + 560, 330), a)
        text(d, (W / 2, 175), "PLATEAU のデータに", 50, fill=PALE, anchor="mm", alpha=a)
        text(d, (W / 2, 265), "落とし穴が 1つ", int(80 * s), anchor="mm", alpha=a)
    return im, credits(C.CREDIT_PP)


# ---------------------------------------------------------------- 5. one building, three parts
PARTS = [(240, 7), (240, 14), (240, 4)]      # width, floors
PFH = 34


def s_parts(t):
    im, d = canvas()
    crack = ease((t - T["parts"]) / 0.7) * (1 - ease((t - T["back"] - 0.3) / 0.8))
    gap = 70 * crack
    total = sum(w for w, _ in PARTS) + 2 * gap
    shift = -170 * ramp(t, T["p27"] - 0.2, 0.6) * (1 - ramp(t, T["back"] + 0.6, 0.6))
    x = (W - total) / 2 + shift
    d.line((80, GROUND, W - 80, GROUND), fill=rgba(GREY, 1), width=4)
    centres = []
    for k, (w, n) in enumerate(PARTS):
        top = GROUND - n * PFH
        d.rectangle((x, top, x + w, GROUND), fill=rgba(CORAL, 0.6), outline=rgba(CORAL, 1), width=4)
        for f in range(1, n):
            d.line((x + 4, GROUND - f * PFH, x + w - 4, GROUND - f * PFH), fill=rgba(CARD, 0.5), width=2)
        centres.append((x + w / 2, top))
        x += w + gap
    # the whole building's label (before the crack and after joining again)
    hi = min(c[1] for c in centres)
    a_whole = (1 - ramp(t, T["each"] - 0.3, 0.3)) + ramp(t, T["back"] + 1.0, 0.4)
    tag(d, W / 2 + shift, hi - 80, "建物全体 4,000 m²", int(52 * pop(t, T["back"] + 1.0)), min(1, a_whole))
    a_split = ramp(t, T["parts"] + 0.4)
    if t < T["back"] + 0.3:
        text(d, (W / 2 + shift, GROUND + 60), "1棟が 3つの部分に", 46, fill=PALE, anchor="mm",
             alpha=a_split * (1 - ramp(t, T["add"] - 0.2)))
    for k, (cx, top) in enumerate(centres):
        a = ramp(t, T["each"] + 0.35 * k, 0.3) * (1 - ramp(t, T["back"] + 0.4, 0.5))
        tag(d, cx, top - 50, "4,000 m²", int(44 * pop(t, T["each"] + 0.35 * k)), a)
    # summed as they are
    a = ramp(t, T["add"]) * (1 - ramp(t, T["back"] + 0.3, 0.4))
    text(d, (W / 2 + shift, GROUND + 70), "足すと 4,000 + 4,000 + 4,000 = 12,000 m²", 50, anchor="mm", alpha=a)
    a = ramp(t, T["back"] + 1.0)
    text(d, (W / 2 + shift, GROUND + 70), "部分を 1つに戻して 数え直す", 50, anchor="mm", alpha=a)
    # +27 % card
    a = ramp(t, T["p27"] - 0.1) * (1 - ramp(t, T["back"] + 0.6, 0.5))
    if a > 0:
        x0 = 1330
        card(d, (x0, 250, x0 + 520, 640), a)
        text(d, (x0 + 260, 320), "そのまま足すと", 44, fill=PALE, anchor="mm", alpha=a)
        text(d, (x0 + 260, 400), "23区の建物の面積", 44, fill=PALE, anchor="mm", alpha=a)
        text(d, (x0 + 260, 530), "+27 %", int(130 * pop(t, T["p27"])), anchor="mm", alpha=a)
    return im, credits(C.CREDIT_PLATEAU)


# ---------------------------------------------------------------- 6. 689 km²
def big_number(d, t, label, num, t0, colour=CORAL):
    a = ramp(t, t0 - 0.1, 0.3)
    card(d, (360, 250, W - 360, 780))
    text(d, (W / 2, 370), label, 60, anchor="mm")
    text(d, (W / 2, 560), num, int(160 * pop(t, t0, 0.6)), fill=colour, anchor="mm", alpha=a)


def s_689(t):
    im, d = canvas()
    big_number(d, t, "PLATEAU で数えた 23区の床", "689 km²", T["n689"])
    return im, credits(C.CREDIT_PLATEAU)


# ---------------------------------------------------------------- 7. the floor and Lake Biwa
def km_rings(path):
    gj = json.loads(Path(path).read_text())
    polys = [gj["coordinates"]] if gj["type"] == "Polygon" else gj["coordinates"]
    lat0 = 35.5
    kx = 111.32 * math.cos(math.radians(lat0))
    rings = [[(lon * kx, -lat * 110.57) for lon, lat in poly[0]] for poly in polys]
    return rings


def ring_area(r):
    return abs(sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(r, r[1:] + r[:1]))) / 2


def centred(rings):
    xs = [x for r in rings for x, _ in r]
    ys = [y for r in rings for _, y in r]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    return [[(x - cx, y - cy) for x, y in r] for r in rings]


WARD_RINGS = centred(km_rings(WARDS))
WARD_KM2 = sum(ring_area(r) for r in WARD_RINGS)
BIWA_RINGS = centred(km_rings(BIWA))
PXKM = 9.0
FLOOR_SCALE = math.sqrt(689 / WARD_KM2)          # a wards-shaped plate as large as the floor


def shape(d, rings, fill, outline, width):
    """Fill, then the outline as a line (Pillow's polygon(width>1) fills wide outlines of detailed shapes)."""
    for r in rings:
        d.polygon(r, fill=fill)
        d.line(r + [r[0]], fill=outline, width=width, joint="curve")


def poly_px(rings, cx, cy, s=1.0, sy=1.0, dy=0.0):
    return [[(cx + x * s * PXKM, cy + (y * s * PXKM) * sy + dy) for x, y in r] for r in rings]


def s_shapes(t):
    im, d = canvas()
    # part 1: side by side at the same scale
    a1 = 1 - ramp(t, T["stack"] - 0.4, 0.5)
    if a1 > 0.01:
        a = a1 * ramp(t, CUTS[5] + 0.1)
        shape(d, poly_px(WARD_RINGS, 600, 480, FLOOR_SCALE), rgba(CORAL, 0.75 * a), rgba(CORAL, a), 4)
        text(d, (600, 820), "23区の床 689 km²", 56, fill=CORAL, anchor="mm", alpha=a)
        ab = a1 * ramp(t, T["biwa"] - 0.1)
        shape(d, poly_px(BIWA_RINGS, 1330, 470), rgba(WHITE, 0.12 * ab), rgba(WHITE, ab), 5)
        text(d, (1330, 820), "琵琶湖 669 km²", 56, anchor="mm", alpha=ab)
        text(d, (W / 2, 110), "同じ縮尺", 48, fill=PALE, anchor="mm", alpha=ab)
        aa = a1 * ramp(t, ch.at(9, "ホボ"))
        text(d, (965, 480), "ほぼ同じ", int(52 * pop(t, ch.at(9, "ホボ"))), anchor="mm", alpha=aa)
    # part 2: the floor as plates stacked inside the buildings, on the 23 wards (schematic)
    a2 = ramp(t, T["stack"] - 0.2, 0.5)
    if a2 > 0.01:
        cx, cy, sy, base = W / 2, 720, 0.42, 2.3
        shape(d, poly_px(WARD_RINGS, cx, cy, base, sy), rgba(WHITE, 0.10 * a2), rgba(WHITE, a2), 4)
        text(d, (cx + 420, cy + 40), "23区", 52, anchor="lm", alpha=a2)
        n = 9
        for k in range(n):
            ak = a2 * ramp(t, T["stack"] + 0.15 + 0.28 * k, 0.3)
            if ak <= 0.01:
                continue
            s = base * math.sqrt(0.30 * 0.73 ** k)     # schematic: each storey's floor a little smaller
            rise = -14 - 34 * k
            shape(d, poly_px(WARD_RINGS, cx, cy, s, sy, rise), rgba(CORAL, 0.55 * ak), rgba(CORAL, ak), 3)
        a = ramp(t, T["many"] - 0.1)
        text(d, (W / 2, 120), "琵琶湖ほどの床が 建物の中に", 56, anchor="mm", alpha=a2)
        text(d, (W / 2, 200), "何枚にも 重なっている", int(60 * pop(t, T["many"])), fill=CORAL, anchor="mm",
             alpha=a)
    return im, credits(C.CREDIT_PLATEAU, CREDIT_BIWA, C.CREDIT_ADMIN)


# ---------------------------------------------------------------- 8. 689 and 731
def s_731(t):
    im, d = canvas()
    card(d, (120, 170, W - 120, 900))
    grow2 = ease((t - T["n731"] + 0.1) / 0.8)
    talk2 = ramp(t, T["n731"] - 0.1)
    c1 = tuple(int(a + (b - a) * talk2) for a, b in zip(CORAL, GREY))
    rows = [("PLATEAU で数えた床", 689, c1)]
    C.hbars(d, 180, 260, W - 300, rows, 731, row_h=150, size=50, fmt="{:.0f} km²", label_w=620)
    if grow2 > 0:
        C.hbars(d, 180, 410, W - 300, [("東京都の調査で数えた床", 731, CORAL)], 731, row_h=150, size=50,
                fmt="{:.0f} km²", label_w=620, grow=grow2)
    a = ramp(t, T["diff"] - 0.2)
    if a > 0:
        text(d, (W / 2, 690), "2つの数え方の差", 52, fill=PALE, anchor="mm", alpha=a)
        text(d, (W / 2, 800), "6 %", int(120 * pop(t, T["diff"], 0.6)), anchor="mm", alpha=a)
    return im, credits(C.CREDIT_PLATEAU, C.CREDIT_SURVEY)


SCENES = [s_3d_start, s_house, s_formula, s_3d_pit, s_parts, s_689, s_shapes, s_731]


def frame(t):
    k = sum(1 for c in CUTS if t >= c)
    im, cr = SCENES[k](t)
    if k > 0 and t < CUTS[k - 1] + FADE:
        prev, pcr = SCENES[k - 1](t)
        im = Image.blend(prev.convert("RGB"), im.convert("RGB"), ease((t - CUTS[k - 1]) / FADE))
        if t < CUTS[k - 1] + FADE / 2:
            cr = pcr
    im = im.convert("RGB")
    d = ImageDraw.Draw(im, "RGBA")
    subtitles(d, t, ch)
    credit_bar(d, cr)
    return im


if __name__ == "__main__":
    if "--stills" in sys.argv:
        step = float(sys.argv[sys.argv.index("--stills") + 1])
        print(C.contact_sheet(frame, ch, HERE / "out" / "stills.jpg", step=step))
    else:
        print(C.render(frame, ch, HERE / "candidates" / "ch01.mp4"))
