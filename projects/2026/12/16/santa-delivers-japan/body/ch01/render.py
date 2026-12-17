"""Chapter 1 (遠回りの行き先). Script: ../../script.md, section "1."; rules: ../STYLE.md.

    python3 render.py              # candidates/ch01.mp4 (renders the two map shots first if out/mapA, out/mapB are missing)
    python3 render.py --stills 2   # out/stills.jpg
    python3 render.py --rerender   # force the renderer again

Scenes (seconds in the chapter):
  A  0-26.7   globe map (opening's renderer): mysteries, then the camera follows the red road east to Hahajima, Ogasawara
  P1 26.7-36  photos of the Ogasawara-maru, number cards (no airport, 6 days, 24 hours)
  B  36-44.5  globe map: Hahajima -> Chichijima -> 641 km north to Aogashima
  P2 44.5-57  photo of Aogashima's double caldera, number cards
  F  57-63.9  flat map: Aogashima, Hachijo, the Izu islands, Honshu
  C  63.9-74.2 chart: the three long legs and their sum
  Z  74.2-end the three mysteries over the dim night map, answer 1 filled in
Everything semi-transparent is drawn on a transparent layer and alpha_composited (never on the opaque frame).
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import common as c  # noqa: E402
from common import W, H, YELLOW, RED, HILITE, GREY, WHITE, PALE, DARK, text, ramp, ease, pop  # noqa: E402

ch = c.Chapter(1)
lon_r, lat_r, kids_r, cum_r = c.route()
I_LEAP, I_OGA_END, I_AOGA = 803, 810, 811
HEX_Y = "#ffee54"
HEX_R = "#ff3b3b"
DLON, DLAT = 1 / 80, 1 / 120
D_A, T_B0, D_B = 26.7, 36.0, 8.45
T_P1, T_B1, T_P2, T_F, T_C, T_Z = 26.7, 44.45, 57.0, 63.9, 74.2, 74.2


# ---------------------------------------------------------------- shots
def mercy(lat):
    return math.asinh(math.tan(math.radians(lat)))


def unmercy(y):
    return math.degrees(math.atan(math.sinh(y)))


class Cam:
    """The renderer's camera for a 'linear' path with linear easing: keys (t, lon, lat, zoom)."""

    def __init__(self, keys):
        self.keys = keys

    def at(self, t):
        k = self.keys
        if t <= k[0][0]:
            return k[0][1:]
        for a, b in zip(k, k[1:]):
            if t <= b[0]:
                u = (t - a[0]) / (b[0] - a[0])
                lon = a[1] + (b[1] - a[1]) * u
                y = mercy(a[2]) + (mercy(b[2]) - mercy(a[2])) * u
                return lon, unmercy(y), a[3] + (b[3] - a[3]) * u
        return k[-1][1:]

    def proj(self, lon, lat, t):
        cl, ca, z = self.at(t)
        s = 512 * 2 ** z
        x = W / 2 + (lon - cl) / 360 * s
        y = H / 2 - (mercy(lat) - mercy(ca)) / (2 * math.pi) * s
        return x, y


HEAD0, HEAD_T0, HEAD_T1 = 0.36, 3.0, 15.9
LEAP_A = (float(lon_r[I_LEAP - 1]), float(lat_r[I_LEAP - 1]))
LEAP_B = (float(lon_r[I_LEAP]), float(lat_r[I_LEAP]))


def leap_pt(u):
    return LEAP_A[0] + (LEAP_B[0] - LEAP_A[0]) * u, LEAP_A[1] + (LEAP_B[1] - LEAP_A[1]) * u


def head_u(t):
    return HEAD0 + (1 - HEAD0) * min(1.0, max(0.0, (t - HEAD_T0) / (HEAD_T1 - HEAD_T0)))


def cam_a():
    keys = [(0, 129.6, 26.0, 6.95), (HEAD_T0, 129.6, 26.0, 6.95)]
    for t in np.arange(3.5, 12.01, 0.5):
        h = leap_pt(head_u(t))
        z = 6.95 - 0.35 * min(1, (t - 3) / 3.5)
        keys.append((float(t), h[0] - 2.3, 26.0 + 0.3 * min(1, (t - 3) / 4), z))
    keys += [(14.0, 140.3, 26.5, 7.0), (HEAD_T1, LEAP_B[0], LEAP_B[1], 8.0), (18.6, 142.19, 26.86, 9.5), (D_A, 142.19, 26.86, 9.6)]
    return Cam(keys)


CAM_A = cam_a()
CAM_B = Cam([(0, 142.19, 26.86, 9.5), (2.0, 142.19, 26.86, 9.5), (3.7, 140.97, 29.78, 6.4), (6.8, 140.97, 29.78, 6.4),
             (7.5, 139.76, 32.46, 10.0), (8.45, 139.76, 32.46, 10.0)])


def square_poly(i):
    x, y = float(lon_r[i]), float(lat_r[i])
    a, b = DLON / 2, DLAT / 2
    return [[x - a, y - b], [x + a, y - b], [x + a, y + b], [x - a, y + b], [x - a, y - b]]


def glow_png(path, idx, pad=0.04):
    pts = [(lon_r[i], lat_r[i]) for i in idx]
    w0, e0 = min(p[0] for p in pts) - pad, max(p[0] for p in pts) + pad
    s0, n0 = min(p[1] for p in pts) - pad, max(p[1] for p in pts) + pad
    ppd = 3000
    Wp, Hp = round((e0 - w0) * ppd), round((n0 - s0) * ppd)
    im = Image.new("RGBA", (Wp, Hp), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for lo, la in pts:
        x, y = (lo - w0) * ppd, (n0 - la) * ppd
        d.ellipse((x - 40, y - 40, x + 40, y + 40), fill=(255, 238, 84, 200))
    im = im.filter(ImageFilter.GaussianBlur(45))
    a = np.asarray(im).copy()
    a[..., 3] = np.clip(a[..., 3].astype(np.float32) * 2.2, 0, 255).astype(np.uint8)
    Image.fromarray(a).save(path)
    return [float(w0), float(s0), float(e0), float(n0)]


def line(coords, draw=None, show=None, width=5, fade=0.2):
    o = {"type": "line", "coords": [[float(p[0]), float(p[1])] for p in coords], "color": HEX_R, "width": width}
    if draw:
        o["draw"] = draw
    o["show"] = show or [0, 1]
    o["fade"] = fade
    return o


def poly(i, a, b):
    return {"type": "polygon", "coords": square_poly(i), "fill": HEX_Y, "fillOpacity": 0.45, "outline": HEX_Y, "width": 3,
            "show": [a, b], "fade": 0.01}


def base_spec(D, keys, overlays):
    return {
        "width": 1920, "height": 1080, "fps": 30, "projection": "globe", "base": "seamlessphoto", "world": "bluemarble",
        "worldFade": [10.2, 11.4], "background": "#16161d",
        "sky": {"sky-color": "#16161d", "horizon-color": "#383842", "fog-color": "#383842", "sky-horizon-blend": 0.5,
                "horizon-fog-blend": 0.6, "fog-ground-blend": 0.9,
                "atmosphere-blend": ["interpolate", ["linear"], ["zoom"], 0, 1, 5, 1, 7, 0]},
        "dem": "gsi", "hillshade": False, "exaggeration": 1, "fov": 36.87, "creditBar": True, "subtitles": False,
        "shots": [{"duration": D, "ease": "linear", "path": "linear",
                   "keys": [{"t": round(t / D, 5), "center": [lo, la], "zoom": z, "pitch": 0, "bearing": 0}
                            for t, lo, la, z in keys], "overlays": overlays}]}


def make_shots():
    c.map_assets(HERE)
    (HERE / "shots").mkdir(exist_ok=True)
    ob = json.loads((c.OPENING / "shots" / "opening.json").read_text())
    kids_box = next(o["bbox"] for o in ob["shots"][0]["overlays"] if o.get("src", "").endswith("children.png"))
    bb_o = glow_png(HERE / "assets" / "glow_ogasawara.png", range(I_LEAP, I_OGA_END + 1))
    bb_a = glow_png(HERE / "assets" / "glow_aogashima.png", range(I_AOGA, I_AOGA + 3))
    pts = [(float(lon_r[i]), float(lat_r[i])) for i in range(len(lon_r))]
    f = lambda s, D: round(max(0.0, min(1.0, s / D)), 5)

    # --- A
    D = D_A
    leap_static = [leap_pt(u) for u in np.linspace(0, HEAD0, 12)]
    leap_dyn = [leap_pt(u) for u in np.linspace(HEAD0, 1.0, 60)]
    ov = [{"type": "image", "src": "assets/opening/children.png", "bbox": kids_box, "maxzoom": 8, "show": [0, 1], "fade": 0.01},
          {"type": "image", "src": "assets/glow_ogasawara.png", "bbox": bb_o, "show": [f(HEAD_T1, D), 1], "fade": f(1.0, D)},
          line(pts[:I_LEAP], width=5),
          line(leap_static, width=7),
          line(leap_dyn, draw=[f(HEAD_T0, D), f(HEAD_T1, D)], show=[f(HEAD_T0, D), 1], width=7)]
    for i in range(I_LEAP, I_OGA_END + 1):
        ov.append(poly(i, f(16.3, D), 1))
    spec = base_spec(D, CAM_A.keys, ov)
    (HERE / "shots" / "A.json").write_text(json.dumps(spec, ensure_ascii=False))

    # --- B (shot time 0 = chapter time 36.0)
    D = D_B
    ov = [{"type": "image", "src": "assets/glow_ogasawara.png", "bbox": bb_o, "show": [0, f(3.2, D)], "fade": f(0.8, D)},
          {"type": "image", "src": "assets/glow_aogashima.png", "bbox": bb_a, "show": [f(6.8, D), 1], "fade": f(0.8, D)},
          line(pts[:I_LEAP], width=5), line([leap_pt(u) for u in np.linspace(0, 1, 40)], width=7),
          line(pts[I_LEAP:I_OGA_END + 1], draw=[f(0.9, D), f(2.5, D)], show=[f(0.9, D), 1], width=5),
          line(pts[I_OGA_END:I_AOGA + 1], draw=[f(3.0, D), f(6.8, D)], show=[f(3.0, D), 1], width=6)]
    for i in range(I_LEAP, I_OGA_END + 1):
        ov.append(poly(i, 0, f(3.4, D)))
    for i in range(I_AOGA, I_AOGA + 3):
        ov.append(poly(i, f(7.2, D), 1))
    spec = base_spec(D, CAM_B.keys, ov)
    (HERE / "shots" / "B.json").write_text(json.dumps(spec, ensure_ascii=False))


def map_frames(name):
    return sorted((HERE / "out" / name / "frames").glob("*.jpg"))


def ensure_maps(force=False):
    make_shots()
    for name in ("A", "B"):
        if force or not map_frames("map" + name):
            c.render_map(HERE / "shots" / f"{name}.json", HERE, out_name="map" + name)


_fr: dict = {}


def map_frame(name, s):
    fr = _fr.setdefault(name, map_frames("map" + name))
    return Image.open(fr[min(len(fr) - 1, max(0, int(round(s * 30))))]).convert("RGBA")


# ---------------------------------------------------------------- helpers
def layer():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im, "RGBA")


def pin(d, x, y, label, a, dx=26, dy=-40, size=54, anchor="lm"):
    if a <= 0.01:
        return
    d.ellipse((x - 10, y - 10, x + 10, y + 10), fill=WHITE + (int(255 * a),), outline=RED + (int(255 * a),), width=4)
    text(d, (x + dx, y + dy), label, size, anchor=anchor, alpha=a, bold=True, stroke=5)


def hud_common(d, t, t0, km):
    a = ramp(t, t0, 0.5)
    if a > 0:
        c.road_counter(d, km, alpha=a)
        c.legend(d, alpha=a)


def stat_card(d, x, y, w, h, small, big, t, t0, unit="", swatch=None, bigsize=96):
    a = ramp(t, t0, 0.3)
    if a <= 0.01:
        return
    h = int(22 + 50 + 14 + 0.9 * bigsize + 26)      # small heading on top, number below, 14 px or more between
    k = pop(t, t0, 0.35)
    cx, cy = x + w / 2, y + h / 2
    c.card(d, (cx - w / 2 * k, cy - h / 2 * k, cx + w / 2 * k, cy + h / 2 * k), alpha=a)
    if swatch:
        d.rounded_rectangle((x + 30, y + 30, x + 62, y + 62), 5, fill=swatch + (int(255 * a),))
        text(d, (x + 78, y + 24), small, 42, alpha=a, bold=True)
    else:
        text(d, (x + 30, y + 24), small, 42, fill=PALE, alpha=a, bold=True)
    text(d, (x + 30, y + h - 26), big, bigsize, anchor="ls", alpha=a, bold=True)
    if unit:
        text(d, (x + 30 + c.font(bigsize, True).getlength(big) + 14, y + h - 30), unit, 52, fill=PALE, anchor="ls", alpha=a, bold=True)


def cover(img, t, t0, t1, zoom=(1.0, 1.1), focus=(0.5, 0.5)):
    u = ease((t - t0) / max(0.1, t1 - t0))
    z = zoom[0] + (zoom[1] - zoom[0]) * u
    iw, ih = img.size
    sc = max(W / iw, H / ih) * z
    big = img.resize((int(iw * sc) + 1, int(ih * sc) + 1), Image.BICUBIC)
    x, y = int((big.width - W) * focus[0]), int((big.height - H) * focus[1])
    return big.crop((x, y, x + W, y + H)).convert("RGBA")


_ph: dict = {}


def photo(ref):
    if ref not in _ph:
        _ph[ref] = c.photo(ref)
    return _ph[ref]


# ---------------------------------------------------------------- scenes
def scene_A(t):
    base = map_frame("A", t)
    ov, d = layer()
    hu = head_u(t)
    km = float(cum_r[I_LEAP - 1] + (cum_r[I_LEAP] - cum_r[I_LEAP - 1]) * hu)
    hud_common(d, t, HEAD_T0, km)
    if t < 3.8:
        c.mysteries(d, highlight=1 if t >= 1.3 else None, alpha=1 - ramp(t, 2.6, 0.7))
    t_dai = ch.at(0, "ダイトオジマカラ")
    la = ramp(t, t_dai, 0.3) * (1 - ramp(t, 5.6, 0.6))
    if la > 0:
        x, y = CAM_A.proj(131.319, 25.946, t)
        pin(d, x, y, "大東島", la, dx=0, dy=60, size=54, anchor="mm")
    t_sen = ch.at(1, "セン")
    a = ramp(t, t_sen, 0.3) * (1 - ramp(t, 13.2, 0.5))
    if a > 0:
        k = pop(t, t_sen, 0.4)
        c.card(d, (W / 2 - 300 * k, 700 - 80 * k, W / 2 + 300 * k, 700 + 80 * k), alpha=a)
        text(d, (W / 2, 702), "1,083 km", int(100 * k), anchor="mm", alpha=a, bold=True)
    a = ramp(t, ch.at(1, "オガサワラショトオノ"), 0.3) * (1 - ramp(t, 17.0, 0.6))
    if a > 0:
        x, y = CAM_A.proj(142.2, 27.9, t)
        text(d, (x, y), "小笠原諸島", 64, anchor="mm", alpha=a, bold=True, stroke=5)
    a = ramp(t, ch.at(1, "ハハジマデシタ"), 0.3)
    if a > 0:
        x, y = CAM_A.proj(*LEAP_B, t)
        pin(d, x, y, "母島", a, dx=30, dy=-5, size=64)
    a = ramp(t, ch.at(2, "オガサワラショトオニワ"), 0.3)
    if a > 0:
        x, y = CAM_A.proj(142.2, 27.09, t)
        pin(d, x, y, "父島", a, dx=30, dy=-5, size=64)
    stat_card(d, 120, 440, 540, 0, "子どものいるマス", "8", t, ch.at(2, "ハッコ"), "個", swatch=YELLOW)
    stat_card(d, 120, 660, 540, 0, "子ども", "416", t, ch.at(2, "ヨンヒャクジュウ"), "人")
    base.alpha_composite(ov)
    return base


def scene_P1(t):
    s = 31.6
    if t < s:
        im = cover(photo("commons:Ogasawara_Maru_3rd_JAPAN_at_Chichijima_20160918.jpg"), t, T_P1, s, (1.0, 1.1), (0.5, 0.45))
    else:
        im = cover(photo("commons:Ogasawara_Maru_3rd_JAPAN_at_Chichijima_20160915.jpg"), t, s, 36.2, (1.0, 1.1), (0.5, 0.55))
    ov, d = layer()
    stat_card(d, 1180, 100, 640, 0, "小笠原諸島には", "空港なし", t, ch.at(3, "クウコオガ"), bigsize=88)
    stat_card(d, 1180, 320, 640, 0, "東京から船で", "6日に1便", t, ch.at(3, "ムイカニ"), "", bigsize=88)
    stat_card(d, 1180, 540, 640, 0, "かかる時間", "24時間", t, ch.at(3, "ニジュウ"), bigsize=88)
    im.alpha_composite(ov)
    return im


def scene_B(t):
    s = t - T_B0
    base = map_frame("B", s)
    ov, d = layer()
    if s < 2.5:
        km = cum_r[I_LEAP] + (cum_r[I_OGA_END] - cum_r[I_LEAP]) * ease((s - 0.9) / 1.6)
    else:
        km = cum_r[I_OGA_END] + (cum_r[I_AOGA] - cum_r[I_OGA_END]) * min(1.0, max(0.0, (s - 3.0) / 3.8))
    hud_common(d, t, -10, float(km))
    cam = CAM_B
    for name, lon, lat, tt, off in (("母島", 142.156, 26.638, ch.at(4, "ハハジマカラ"), (30, 0)),
                                    ("父島", 142.2, 27.09, ch.at(4, "チチジマエ"), (30, -10))):
        a = ramp(t, tt, 0.3) * (1 - ramp(s, 3.3, 0.5))
        if a > 0:
            x, y = cam.proj(lon, lat, s)
            pin(d, x, y, name, a, dx=off[0], dy=off[1], size=60)
    a = ramp(t, ch.at(4, "ヨンジュウ"), 0.3) * (1 - ramp(s, 7.2, 0.5))
    if a > 0:
        x, y = cam.proj(140.97, 29.78, s)
        c.card(d, (x + 60, y - 70, x + 460, y + 70), alpha=a)
        text(d, (x + 260, y + 2), "641 km", 84, anchor="mm", alpha=a, bold=True)
    a = ramp(t, ch.at(4, "アオガシマエ"), 0.3)
    if a > 0:
        x, y = cam.proj(139.756, 32.462, s)
        pin(d, x, y, "青ヶ島", a, dx=30, dy=-5, size=64)
    base.alpha_composite(ov)
    return base


def scene_P2(t):
    im = cover(photo("commons:Aogasima_maruyama.jpg"), t, T_B1, T_P2, (1.0, 1.12), (0.5, 0.55))
    ov, d = layer()
    ga = np.zeros((H, 900, 4), np.uint8)
    ga[..., :3] = DARK
    ga[..., 3] = (150 * (1 - np.linspace(0, 1, 900)) ** 1.5).astype(np.uint8)[None, :]
    ov.alpha_composite(Image.fromarray(ga), (0, 0))
    stat_card(d, 100, 60, 600, 0, "青ヶ島村の人口", "160", t, ch.at(5, "ヒャク"), "人 (およそ)", bigsize=96)
    stat_card(d, 100, 276, 600, 0, "日本でいちばん", "人口の少ない村", t, ch.at(5, "イチバン"), bigsize=60)
    stat_card(d, 100, 460, 600, 0, "子どものいるマス", "3", t, ch.at(5, "サンコ"), "個", swatch=YELLOW)
    stat_card(d, 100, 676, 600, 0, "子ども", "21", t, ch.at(5, "ニジュウ"), "人")
    im.alpha_composite(ov)
    return im


_flat: dict = {}


def scene_F(t):
    if "m" not in _flat:
        fm = c.FlatMap(139.6, 33.6, 620.0)
        _flat["m"] = fm
        _flat["base"] = Image.alpha_composite(fm.base(), fm.children())
        i = 880
        while not (lon_r[i] < 139.1 and lat_r[i] > 34.7):
            i += 1
        _flat["hon"] = i
    fm, hon = _flat["m"], _flat["hon"]
    wp_t = [57.1, ch.at(6, "ハチジョオジマト"), 58.7, 59.7, 60.8, ch.at(6, "ホンシュウエ")]
    wp_i = [I_AOGA, 814, 843, 864, 892, hon]
    idx = int(np.interp(t, wp_t, wp_i))
    base = _flat["base"].copy()
    ov, d = layer()
    fm.road(d, upto=idx, start=I_AOGA, width=6)
    x, y = fm.xy(lon_r[idx], lat_r[idx])
    d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=WHITE + (255,), outline=RED + (255,), width=4)
    hud_common(d, t, -10, float(cum_r[idx]))
    for name, lo, la, tt, dx, dy, anc in (("八丈島", 139.79, 33.11, ch.at(6, "ハチジョオジマト"), 40, 0, "lm"),
                                          ("伊豆の島々", 139.4, 34.2, ch.at(6, "イズノ"), -50, 0, "rm"),
                                          ("本州", 139.05, 34.8, ch.at(6, "ホンシュウエ"), -40, -30, "rm")):
        a = ramp(t, tt, 0.3)
        if a > 0:
            xx, yy = fm.xy(lo, la)
            pin(d, float(xx), float(yy), name, a, dx=dx, dy=dy, size=56, anchor=anc)
    base.alpha_composite(ov)
    return base


def scene_C(t):
    im, _ = c.canvas()
    ov, d = layer()
    x0, sc = 180, 0.66
    d.line((x0, 130, x0, 790), fill=GREY + (255,), width=3)
    rows = [("311", 311.4, [("沖縄本島", ch.at(7, "オキナワホントオカラ")), (" → 大東島", ch.at(7, "ダイトオジマ"))], 64.01, 66.38),
            ("1,083", 1082.8, [("大東島", ch.at(7, "ダイトオジマカラ")), (" → 母島", ch.at(7, "ハハジマ"))], 66.38, 68.25),
            ("641", 640.5, [("父島", ch.at(7, "チチジマカラ")), (" → 青ヶ島", ch.at(7, "アオガシマ"))], 68.25, 69.95)]
    t_sum = ch.at(7, "ミッツノ")
    for r, (num, v, parts, ta, tb) in enumerate(rows):
        y = 120 + r * 170
        xx = x0 + 24
        for s, tt in parts:
            text(d, (xx, y), s, 56, alpha=ramp(t, tt, 0.3), bold=True)
            xx += c.font(56, True).getlength(s)
        g = ease((t - ta) / 0.7)
        if g > 0:
            col = HILITE if (ta <= t < tb or t >= t_sum) else GREY
            d.rectangle((x0, y + 84, x0 + v * sc * g, y + 150), fill=col + (255,))
            if g > 0.95:
                text(d, (x0 + v * sc + 24, y + 117), f"{num} km", 54, anchor="lm", bold=True, alpha=ramp(t, ta + 0.6, 0.2))
    if t >= t_sum:
        y = 660
        text(d, (x0 + 24, y), "3つの区間の合計", 56, alpha=ramp(t, t_sum, 0.3), bold=True)
        g = ease((t - t_sum) / 1.2)
        xx = x0
        for v in (311.4, 1082.8, 640.5):
            w = v * sc * g
            d.rectangle((xx, y + 84, xx + max(1, w - 4), y + 150), fill=HILITE + (255,))
            xx += w
        tn = ch.at(7, "ニセン")
        a = ramp(t, tn, 0.3)
        if a > 0:
            k = pop(t, tn, 0.4)
            text(d, (x0 + 2035 * sc * g + 24, y + 117), "2,035 km", int(72 * k), anchor="lm", alpha=a, bold=True)
    im.alpha_composite(ov)
    return im


def scene_Z(t):
    if "z" not in _flat:
        fm = c.japan()
        _flat["z"] = Image.alpha_composite(fm.base(), fm.children())
    base = _flat["z"].copy()
    ov, d = layer()
    tz = ch.at(8, "トオイ")
    ans = "小笠原諸島の母島" if t >= tz else None
    c.mysteries(d, answers={1: ans} if ans else None, highlight=1, alpha=ramp(t, T_Z, 0.6))
    if ans:
        u = (t - tz) / 0.8
        if 0 <= u <= 1:
            wd = max(230, c.font(46).getlength(ans) + 60)
            x1, y = W - 330, 230
            g = 30 * ease(u)
            d.rounded_rectangle((x1 - wd - g, y + 22 - g, x1 + g, y + 106 + g), 12 + int(g), outline=WHITE + (int(255 * (1 - u)),), width=4)
    base.alpha_composite(ov)
    return base


CR_A = (c.CREDIT_CENSUS, c.CREDIT_ROUTE, c.CREDIT_MAP, c.CREDIT_EARTH)
SCENES = [(0, T_P1, scene_A, CR_A),
          (T_P1, T_B0, scene_P1, ("写真: Ootahara / Wikimedia Commons (CC0)",)),
          (T_B0, T_B1, scene_B, CR_A),
          (T_B1, T_P2, scene_P2, ("写真: Soica2001 / Wikimedia Commons (パブリックドメイン)", c.CREDIT_CENSUS)),
          (T_P2, T_F, scene_F, (c.CREDIT_CENSUS, c.CREDIT_ROUTE, c.CREDIT_EARTH)),
          (T_F, T_Z, scene_C, (c.CREDIT_ROUTE,)),
          (T_Z, 1e9, scene_Z, (c.CREDIT_CENSUS, c.CREDIT_ROUTE, c.CREDIT_EARTH))]
XF = 0.3


def frame(t: float):
    i = next(k for k, s in enumerate(SCENES) if s[0] <= t < s[1])
    a, b, fn, cr = SCENES[i]
    im = fn(t)
    if i > 0 and t - a < XF:
        pb, pfn = SCENES[i - 1][1], SCENES[i - 1][2]
        prev = pfn(min(t, pb - 1 / 30))
        im = Image.blend(prev.convert("RGB"), im.convert("RGB"), ease((t - a) / XF)).convert("RGBA")
    ov, d = layer()
    c.subtitles(d, t, ch)
    c.credit_bar(d, c.credits(*cr))
    im.alpha_composite(ov)
    return im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", type=float)
    ap.add_argument("--rerender", action="store_true")
    a = ap.parse_args()
    ensure_maps(a.rerender)
    if a.stills:
        print(c.contact_sheet(frame, ch, HERE / "out" / "stills.jpg", a.stills))
    else:
        print(c.render(frame, ch, HERE / "candidates" / "ch01.mp4"))


if __name__ == "__main__":
    main()
