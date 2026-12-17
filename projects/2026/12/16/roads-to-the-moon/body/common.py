"""Shared parts of the body's chapters (roads-to-the-moon): the chapter's voice and timing, fonts, colours, the
subtitles, the credit bar, the Earth and the Moon to one scale (the opening's last picture), the road line folded
between them, the four kinds of road panel, photos, illustrations, cards, the encoder and the contact sheet.

Chapters import this (each chapter's render.py puts body/ on sys.path); they do not import each other, and they do not
change this file. Every picture here is the opening's (../opening/compose.py), so a chapter cut from the opening or
from another chapter does not jump.
"""
from __future__ import annotations

import json
import math
import os
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

BODY = Path(__file__).resolve().parent
PROJ = BODY.parent
REPO = next(p for p in BODY.parents if (p / "packages" / "pipeline").is_dir())
OPENING = PROJ / "opening"
ASSETS = OPENING / "assets"                       # earth, moon and roads/*.png (made by the opening; not in git)
IRASUTOYA = REPO / "tmp" / ".cache" / "irasutoya"
RENDERER = REPO / "packages" / "renderer" / "dist" / "src" / "render.js"
sys.path.insert(0, str(REPO / "packages" / "pipeline"))

W, H, FPS = 1920, 1080, 30
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
FONT_B = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"

# ---------------------------------------------------------------- one colour, one meaning (the whole video)
ROAD = {"expressway": (255, 122, 26),     # 高速道路, orange
        "national": (79, 195, 255),       # 国道, blue
        "prefectural": (123, 224, 123),   # 都道府県道, green
        "municipal": (240, 240, 240)}     # 市町村道, white
KINDS = [("expressway", "高速道路"), ("national", "国道"), ("prefectural", "都道府県道"), ("municipal", "市町村道")]
CORAL = (255, 102, 85)        # the first part's tower of Tokyo's buildings
SPACE = (200, 210, 230)       # the dotted way to the Moon, the Moon's and the Earth's labels
YELLOW = (255, 238, 84)       # the bar being talked about in a chart (only in charts)
GREY = (150, 158, 176)        # the other bars in a chart
OSM_PURPLE = (190, 150, 255)  # roads drawn on OpenStreetMap beyond the four kinds (paths, tracks, footways): chapter 9 only
PREF_PINK = (255, 120, 180)   # the prefectures shaded by road length (chapter 8 only), darker = shorter
WHITE = (255, 255, 255)
PALE = (205, 214, 232)        # small text
DARK = (22, 22, 29)             # the background of space and of the map's veil

# ---------------------------------------------------------------- the numbers (research/findings.md); never change
KM = {"expressway": 9_201, "national": 56_193, "prefectural": 129_836, "municipal": 1_036_102}   # 道路統計年報 2025
TOTAL_KM = 1_231_333
CUM_KM = {"expressway": 9_201, "national": 65_395, "prefectural": 195_231, "municipal": 1_231_333}
TOWER_KM = 17_137             # the first part's tower (stack-tokyo-buildings, by record)
LAP_KM = 40_075               # the equator
MOON_KM = 384_400             # the mean distance: for the scale only, NEVER on screen or in the narration (owner)
R_EARTH, R_MOON = 6371.0, 1737.4


# ---------------------------------------------------------------- basics
_fonts: dict = {}


def font(size, bold=False):
    k = (int(size), bold)
    if k not in _fonts:
        _fonts[k] = ImageFont.truetype(FONT_B if bold else FONT, int(size), index=0)
    return _fonts[k]


def ease(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)


def ramp(t, a, d=0.35):
    return ease((t - a) / d)


def text(d, xy, s, size, fill=WHITE, anchor="la", bold=False, alpha=1.0, stroke=0):
    if alpha <= 0.01:
        return
    fill = tuple(fill[:3]) + (int(255 * alpha),)
    d.text(xy, s, font=font(size, bold), fill=fill, anchor=anchor, stroke_width=stroke,
           stroke_fill=(0, 0, 0, int(220 * alpha)) if stroke else None)


def kms(v):
    return f"{v:,.0f}"


def canvas(colour=DARK):
    """A new RGBA frame and its drawer. Always draw with ImageDraw.Draw(im, "RGBA") so alpha blends."""
    im = Image.new("RGBA", (W, H), colour + (255,))
    return im, ImageDraw.Draw(im, "RGBA")


# ---------------------------------------------------------------- the chapter's voice
class Chapter:
    """body/out/chNN/lines.json and voice.wav (split_chapters.py), with each line's accent phrases."""

    def __init__(self, n: int):
        self.n = n
        self.dir = BODY / "out" / f"ch{n:02d}"
        self.voice = self.dir / "voice.wav"
        self.lines = json.loads((self.dir / "lines.json").read_text())["lines"]
        with wave.open(str(self.voice)) as w:
            self.total = w.getnframes() / w.getframerate()
        import re
        mine = [r for r in json.loads((BODY / "out" / "timing.json").read_text())["lines"] if int(r["chapter"]) == n]
        self.phrases = [[(re.sub(r"['_]", "", k), t) for k, t in r["phrases"]] for r in mine]

    def at(self, i, kana=None):
        """When line i starts, or one of its accent phrases (kana as VOICEVOX writes it, marks dropped)."""
        l = self.lines[i]
        if kana is None:
            return l["start"]
        for k, t in self.phrases[i]:
            if k.startswith(kana):
                return l["start"] + t
        raise KeyError(f"{kana} not in line {i}: {[k for k, _ in self.phrases[i]]}")

    def end(self, i):
        return self.lines[i]["start"] + self.lines[i]["dur"]


# ---------------------------------------------------------------- furniture: subtitles and the credit bar
def subtitles(d, t, ch: Chapter):
    """The line being spoken, above the credit bar. A line too wide is broken at a full stop, else at the comma
    nearest the middle (the opening's rule)."""
    for l in ch.lines:
        if l["start"] - 0.05 <= t <= l["start"] + l["dur"] + 0.25:
            s = l["text"]
            rows = [s]
            if font(46).getlength(s) > W - 160:
                cuts = [i + 1 for i, c in enumerate(s[:-1]) if c == "。"] or [i + 1 for i, c in enumerate(s) if c == "、"]
                k = min(cuts, key=lambda i: abs(i - len(s) / 2))
                rows = [s[:k], s[k:]]
            for j, row in enumerate(rows):
                size = 46 if font(46).getlength(row) <= W - 120 else 40
                text(d, (W / 2, 1000 - 56 * (len(rows) - 1 - j)), row, size, anchor="ms", stroke=5)


CREDIT_ROADS = "延長: 国土交通省「道路統計年報 2025」"
CREDIT_OSM = "道路: © OpenStreetMap contributors (2026-08-31)"
CREDIT_MAP = "空中写真・標高: 国土地理院"
CREDIT_EARTH = "衛星画像: NASA Blue Marble (NASA GIBS)、月: NASA SVS「CGI Moon Kit」"
CREDIT_TOWER = "建物: 国土交通省 PLATEAU (2025 年度)"
CREDIT_VOICE = "VOICEVOX:四国めたん"


def credits(*parts):
    return "、".join([p for p in parts if p] + [CREDIT_VOICE])


def credit_bar(d, credit: str):
    """Always the very bottom of the frame (y 1050-1080), subtitles or not."""
    d.rectangle((0, H - 30, W, H), fill=(16, 16, 20, 255))
    f = font(15, True)
    size = 15 if f.getlength(credit) < W - 40 else int(15 * (W - 40) / f.getlength(credit))
    text(d, (W / 2, H - 9), credit, size, fill=(160, 172, 196), anchor="ms", bold=True)


# ---------------------------------------------------------------- spheres
_tex: dict = {}


def texture(name):
    """earth: Blue Marble with Japan's roads baked in and the map's dark veil (the opening's Earth); moon."""
    if name in _tex:
        return _tex[name]
    if name == "moon":
        _tex[name] = np.asarray(Image.open(ASSETS / "moon_lroc_color_1k.jpg").convert("RGB")).astype(np.float32) / 255
        return _tex[name]
    tex = Image.open(ASSETS / "earth_bluemarble_4096.jpg").convert("RGBA")
    if name == "earth":
        meta = json.loads((PROJ / "trial" / "out" / "road_raster" / "layers.json").read_text())
        w0, s0, e0, n0 = meta["bbox"]
        box = (round((w0 + 180) / 360 * tex.width), round((90 - n0) / 180 * tex.height),
               round((e0 + 180) / 360 * tex.width), round((90 - s0) / 180 * tex.height))
        for nm in ["prefectural", "municipal", "national", "expressway"]:
            layer = Image.open(ASSETS / "roads" / f"{nm}.png").resize((box[2] - box[0], box[3] - box[1]), Image.BOX)
            a = np.asarray(layer).astype(np.float32)
            a[..., 3] = np.clip(a[..., 3] * 2.2, 0, 255)
            tex.alpha_composite(Image.fromarray(a.astype(np.uint8)), box[:2])
    t = np.asarray(tex.convert("RGB")).astype(np.float32) / 255
    _tex[name] = t * 0.42 + np.array(DARK) / 255 * 0.58 if name == "earth" else t     # "earth_plain": no veil
    return _tex[name]


def sphere(img, tex, cx, cy, r, lon0, lat0, amb=0.35, light=(-0.55, -0.25, 0.8)):
    """An orthographic sphere of radius r px at (cx, cy) facing (lon0, lat0), into img (float HxWx3, 0..1)."""
    if r < 0.5:
        return
    ss = 1 if r > 260 else 3
    x0, x1 = max(0, int(cx - r - 2)), min(img.shape[1], int(cx + r + 3))
    y0, y1 = max(0, int(cy - r - 2)), min(img.shape[0], int(cy + r + 3))
    if x0 >= x1 or y0 >= y1:
        return
    yy, xx = np.mgrid[y0:y1:1 / ss, x0:x1:1 / ss]
    nx, ny = (xx + 0.5 / ss - cx) / r, -(yy + 0.5 / ss - cy) / r
    rho2 = nx * nx + ny * ny
    inside = rho2 <= 1
    nz = np.sqrt(np.clip(1 - rho2, 0, 1))
    p0, l0 = math.radians(lat0), math.radians(lon0)
    lat = np.arcsin(np.clip(nz * math.sin(p0) + ny * math.cos(p0), -1, 1))
    lon = l0 + np.arctan2(nx, nz * math.cos(p0) - ny * math.sin(p0))
    th, tw = tex.shape[:2]
    uu = ((np.degrees(lon) + 180) % 360 / 360 * tw).astype(int) % tw
    vv = np.clip(((90 - np.degrees(lat)) / 180 * th).astype(int), 0, th - 1)
    lx, ly, lz = light
    n = math.sqrt(lx * lx + ly * ly + lz * lz)
    shade = amb + (1 - amb) * np.clip((nx * lx + ny * -ly + nz * lz) / n, 0, 1)
    col = tex[vv, uu] * shade[..., None] * inside[..., None]
    cov = inside.astype(np.float32)
    hh, ww = y1 - y0, x1 - x0
    col = col.reshape(hh, ss, ww, ss, 3).mean((1, 3))
    cov = cov.reshape(hh, ss, ww, ss).mean((1, 3))
    img[y0:y1, x0:x1] = img[y0:y1, x0:x1] * (1 - cov[..., None]) + col


def to_image(img):
    return Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).convert("RGBA")


def big_earth(cx=W / 2, cy=H / 2 + 40, r=430, lon0=150.0, lat0=20.0, plain=False):
    """The Earth large, for laps drawn round it. Returns (RGBA image, project) where project(lon, lat) -> (x, y, seen)."""
    img = np.zeros((H, W, 3), np.float32) + np.array(DARK) / 255
    sphere(img, np.clip(texture("earth_plain" if plain else "earth") * (1.0 if plain else 1.6), 0, 1), cx, cy, r,
           lon0, lat0)
    p0, l0 = math.radians(lat0), math.radians(lon0)

    def project(lon, lat):
        ph, l = math.radians(lat), math.radians(lon) - l0
        x = cx + r * math.cos(ph) * math.sin(l)
        y = cy - r * (math.cos(p0) * math.sin(ph) - math.sin(p0) * math.cos(ph) * math.cos(l))
        seen = math.sin(p0) * math.sin(ph) + math.cos(p0) * math.cos(ph) * math.cos(l) > 0
        return x, y, seen
    return to_image(img), project


# ---------------------------------------------------------------- the Earth and the Moon to one scale
EX, MX, EY = 250.0, 1700.0, 640.0          # the opening's last picture: the Earth's and the Moon's centres
SCALE = (MX - EX) / MOON_KM                # px per km
LEG_DY = 18                                # each fold of a line longer than the way to the Moon runs this much lower


def space_scene(lift=2.3, earth_lat=20.0):
    """The Earth and the Moon to one scale, exactly as the opening ends (and the first part ends). RGBA."""
    img = np.zeros((H, W, 3), np.float32)
    sphere(img, np.clip(texture("earth") * lift, 0, 1), EX, EY, R_EARTH * SCALE, 136.6, earth_lat)
    sphere(img, np.clip(texture("moon") * 1.5, 0, 1), MX, EY, R_MOON * SCALE, 0, 0, amb=0.45)
    return to_image(img)


def space_labels(d, alpha=1.0):
    text(d, (MX, EY - 46), "月", 44, alpha=alpha, anchor="ms", stroke=4)
    text(d, (EX, EY - 46), "地球", 44, alpha=alpha, anchor="ms", stroke=4)


def _x0():
    return EX + R_EARTH * SCALE + 2


def _x1():
    return MX - R_MOON * SCALE - 2


def leg_km():
    """How far a line runs from the Earth's surface to the Moon's at this scale (the opening draws km * SCALE from
    the Earth's surface)."""
    return (_x1() - _x0()) / SCALE


def km_to_xy(km):
    """Where a line `km` long from the Earth ends, folding back at the Moon and at the Earth (a leg per fold, each
    LEG_DY lower)."""
    leg = leg_km()
    k = int(km // leg)
    u = (km - k * leg) / leg
    x0, x1 = _x0(), _x1()
    x = x0 + (x1 - x0) * u if k % 2 == 0 else x1 - (x1 - x0) * u
    return x, EY + 2 + LEG_DY * k


def road_line(d, pieces, upto_km=None, width=7, alpha=1.0, start_km=0.0):
    """Draw pieces [(colour, km), ...] one after another from the Earth (from start_km), folding at the Moon and the
    Earth. upto_km cuts the drawing there (for a line growing). Returns the (x, y) of the tip."""
    leg = leg_km()
    pos = start_km
    tip = km_to_xy(pos)
    for colour, km in pieces:
        end = pos + km
        if upto_km is not None:
            end = min(end, upto_km)
        a = pos
        while a < end - 1e-6:
            nxt = min(end, (math.floor(a / leg + 1e-9) + 1) * leg)
            p, q = km_to_xy(a), km_to_xy(min(nxt, end) - 1e-6)
            d.line((p, q), fill=tuple(colour) + (int(255 * alpha),), width=width)
            if nxt < end:                                   # the turn at the Moon or the Earth
                r = km_to_xy(nxt + 1e-6)
                d.line(((q[0], q[1]), (q[0], r[1])), fill=tuple(colour) + (int(255 * alpha),), width=width)
            a = nxt
        tip = km_to_xy(max(pos, end))
        pos += km
        if upto_km is not None and pos >= upto_km:
            break
    return tip


def tower_line(d, alpha=1.0):
    """The first part's tower of buildings (coral), just above the road line, as in the opening's last picture."""
    d.line((_x0(), EY - 14, _x0() + TOWER_KM * SCALE, EY - 14), fill=CORAL + (int(255 * alpha),), width=7)


def dots_to_moon(d, from_x, y=EY + 2, alpha=1.0, upto=1.0):
    xs = np.arange(from_x + 18, _x1() - 12, 22)
    for i, x in enumerate(xs):
        if len(xs) and i / max(1, len(xs) - 1) <= upto:
            d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=SPACE + (int(200 * alpha),))


# ---------------------------------------------------------------- the four kinds of road (the opening's panel)
def kinds_panel(d, filled: dict, alpha=1.0, highlight=None):
    """Top left, where the opening left it. filled: kind -> km shown (None = "？", in the kind's colour as the opening
    ends with every kind lit). highlight: a kind to strengthen."""
    for i, (k, name) in enumerate(KINDS):
        y = 70 + i * 74
        c = ROAD[k]
        d.rounded_rectangle((72, y + 8, 112, y + 48), 6, outline=c + (int(255 * alpha),), width=3,
                            fill=c + (int(255 * alpha),))
        text(d, (132, y + 2), name, 44, alpha=alpha, stroke=4)
        v = filled.get(k)
        val = f"{kms(v)} km" if v is not None else "？"
        text(d, (470, y + 6), val, 40, fill=c, alpha=alpha, stroke=4,
             bold=k == highlight)


# ---------------------------------------------------------------- Japan flat (cheap, for most map moments)
MAP_BOX = (122.9, 24.0, 146.0, 45.6)       # the road layers' bbox, linear in longitude and latitude
_MAP_K = math.cos(math.radians(35))        # longitude shrunk by cos 35° so Japan has its usual shape
_flat: dict = {}


def map_geom(height=1000, cx=W / 2 + 120, cy=H / 2 - 10):
    """(x0, y0, w, h) of the flat map of Japan on the frame (MAP_BOX drawn there)."""
    w0, s0, e0, n0 = MAP_BOX
    h = height
    w = h * (e0 - w0) * _MAP_K / (n0 - s0)
    return cx - w / 2, cy - h / 2, w, h


def lonlat_xy(lon, lat, height=1000, cx=W / 2 + 120, cy=H / 2 - 10):
    x0, y0, w, h = map_geom(height, cx, cy)
    w0, s0, e0, n0 = MAP_BOX
    return x0 + (lon - w0) / (e0 - w0) * w, y0 + (n0 - lat) / (n0 - s0) * h


def japan_map(layers: dict, height=1000, cx=W / 2 + 120, cy=H / 2 - 10, veil=0.58):
    """Japan flat on the night-dark Blue Marble, the four road layers over it at the given alphas
    (layers: kind -> 0..1, e.g. {"expressway": 1, "national": 0.5}). Same colours and veil as the opening's map. RGBA.
    The layers are drawn in the opening's order (prefectural, municipal, national, expressway on top)."""
    key = (height, round(cx), round(cy), veil)
    if key not in _flat:
        x0, y0, w, h = map_geom(height, cx, cy)
        bm = Image.open(ASSETS / "earth_bluemarble_4096.jpg").convert("RGB")
        # the whole frame's extent in lon/lat, cut from Blue Marble
        w0, s0, e0, n0 = MAP_BOX
        dl, dp = (e0 - w0) / w, (n0 - s0) / h
        lon_a, lon_b, lat_a, lat_b = w0 - x0 * dl, w0 + (W - x0) * dl, n0 + y0 * dp, n0 - (H - y0) * dp
        box = ((lon_a + 180) / 360 * bm.width, (90 - lat_a) / 180 * bm.height,
               (lon_b + 180) / 360 * bm.width, (90 - lat_b) / 180 * bm.height)
        base = bm.resize((W, H), Image.BICUBIC, box=box)
        b = np.asarray(base).astype(np.float32) / 255
        b = b * (1 - veil) + np.array(DARK) / 255 * veil
        lay = {}
        for k in ROAD:
            im = Image.open(ASSETS / "roads" / f"{k}.png").resize((round(w), round(h)), Image.BOX)
            a = np.asarray(im).astype(np.float32)
            a[..., 3] = np.clip(a[..., 3] * 2.2, 0, 255)
            lay[k] = (Image.fromarray(a.astype(np.uint8)), (round(x0), round(y0)))
        _flat[key] = (to_image(b), lay)
    base, lay = _flat[key]
    out = base.copy()
    for k in ["prefectural", "municipal", "national", "expressway"]:
        a = layers.get(k, 0)
        if a > 0.01:
            im, pos = lay[k]
            if a < 0.99:
                im = im.copy()
                im.putalpha(Image.eval(im.getchannel("A"), lambda v, a=a: int(v * a)))
            out.alpha_composite(im, pos)
    return out


# ---------------------------------------------------------------- the map (the opening's renderer)
def map_assets(chdir: Path):
    """Link the opening's road layers under chNN/assets/roads, so a shot JSON in chNN can use
    "assets/roads/<kind>.png" (bbox: road_layers_bbox()) with --project chNN, as the opening does."""
    (chdir / "assets").mkdir(parents=True, exist_ok=True)
    link = chdir / "assets" / "roads"
    if not link.exists():
        link.symlink_to(os.path.relpath(ASSETS / "roads", chdir / "assets"))
    return link


def road_layers_bbox():
    return json.loads((PROJ / "trial" / "out" / "road_raster" / "layers.json").read_text())["bbox"]


def render_map(shot_json: Path, chdir: Path, out_name="map"):
    """Render a shot with the opening's renderer, map layer only (no voice), into chdir/out/<out_name>/frames/*.jpg.
    The caller wraps the whole render.py run in the host's memory limit (STYLE.md)."""
    out = chdir / "out" / out_name
    subprocess.run(["node", str(RENDERER), str(shot_json), "--project", str(chdir), "--out", str(out),
                    "--layer", "map", "--no-voice"], check=True)
    return sorted((out / "frames").glob("*.jpg"))


# ---------------------------------------------------------------- photos and illustrations
def photo(ref):
    from photos import photo_store
    p = photo_store.path(ref)
    if p is None:
        raise FileNotFoundError(f"{ref} is not in the photo store (put it there first, geo-video-materials)")
    return Image.open(p).convert("RGB")


def photo_frame(img: Image.Image, t, t0, t1, zoom=(1.0, 1.08), focus=(0.5, 0.5)):
    """A photo filling the frame, slowly pushing in from t0 to t1. A tall photo sits on a blurred copy of itself."""
    u = ease((t - t0) / max(0.1, t1 - t0))
    z = zoom[0] + (zoom[1] - zoom[0]) * u
    iw, ih = img.size
    if iw / ih >= W / H * 0.85:
        sc = max(W / iw, H / ih) * z
        big = img.resize((int(iw * sc), int(ih * sc)), Image.LANCZOS)
        x = int((big.width - W) * focus[0]); y = int((big.height - H) * focus[1])
        return big.crop((x, y, x + W, y + H)).convert("RGBA")
    back = img.resize((W, int(ih * W / iw)), Image.BILINEAR)
    back = back.crop((0, (back.height - H) // 2, W, (back.height - H) // 2 + H)).filter(ImageFilter.GaussianBlur(30))
    back = Image.eval(back, lambda v: int(v * 0.45))
    sc = H / ih * z
    fg = img.resize((int(iw * sc), int(ih * sc)), Image.LANCZOS)
    y = int((fg.height - H) * focus[1])
    back = back.convert("RGBA")
    back.paste(fg.crop((0, y, fg.width, y + H)), ((W - fg.width) // 2, 0))
    return back


def irasutoya(name: str, height: int) -> Image.Image:
    """A PNG kept in the shared cache (tmp/.cache/irasutoya/<name>), scaled to `height` px."""
    im = Image.open(IRASUTOYA / name).convert("RGBA")
    return im.resize((int(im.width * height / im.height), height), Image.LANCZOS)


def bob(t, phase=0.0, amp=6):
    return int(amp * math.sin(2 * math.pi * (t * 0.6 + phase)))


def card(d, box, alpha=1.0, fill=(22, 22, 29), outline=(120, 140, 180)):
    d.rounded_rectangle(box, 16, fill=fill + (int(232 * alpha),), outline=outline + (int(255 * alpha),), width=2)


# ---------------------------------------------------------------- output
def render(frame, ch: Chapter, out: Path):
    """frame(t) -> RGBA image WITH subtitles and the credit bar drawn last; out: chNN/candidates/chNN.mp4."""
    out.parent.mkdir(parents=True, exist_ok=True)
    n = int(round(ch.total * FPS))
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r",
           str(FPS), "-i", "-", "-i", str(ch.voice), "-c:v", "libx264", "-preset", "medium", "-crf", "18",
           "-pix_fmt", "yuv420p", "-c:a", "libmp3lame", "-b:a", "192k", "-ar", "48000", "-shortest", str(out)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(frame(i / FPS).convert("RGB").tobytes())
    p.stdin.close()
    p.wait()
    return out


def contact_sheet(frame, ch: Chapter, out: Path, step=2.0):
    ts = np.arange(0.2, ch.total, step)
    cols = 4
    sheet = Image.new("RGB", (cols * 480, math.ceil(len(ts) / cols) * 270))
    for k, t in enumerate(ts):
        sheet.paste(frame(float(t)).convert("RGB").resize((480, 270), Image.LANCZOS), ((k % cols) * 480, (k // cols) * 270))
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out, quality=85)
    return out
