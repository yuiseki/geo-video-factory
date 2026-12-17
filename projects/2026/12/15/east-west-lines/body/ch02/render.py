"""2. 地面の境目 (糸魚川静岡構造線).

    python render.py            # candidates/ch02.mp4
    python render.py --stills   # candidates/stills.jpg

Scenes (seconds of voice.wav):
  0.0- 5.6  photo   フォッサマグナパークの露頭 (西と東の札)
  5.6-15.55 map     中部。赤の線を北の端から引き、糸魚川、諏訪湖、静岡市の札
 15.55-35.75 diagram プレート境界の説 (白の点線、模式図) と 2018年の発表 (最北部は境目ではない)
 35.75-51.05 fireflies いらすとやのホタル 2 匹、西は 2 秒、東は 4 秒で光る
 51.05-62.4 map     列島。線の東を薄く塗り、東の割合の横棒を伸ばす
 62.4-end   map     静岡市へ寄る (カメラの移動)。線が誤差の幅で東西に動き、市の中心が東にも西にもなる
"""
from __future__ import annotations

import math
import sys
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import *  # noqa: E402,F401,F403
import common as C  # noqa: E402

CHAP = 2
META = load_lines(CHAP)
LINES_T = META["lines"]
TOTAL = META["total"]
PHOTOS = C.CACHE / "photos"
IRASUTOYA = C.REPO / "tmp/.cache/irasutoya"

PHOTO_PARK = PHOTOS / "istl_fossa_magna_park_1.jpg"
PHOTO_CREDIT = "写真: Saigen Jiro / Wikimedia Commons (CC0)"
MAP_CREDIT = POP_CREDIT + " / " + LINE_CREDIT
ZOOM_CREDIT = POP_CREDIT + " / 糸魚川静岡構造線は手で置いた12点の折れ線で、誤差は5km程度"
DIAG_CREDIT = "プレートの境目の説の線は模式図 / 2018年の発表: 産業技術総合研究所、名古屋大学 (5万分の1地質図幅「糸魚川」)"
FIRE_CREDIT = "イラスト: いらすとや / 光る間隔: 大場 1988、阿部ほか 2004 の報告による"

RED = LINES["istl"][0]
PREV = ["freq"]
LIT = ["freq", "istl"]


def at(i: int, frac_text: str | None = None) -> float:
    """Start of line i, or the moment inside it where frac_text begins (by character share)."""
    r = LINES_T[i]
    if not frac_text:
        return r["start"]
    k = r["text"].index(frac_text)
    return r["start"] + r["dur"] * k / len(r["text"])


T_NAME = at(0)
T_MAP = 5.6
T_DIAG = 15.55
T_FIRE = 35.75
T_POP = 51.05
T_ZOOM = at(6)
FADE = 0.4

T_ITOI = at(1, "糸魚川")
T_SUWA = at(1, "長野県")
T_SHIZ = at(1, "静岡市")
T_2018 = at(3)
T_NORTH = at(3, "いちばん北")
T_TEMP = at(4, "ただし")
T_EAST = at(5, "東は")
T_SLIDE = at(6, "線の位置")


# ---------- lines at true position when zoomed in ----------

def spread_dx(lid: str) -> float:
    return (C.SPREAD_ORDER.index(lid) - (len(C.SPREAD_ORDER) - 1) / 2) * C.SPREAD


def unspread(cam) -> float:
    """1 = keep the schematic east-west shift (country views), 0 = true position (city views)."""
    return 1 - ramp(math.log(cam[2]), math.log(150), math.log(500))


def draw_true(frame, cam, lid, width, alpha=1.0, draw=1.0, shift=0.0):
    """common.draw_line, but the SPREAD shift fades out as the camera zooms in; shift moves it (degrees)."""
    if alpha <= 0 or draw <= 0:
        return
    k = unspread(cam)
    dx = -spread_dx(lid) * (1 - k) + shift
    col = LINES[lid][0]
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for pts in C.line_parts()[lid]:
        pts = sorted([pts, pts[::-1]], key=lambda p: -p[0][1])[0]
        pts = [(x + dx, y) for x, y in pts]
        sp = [to_screen(cam, *p) for p in C._partial(pts, draw)]
        if len(sp) > 1:
            d.line(sp, fill=(0, 0, 0, int(150 * alpha)), width=int(width + 5), joint="curve")
            d.line(sp, fill=col + (int(255 * alpha),), width=int(round(width)), joint="curve")
    frame.paste(ov, (0, 0), ov)


ISTL_TRUE = [(x - spread_dx("istl"), y) for x, y in C.line_parts()["istl"][0]]


def istl_lon(lat: float) -> float:
    pts = sorted(ISTL_TRUE, key=lambda p: p[1])
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if y0 <= lat <= y1:
            return x0 + (x1 - x0) * (lat - y0) / (y1 - y0) if y1 > y0 else x0
    return pts[0][0] if lat < pts[0][1] else pts[-1][0]


def tint_east_of(frame, cam, shift, alpha):
    """Tint east of the true ISTL moved by `shift` degrees (city view; the cached side layer is 1 km cells)."""
    if alpha <= 0:
        return frame
    pts = sorted(ISTL_TRUE, key=lambda p: -p[1])
    poly = [to_screen(cam, x + shift, y) for x, y in pts]
    top, bot = poly[0], poly[-1]
    poly = [(top[0], -2000)] + poly + [(bot[0], H + 2000), (W + 2000, H + 2000), (W + 2000, -2000)]
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).polygon(poly, fill=int(255 * 0.30 * alpha))
    return Image.composite(Image.new("RGB", (W, H), RED), frame, mask)


# ---------- scenes (each returns the picture without panel, subtitle and credit) ----------

def sc_photo(t):
    return photo_frame(PHOTO_PARK, t, T_MAP + FADE, zoom=(1.0, 1.10), focus=(0.48, 0.30))


CAM_CHUBU = (138.25, 35.95, 300)
PLACES = [("糸魚川", 137.86, 37.04, T_ITOI, (-150, 0)), ("諏訪湖", 138.08, 36.05, T_SUWA, (-140, 0)),
          ("静岡市", 138.38, 34.98, T_SHIZ, (150, 0))]


def sc_chubu(t):
    cam = CAM_CHUBU
    f = night(cam)
    draw_line(f, cam, "freq", width=3, alpha=0.55)
    draw_line(f, cam, "istl", width=6, draw=ramp(t, T_MAP + 0.3, T_MAP + 2.6))
    for name, lo, la, t0, off in PLACES:
        pin(f, cam, lo, la, name, alpha=ramp(t, t0, t0 + 0.4), offset=off, size=40)
    return f


# the plate-boundary hypothesis (schematic): eastern margin of the Sea of Japan, Itoigawa, the ISTL, Suruga Trough
HYPO = [(140.6, 46.0), (140.0, 44.5), (139.4, 43.0), (139.3, 41.5), (139.2, 40.0), (138.9, 38.8),
        (138.3, 37.6), (137.86, 37.04)] + ISTL_TRUE[1:] + [(138.55, 34.7), (138.75, 34.3)]
NORTH_PART = (137.88, 36.85)          # around Itoigawa, the northernmost part of the ISTL
CAM_DIAG = (138.6, 39.0, 75)


@lru_cache(None)
def diag_base() -> Image.Image:
    """Flat land on dark blue, no population lights: a diagram, not the night map."""
    img = Image.new("RGB", (W, H), (36, 36, 44))
    d = ImageDraw.Draw(img)
    gj = json.loads((C.CACHE / "land.geojson").read_text())
    for f in gj["features"]:
        g = f["geometry"]
        polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        for poly in polys:
            ring = [to_screen(CAM_DIAG, *c) for c in poly[0]]
            if len(ring) > 2:
                d.polygon(ring, fill=(63, 63, 70), outline=(78, 90, 120))
    return img


def dotted(d, pts, colour, width=6, dash=16, gap=12, alpha=255):
    seq = [to_screen(CAM_DIAG, *p) for p in pts]
    on, left = True, dash
    for a, b in zip(seq, seq[1:]):
        L = math.dist(a, b)
        s = 0.0
        while s < L:
            step = min(left, L - s)
            p0 = (a[0] + (b[0] - a[0]) * s / L, a[1] + (b[1] - a[1]) * s / L)
            p1 = (a[0] + (b[0] - a[0]) * (s + step) / L, a[1] + (b[1] - a[1]) * (s + step) / L)
            if on:
                d.line([p0, p1], fill=colour + (alpha,), width=width)
            s += step
            left -= step
            if left <= 1e-6:
                on = not on
                left = dash if on else gap


def sc_diag(t):
    cam = CAM_DIAG
    f = diag_base().copy()
    draw_true(f, cam, "istl", width=6)        # the fault itself, solid red
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    u = ramp(t, T_DIAG + 0.4, T_DIAG + 2.4)
    part = C._partial(HYPO, u) if u > 0 else []
    if len(part) > 1:
        dotted(d, part, (255, 255, 255), width=6)
    a = int(255 * ramp(t, T_DIAG + 1.6, T_DIAG + 2.2))
    if a:
        text_box(d, (470, 560), "ユーラシアプレート", size=44, fill=(255, 255, 255, a), bg=(22, 22, 29, int(a * 0.75)))
        text_box(d, (1220, 640), "北アメリカプレート", size=44, fill=(255, 255, 255, a), bg=(22, 22, 29, int(a * 0.75)))
        x, y = to_screen(cam, 139.3, 41.0)
        text_box(d, (x - 30, y), "白の点線: プレートの境目だ、という説", size=34, fill=(255, 255, 255, a),
                 bg=(22, 22, 29, int(a * 0.8)), anchor="rm")
    # 2018: the northernmost part is not a plate boundary
    b = ramp(t, T_2018, T_2018 + 0.4)
    if b:
        text_box(d, (560, 130), "2018年 産業技術総合研究所と名古屋大学の発表", size=36,
                 fill=(255, 255, 255, int(255 * b)), bg=(22, 22, 29, int(220 * b)))
    c = ramp(t, T_NORTH, T_NORTH + 0.5)
    if c:
        x, y = to_screen(cam, *NORTH_PART)
        r = 62
        d.ellipse((x - r, y - r, x + r, y + r), outline=(255, 255, 255, int(255 * c)), width=6)
        k = 22
        d.line((x - k, y - k, x + k, y + k), fill=(255, 255, 255, int(255 * c)), width=8)
        d.line((x - k, y + k, x + k, y - k), fill=(255, 255, 255, int(255 * c)), width=8)
        text_box(d, (x - r - 24, y + 12), "糸魚川のあたりの最北部は、", size=36, fill=(255, 255, 255, int(255 * c)),
                 bg=(22, 22, 29, int(225 * c)), anchor="rs")
        text_box(d, (x - r - 24, y + 34), "プレートの境目ではない", size=36, fill=(255, 255, 255, int(255 * c)),
                 bg=(22, 22, 29, int(225 * c)), anchor="rt")
    f.paste(ov, (0, 0), ov)
    return f


@lru_cache(None)
def firefly(flip: bool) -> Image.Image:
    im = Image.open(IRASUTOYA / "mushi_hotaru.png").convert("RGBA")
    im = im.resize((int(im.width * 0.78), int(im.height * 0.78)), Image.LANCZOS)
    return im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im


@lru_cache(None)
def glow_sprite(r=170) -> Image.Image:
    g = Image.new("L", (r * 2, r * 2), 0)
    ImageDraw.Draw(g).ellipse((r * 0.55, r * 0.55, r * 1.45, r * 1.45), fill=255)
    g = g.filter(ImageFilter.GaussianBlur(r * 0.28))
    sp = Image.new("RGBA", (r * 2, r * 2), (255, 246, 151, 0))
    sp.putalpha(g)
    return sp


def blink(t, t0, period):
    """1 at each flash, fading over 0.9 s: the Genji firefly's slow pulse."""
    if t < t0:
        return 0.0
    ph = (t - t0) % period
    return math.sin(math.pi * ph / 0.9) if ph < 0.9 else 0.0


def sc_fire(t):
    f = Image.new("RGB", (W, H), (22, 22, 29))
    d = ImageDraw.Draw(f)
    # the fault between them, in its own colour
    d.line((960, 170, 960, 700), fill=(0, 0, 0), width=11)
    d.line((960, 170, 960, 700), fill=RED, width=6)
    text_box(d, (960, 130), "糸魚川静岡構造線", size=34, fill=RED)
    t0 = T_FIRE + 0.6
    for x, flip, per, label in [(520, True, 2.0, "西のゲンジボタル  およそ2秒ごとに光る"),
                                (1400, False, 4.0, "東のゲンジボタル  およそ4秒ごとに光る")]:
        bug = firefly(flip)
        bx, by = x - bug.width // 2, 390 - bug.height // 2
        f.paste(bug, (bx, by), bug)
        tail = (bug.width - 130 * 0.78, 470 * 0.78) if flip else (130 * 0.78, 470 * 0.78)
        b = blink(t, t0, per)
        if b > 0:
            g = glow_sprite()
            g2 = g.copy()
            g2.putalpha(g.getchannel("A").point(lambda v: int(v * b)))
            f.paste(g2, (int(bx + tail[0] - g.width / 2), int(by + tail[1] - g.height / 2)), g2)
        text_box(d, (x, 690), label, size=40)
    c = ramp(t, T_TEMP, T_TEMP + 0.4)
    if c:
        card(f, [("ただし、光る間隔は温度で変わるだけ、という実験もある", (255, 255, 255))], alpha=c, y=800, size=42,
             gap=60)
    return f


CAM_JAPAN = (136.4, 37.3, 58)
CAM_SHIZ = (138.40, 35.0, 600)
SHIZ = (138.383, 34.976)          # 静岡市役所 (静岡市の中心)


def slide(t):
    """How far the line moves (degrees lon) to show its ~5 km error: west, then east, then back."""
    e = 0.055
    u = t - T_SLIDE
    if u < 0:
        return 0.0
    if u < 1.4:
        return -e * ease(u / 1.4)
    if u < 3.6:
        return lerp(-e, e, ease((u - 1.4) / 2.2))
    if u < 5.0:
        return lerp(e, 0, ease((u - 3.6) / 1.4))
    return 0.0


def sc_pop(t):
    z = ramp(t, T_ZOOM + 0.2, T_ZOOM + 3.4)
    cam = cam_lerp(CAM_JAPAN, CAM_SHIZ, z) if z > 0 else CAM_JAPAN
    f = night(cam)
    # tint: the cached 1 km side layer while far, a polygon at the true line when close (cross-faded)
    a = ramp(t, T_POP + 0.5, T_POP + 1.5)
    f = tint(f, cam, "istl", a * (1 - z))
    sh = slide(t)
    f = tint_east_of(f, cam, sh, a * z)
    draw_true(f, cam, "freq", width=3, alpha=0.55)
    draw_true(f, cam, "istl", width=6, shift=sh * z)
    if z > 0.85:
        za = ramp(t, T_ZOOM + 3.0, T_ZOOM + 3.5)
        east = SHIZ[0] > istl_lon(SHIZ[1]) + sh
        lab = "静岡市の中心は、線の東" if east else "静岡市の中心は、線の西"
        pin(f, cam, *SHIZ, lab, alpha=za, offset=(0, -56), size=40)
        if t > T_SLIDE - 0.6:
            card(f, [("静岡市の人口 およそ70万人", (255, 255, 255))], alpha=ramp(t, T_SLIDE - 0.6, T_SLIDE - 0.2),
                 y=170, size=48, gap=70)
    g = ramp(t, T_EAST - 0.4, T_EAST)
    out = ramp(t, T_ZOOM - 0.2, T_ZOOM + 0.3)
    if g > 0 and out < 1:
        chart(f, ["freq", "istl"], grow={"istl": ramp(t, T_EAST, T_EAST + 1.4)}, alpha=g * (1 - out),
              title="東の人口の割合")
        if t > T_EAST + 0.8:
            ca = ramp(t, T_EAST + 0.8, T_EAST + 1.2) * (1 - out)
            card(f, [("地面の線の東 6370万人", RED), ("地面の線の西 6244万人", (255, 255, 255))], alpha=ca,
                 y=640, size=52, gap=78)
    return f


SCENES = [(0.0, sc_photo, PHOTO_CREDIT), (T_MAP, sc_chubu, MAP_CREDIT), (T_DIAG, sc_diag, DIAG_CREDIT),
          (T_FIRE, sc_fire, FIRE_CREDIT), (T_POP, sc_pop, MAP_CREDIT)]


def scene_at(t):
    i = max(k for k, s in enumerate(SCENES) if s[0] <= t)
    return i


def sub_text(t: float) -> str:
    """The subtitle; the long firefly line is shown one sentence at a time (it does not fit in two rows)."""
    text = line_at(LINES_T, t)
    if text == LINES_T[4]["text"]:
        a, b = text.split("。", 1)
        return a + "。" if t < T_TEMP else b
    return text


def make_frame(t: float) -> Image.Image:
    i = scene_at(t)
    t0, fn, cr = SCENES[i]
    f = fn(t)
    if i > 0 and t < t0 + FADE:                    # cross-fade from the previous scene
        prev = SCENES[i - 1][1](t)
        f = Image.blend(prev, f, ease((t - t0) / FADE))
    if i == len(SCENES) - 1 and t >= T_ZOOM:
        cr = ZOOM_CREDIT
    on_photo = i == 0 or (i == 1 and t < t0 + FADE)
    panel(f, LIT, flash={"istl": ramp(t, T_NAME, T_NAME + 0.4)}, alpha=0.6 if on_photo else 1.0)
    subtitle(f, sub_text(t))
    credit(f, cr)
    return f


if __name__ == "__main__":
    if "--stills" in sys.argv:
        print(stills(CHAP, make_frame))
    elif "--at" in sys.argv:
        for s in sys.argv[sys.argv.index("--at") + 1:]:
            p = Path(__file__).resolve().parent / "candidates" / f"at_{float(s):05.1f}.png"
            p.parent.mkdir(exist_ok=True)
            make_frame(float(s)).save(p)
            print(p)
    else:
        print(write_video(CHAP, make_frame))
