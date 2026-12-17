"""The opening, drawn frame by frame in Python and timed to the narration (out/voice/timing.json).

    python3 narration.py                                   # the voice first
    python3 compose.py <T001100.parquet> [--stills 2]      # candidates/opening.mp4 (1920x1080, 30 fps, H.264 + MP3)

The cuts (keys of narration.LINES):
  sign    a real sign in Nishiwaki: "ここは、東経135度北緯35度が交差する「日本のへそ」西脇市" (Chris Gladis, CC BY 2.0)
  navel   the camera moves in on the sign; the coordinates are marked (cyan) and then 日本のへそ (yellow), on the words,
          each line placed on the measured ink of the sign
  claim   cross-fade to Japan drawn only from where people live (the 2020 census, 1 km squares, as lights on black),
          near Nishiwaki: the 135 E meridian and the 35 N parallel (cyan, dashed) cross at a yellow pin
  doubt   a '?' comes into the pin
  lights  the camera pulls out to the whole of Japan ("この光は、日本人が住んでいる場所です")
  count   1億2614万人; the panel of the seven centres appears, 0/7 with seven empty slots
  land    pins drop on the words: 岐阜県 (1), 長野県 (2), 静岡県 (1)
  sea     three pins drop on the sea: 7/7
  tokyo   a white pin on Tokyo station, struck through in red
  circle  the circle that holds half of Japan's people, at its true size but off the coast, with a '?'
  move    a bar of years runs from 1920 to 2020; the circle does not move (where it went is the body's)
The centres are at their computed places (../trial/*.json) and unnamed; which measure gives which is the body's.
One colour, one meaning, for the whole video: yellow is a centre (or the question of one), cyan is latitude and
longitude, white with red is Tokyo struck out. The credit bar is always at the very bottom.
"""
from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
TRIAL = HERE.parent / "trial"
W, H, FPS = 1920, 1080, 30
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
FONT_B = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
YELLOW, CYAN, RED, WHITE = (255, 238, 84), (120, 214, 255), (255, 70, 60), (255, 255, 255)
R_KM = 6371.0
TOKYO_STATION = (35.6812, 139.7671)
NAVEL = (35.0, 135.0)
HALF_RADIUS_KM = 197.8
CIRCLE_AT = (33.6, 144.8)            # off the coast, empty sea: the circle is shown at its size, not at its place
PHOTO_REF = "commons:Nishiwaki_-_the_Navel_of_Japan_(2624717136).jpg"
# measured ink on the stored 1920x2880 copy of the photo (x0, x1, y0, y1)
INK_COORDS = (1100, 1176, 1143, 1906)    # 東経135度北緯35度
INK_NAVEL = (930, 1048, 1056, 1668)      # 日本のへそ (the red characters, brackets not included)
CREDIT = ("人口: 政府統計の総合窓口(e-Stat)、令和2年国勢調査 1kmメッシュ (総務省統計局) を加工して作成  /  "
          "写真: Chris Gladis「Nishiwaki - the Navel of Japan」CC BY 2.0 (切り抜き、傍線を加えた)")

# the lights: one picture of all of Japan, cropped and scaled by the camera
BASE_LON, BASE_LAT_MAX, BASE_LON_SPAN, BASE_LAT_SPAN = 121.5, 46.8, 36.0, 18.6
BASE_K = 200.0                       # base pixels per degree of latitude
COS0 = math.cos(math.radians(36.0))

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
    d.text(xy, s, font=font(size, bold), fill=tuple(fill[:3]) + (int(255 * alpha),), anchor=anchor,
           stroke_width=stroke, stroke_fill=(22, 22, 29, int(230 * alpha)) if stroke else None)


# ---------------------------------------------------------------- the lights
def mesh(path):
    import duckdb
    rows = duckdb.sql(f"SELECT KEY_CODE, CAST(T001100001 AS BIGINT) FROM read_parquet('{path}')").fetchall()
    code = np.array([int(c) for c, _ in rows])
    pop = np.array([p for _, p in rows], dtype=np.float64)
    p, u = code // 1_000_000, code // 10_000 % 100
    q, r = code // 1000 % 10, code // 100 % 10
    s, t = code // 10 % 10, code % 10
    return p / 1.5 + q / 12 + s / 120 + 1 / 240, u + 100 + r / 8 + t / 80 + 1 / 160, pop


def base_lights(parquet) -> Image.Image:
    cache = HERE / "out" / "lights_base.png"
    if cache.exists():
        return Image.open(cache).convert("RGB")
    lat, lon, pop = mesh(parquet)
    assert round(pop.sum()) == 126_146_099
    bw, bh = int(BASE_LON_SPAN * COS0 * BASE_K), int(BASE_LAT_SPAN * BASE_K)
    x = ((lon - BASE_LON) * COS0 * BASE_K).astype(int)
    y = ((BASE_LAT_MAX - lat) * BASE_K).astype(int)
    ok = (x >= 0) & (x < bw) & (y >= 0) & (y < bh)
    acc = np.zeros((bh, bw), np.float32)
    np.add.at(acc, (y[ok], x[ok]), pop[ok])
    v = np.log1p(acc) / np.log1p(acc.max())
    core = Image.fromarray((np.clip(v * 1.25, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))
    glow = core.filter(ImageFilter.GaussianBlur(10))
    halo = core.filter(ImageFilter.GaussianBlur(40))
    c, g, h = (np.asarray(im, np.float32) / 255 for im in (core, glow, halo))
    rgb = (c[..., None] * np.array([1.0, 0.95, 0.82], np.float32)
           + g[..., None] * np.array([1.6, 1.0, 0.35], np.float32) * 0.9
           + h[..., None] * np.array([0.9, 0.35, 0.08], np.float32) * 1.2)
    img = np.clip(np.array([22 / 255, 22 / 255, 29 / 255], np.float32) + rgb, 0, 1)
    out = Image.fromarray((img * 255).astype(np.uint8))
    cache.parent.mkdir(parents=True, exist_ok=True)
    out.save(cache)
    return out


def crop_resize(im: Image.Image, box, size=(W, H), resample=Image.BILINEAR, fill=(0, 0, 0)):
    """im.resize(size, box=box), with the parts of box outside the image left as fill."""
    x0, y0, x1, y1 = box
    sx, sy = size[0] / (x1 - x0), size[1] / (y1 - y0)
    ix0, iy0, ix1, iy1 = max(x0, 0), max(y0, 0), min(x1, im.width), min(y1, im.height)
    out = Image.new("RGB", size, fill)
    if ix1 <= ix0 or iy1 <= iy0:
        return out
    dx0, dy0 = round((ix0 - x0) * sx), round((iy0 - y0) * sy)
    dx1, dy1 = round((ix1 - x0) * sx), round((iy1 - y0) * sy)
    if dx1 > dx0 and dy1 > dy0:
        part = im.resize((dx1 - dx0, dy1 - dy0), resample, box=(ix0, iy0, ix1, iy1),
                         reducing_gap=2.0 if (ix1 - ix0) > 2 * (dx1 - dx0) else None)
        out.paste(part, (dx0, dy0))
    return out


class Camera:
    """Centre (lat, lon) and zoom z (screen pixels per degree of latitude)."""

    def __init__(self, lat, lon, z):
        self.lat, self.lon, self.z = lat, lon, z

    def xy(self, lat, lon):
        return W / 2 + (lon - self.lon) * COS0 * self.z, H / 2 + (self.lat - lat) * self.z

    def render(self, base: Image.Image) -> Image.Image:
        s = BASE_K / self.z                                         # base pixels per screen pixel
        cx = (self.lon - BASE_LON) * COS0 * BASE_K
        cy = (BASE_LAT_MAX - self.lat) * BASE_K
        box = (cx - W / 2 * s, cy - H / 2 * s, cx + W / 2 * s, cy + H / 2 * s)
        return crop_resize(base, box, fill=(22, 22, 29))


def fly(a: Camera, b: Camera, u: float) -> Camera:
    """Zoom on a log scale and keep the centre moving with it, so the pull-out reads as one move."""
    u = ease(u)
    z = math.exp(math.log(a.z) * (1 - u) + math.log(b.z) * u)
    w = (1 / z - 1 / a.z) / (1 / b.z - 1 / a.z) if b.z != a.z else u
    return Camera(a.lat + (b.lat - a.lat) * w, a.lon + (b.lon - a.lon) * w, z)


NEAR = Camera(35.15, 135.3, 230.0)        # Nishiwaki, with the meridian and the parallel running off screen
JAPAN = Camera(37.0, 137.8, 60.0)         # Hokkaido to the southern sea pins, above the subtitles
HONSHU = Camera(35.9, 137.9, 150.0)       # where the four pins on land fall, far enough apart to tell


# ---------------------------------------------------------------- marks
def pin(d, px, py, r=22, fill=YELLOW, mark="?", alpha=1.0, mark_fill=(22, 22, 29)):
    if alpha <= 0.01:
        return
    a = int(255 * alpha)
    f, o = tuple(fill[:3]) + (a,), (22, 22, 29, a)
    cx, cy = px, py - r * 2.1
    d.polygon([(px, py), (cx - r * 0.78, cy + r * 0.6), (cx + r * 0.78, cy + r * 0.6)], fill=f, outline=o, width=3)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=f, outline=o, width=3)
    d.polygon([(px, py - 4), (cx - r * 0.7, cy + r * 0.55), (cx + r * 0.7, cy + r * 0.55)], fill=f)
    if mark:
        fo = font(int(r * 1.45))
        d.text((cx, cy + r * 0.05), mark, font=fo, fill=tuple(mark_fill) + (a,), anchor="mm")


def dashed(d, p0, p1, colour, alpha, width=4, dash=18, gap=12, grow=1.0):
    (x0, y0), (x1, y1) = p0, p1
    L = math.hypot(x1 - x0, y1 - y0) * grow
    ux, uy = (x1 - x0) / max(1e-6, math.hypot(x1 - x0, y1 - y0)), (y1 - y0) / max(1e-6, math.hypot(x1 - x0, y1 - y0))
    s = 0.0
    while s < L:
        e = min(s + dash, L)
        d.line([(x0 + ux * s, y0 + uy * s), (x0 + ux * e, y0 + uy * e)], fill=tuple(colour) + (int(255 * alpha),),
               width=width)
        s += dash + gap


def circle_points(lat0, lon0, km, n=180):
    a = km / R_KM
    la0, lo0 = math.radians(lat0), math.radians(lon0)
    out = []
    for i in range(n):
        b = 2 * math.pi * i / n
        la = math.asin(math.sin(la0) * math.cos(a) + math.cos(la0) * math.sin(a) * math.cos(b))
        lo = lo0 + math.atan2(math.sin(b) * math.sin(a) * math.cos(la0), math.cos(a) - math.sin(la0) * math.sin(la))
        out.append((math.degrees(la), math.degrees(lo)))
    return out


def centres():
    """The seven centres in the order the narration names them: Gifu, Nagano (2), Shizuoka, then the sea (3)."""
    c = json.loads((TRIAL / "japan_centres_2020.json").read_text())
    half = next(h for h in json.loads((TRIAL / "smallest_circle_census2020.json").read_text())["circles"]
                if h["share"] == 0.5)
    by = {v["place"]: (v["lat"], v["lon"]) for v in c.values() if not v["place"].startswith("(")}
    sea = [(v["lat"], v["lon"]) for v in c.values() if v["place"].startswith("(")]
    land = [("gifu", by["岐阜県関市"]), ("nagano", by["長野県飯田市"]), ("nagano", (half["centre_lat"], half["centre_lon"])),
            ("shizuoka", by["静岡県静岡市"])]
    out = land + [("sea", p) for p in sea]
    assert len(out) == 7
    return out


# ---------------------------------------------------------------- the photo
class Photo:
    def __init__(self):
        root = next(p for p in HERE.parents if (p / "packages" / "pipeline").is_dir())
        sys.path.insert(0, str(root / "packages" / "pipeline"))
        from photos import photo_store
        self.im = Image.open(photo_store.path(PHOTO_REF)).convert("RGB")
        assert self.im.size == (1920, 2880), self.im.size
        cover = W / self.im.width
        bg = self.im.resize((W, int(self.im.height * cover))).crop((0, 600, W, 600 + H))
        self.bg = Image.blend(bg.filter(ImageFilter.GaussianBlur(28)), Image.new("RGB", (W, H), (22, 22, 29)), 0.55)

    def frame(self, u):
        """u: 0 the whole sign at full height, 1 close on its lettering."""
        u = ease(u)
        s = (H / self.im.height) * (1 - u) + 0.56 * u                    # screen px per photo px
        fx = self.im.width / 2 * (1 - u) + 1040 * u                       # the photo point kept at the screen point
        fy = self.im.height / 2 * (1 - u) + 1480 * u
        sx, sy = W / 2 + 80 * u, H / 2 - 20 * u
        out = self.bg.copy()
        box = (fx - sx / s, fy - sy / s, fx + (W - sx) / s, fy + (H - sy) / s)
        fg = crop_resize(self.im, box, resample=Image.BICUBIC)
        # keep the blurred surround outside the photo's own edges
        mask = Image.new("L", (W, H), 0)
        x0, y0 = sx - fx * s, sy - fy * s
        ImageDraw.Draw(mask).rectangle((x0, y0, x0 + self.im.width * s, y0 + self.im.height * s), fill=255)
        out.paste(fg, (0, 0), mask)
        to = lambda px, py: (x0 + px * s, y0 + py * s)
        return out, to


# ---------------------------------------------------------------- the frame
class Opening:
    def __init__(self, parquet):
        tl = json.loads((HERE / "out" / "voice" / "timing.json").read_text())
        self.tl = tl
        self.L = {l["key"]: l for l in tl["lines"]}
        self.base = base_lights(parquet)
        self.photo = Photo()
        self.centres = centres()
        at = self.at
        # times of things, from the words
        self.t_coords = at("navel", "トオケエ")
        self.t_navel = at("navel", "ニホ")
        self.t_map = self.L["claim"]["start"] - 0.5
        self.t_q = at("doubt", "ホントオニ")
        self.t_out0, self.t_out1 = self.L["lights"]["start"] - 0.2, self.L["lights"]["start"] + 3.0
        self.t_pop = self.L["count"]["start"]
        self.t_panel = at("count", "ナナ")
        t_in0 = self.L["land"]["start"] - 0.1
        t_back0 = self.L["sea"]["start"] - 0.3
        # the camera: hold on Nishiwaki, pull out to Japan, in to Honshu for the land pins, out again for the sea
        self.keys = [(self.t_out0, NEAR), (self.t_out1, JAPAN), (t_in0, JAPAN), (t_in0 + 1.1, HONSHU),
                     (t_back0, HONSHU), (t_back0 + 1.0, JAPAN)]
        sea0 = max(at("sea", "ウ"), t_back0 + 1.0)
        drops = {"gifu": [at("land", "ギフ")], "nagano": [at("land", "ナガノ"), at("land", "ナガノ") + 0.3],
                 "shizuoka": [at("land", "シズオカ")], "sea": [sea0 + 0.15 * i for i in range(3)]}
        self.drop = []
        for key, _ in self.centres:
            self.drop.append(drops[key].pop(0))
        self.t_seven = at("seven", "ナナカ")        # the seven pins counted, one pulse each
        self.t_tokyo = self.L["tokyo"]["start"]
        self.t_circle = at("circle", "イチバン")
        self.t_years0 = at("move", "コノ")
        self.t_years1 = self.L["move"]["start"] + self.L["move"]["dur"]
        self.total = tl["total"] + 0.8

    def at(self, key, kana=None):
        l = self.L[key]
        if kana is None:
            return l["start"]
        hits = [x for a, x in l["phrases"] if a.startswith(kana)]
        assert hits, (key, kana, l["phrases"])
        return l["start"] + (hits[-1] if kana == "ニホ" else hits[0])

    def camera(self, t):
        keys = self.keys
        if t <= keys[0][0]:
            return keys[0][1]
        for (t0, a), (t1, b) in zip(keys, keys[1:]):
            if t <= t1:
                return fly(a, b, (t - t0) / (t1 - t0)) if a is not b else a
        return keys[-1][1]

    def frame(self, t) -> Image.Image:
        fade = ramp(t, self.t_map, 0.8)
        img = None
        if fade < 1:
            u = (t - 1.2) / (self.t_navel - 1.2 + 0.6)
            img, to = self.photo.frame(u)
            d = ImageDraw.Draw(img, "RGBA")
            # the coordinates, then the navel: lines beside the measured lettering, drawn down as they are said
            for (x0, x1, y0, y1), t0, colour, side in ((INK_COORDS, self.t_coords, CYAN, x0_left(INK_COORDS)),
                                                       (INK_NAVEL, self.t_navel, YELLOW, x0_left(INK_NAVEL))):
                g = ramp(t, t0, 0.9)
                if g > 0:
                    a, b = to(side, y0), to(side, y0 + (y1 - y0) * g)
                    d.line([a, b], fill=(22, 22, 29, 255), width=17)
                    d.line([a, b], fill=colour + (255,), width=11)
        if fade > 0:
            cam = self.camera(t)
            m = cam.render(self.base)
            img = m if img is None else Image.blend(img, m, fade)
        img = img.convert("RGBA")
        hud = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(hud)
        if fade > 0:
            self.map_marks(d, t, self.camera(t), fade)
        self.panel(d, t)
        for l in self.tl["lines"]:
            if l["start"] - 0.05 <= t <= l["start"] + l["dur"] + 0.25:
                text(d, (W / 2, 1006), l["text"], 46, anchor="ms", stroke=6)
        d.rectangle((0, H - 30, W, H), fill=(16, 16, 20, 255))
        f = font(15, True)
        size = 15 if f.getlength(CREDIT) < W - 40 else int(15 * (W - 40) / f.getlength(CREDIT))
        text(d, (W / 2, H - 9), CREDIT, size, fill=(160, 172, 196), anchor="ms", bold=True)
        img.alpha_composite(hud)
        return img.convert("RGB")

    def map_marks(self, d, t, cam, fade):
        # the meridian and the parallel, and the navel pin; they leave as the camera pulls out
        out = 1 - ramp(t, self.t_out0 + 0.6, 1.2)
        a = fade * out
        if a > 0.01:
            x, y = cam.xy(*NAVEL)
            g = ramp(t, self.t_map + 0.2, 1.2)
            dashed(d, (x, -10), (x, H + 10), CYAN, a * 0.9, grow=g)
            dashed(d, (-10, y), (W + 10, y), CYAN, a * 0.9, grow=g)
            text(d, (x + 14, 40), "東経135度", 36, fill=CYAN, alpha=a * g, stroke=5)
            text(d, (40, y - 18), "北緯35度", 36, fill=CYAN, alpha=a * g, stroke=5, anchor="ls")
            q = "?" if t >= self.t_q else ""
            pop = 1 + 0.25 * math.sin(math.pi * min(max((t - self.t_q) / 0.35, 0), 1))
            pin(d, x, y, r=30 * pop if q else 30, mark=q, alpha=a * ramp(t, self.t_map + 0.6, 0.4))
            text(d, (x + 40, y + 50), "日本のへそ", 44, alpha=a * ramp(t, self.t_map + 0.8, 0.4), stroke=6)
            text(d, (x + 40, y + 98), "兵庫県西脇市", 30, fill=(225, 230, 240), bold=True,
                 alpha=a * ramp(t, self.t_map + 0.8, 0.4), stroke=5)
        # the seven centres, dropped on their words; dimmed when the circle asks its own question
        dim = 1 - 0.5 * ramp(t, self.t_circle - 0.2, 0.5)
        for k, ((key, (la, lo)), t0) in enumerate(sorted(zip(self.centres, self.drop), key=lambda c: c[0][1][0])):
            if t < t0:
                continue
            u = min((t - t0) / 0.45, 1)
            fall = (1 - ease(u)) * 140 - 10 * math.sin(math.pi * min(max((t - t0 - 0.45) / 0.2, 0), 1))
            x, y = cam.xy(la, lo)
            ts = self.t_seven + 0.12 * k      # 「7か所」: counted north to south
            pop = 1 + 0.45 * math.sin(math.pi * min(max((t - ts) / 0.35, 0), 1))
            pin(d, x, y - fall, r=20 * pop, alpha=ramp(t, t0, 0.15) * dim)
        # where each pin fell, said once in big letters
        names = {"gifu": "岐阜県", "nagano": "長野県", "shizuoka": "静岡県", "sea": "海の上"}
        shown = set()
        for (key, (la, lo)), t0 in zip(self.centres, self.drop):
            if key == "nagano" and key in shown:
                continue                    # one word for the two pins in Nagano
            shown.add(key)
            a = ramp(t, t0 + 0.1, 0.2) * (1 - ramp(t, t0 + 1.4, 0.3))
            if a > 0:
                x, y = cam.xy(la, lo)
                off = {"gifu": (-190, -60), "nagano": (36, -110), "shizuoka": (30, 16), "sea": (30, -30)}[key]
                text(d, (x + off[0], y + off[1]), names[key], 50, fill=YELLOW, alpha=a, stroke=7)
        # Tokyo, struck out
        a = ramp(t, self.t_tokyo, 0.3) * dim
        if a > 0:
            x, y = cam.xy(*TOKYO_STATION)
            pin(d, x, y, r=24, fill=WHITE, mark="", alpha=a)
            k = 30 * ease((t - self.t_tokyo - 0.25) / 0.3)
            cy = y - 50
            for s in (-1, 1):
                d.line([(x - k, cy - s * k), (x + k, cy + s * k)], fill=(22, 22, 29, int(255 * a)), width=17)
            for s in (-1, 1):
                d.line([(x - k, cy - s * k), (x + k, cy + s * k)], fill=RED + (int(255 * a),), width=10)
            text(d, (x + 40, y - 78), "東京", 48, alpha=a, stroke=6)
        # the circle that holds half of Japan's people: its size, not its place
        a = ramp(t, self.t_circle, 0.5)
        if a > 0:
            pts = [cam.xy(la, lo) for la, lo in circle_points(*CIRCLE_AT, HALF_RADIUS_KM)]
            g = ease((t - self.t_circle) / 0.9)
            n = int(len(pts) * g)
            for i in range(0, n - 1, 2):
                d.line([pts[i], pts[i + 1]], fill=YELLOW + (int(255 * a),), width=6)
            x, y = cam.xy(*CIRCLE_AT)
            text(d, (x, y + 4), "?", 110, fill=YELLOW, alpha=ramp(t, self.t_circle + 0.7, 0.3), anchor="mm", stroke=6)
            text(d, (x, y + 150), "日本人の半分", 40, fill=YELLOW, alpha=ramp(t, self.t_circle + 0.4, 0.3),
                 anchor="ms", stroke=6)
        # a hundred years, running; where the centre went is kept for the body
        a = ramp(t, self.t_years0 - 0.2, 0.4)
        if a > 0:
            x0, x1, y = 1220, 1800, 150
            u = ease((t - self.t_years0) / max(0.5, self.t_years1 - self.t_years0 - 0.4))
            d.line([(x0, y), (x1, y)], fill=(200, 205, 220, int(200 * a)), width=6)
            d.line([(x0, y), (x0 + (x1 - x0) * u, y)], fill=YELLOW + (int(255 * a),), width=8)
            d.ellipse((x0 + (x1 - x0) * u - 14, y - 14, x0 + (x1 - x0) * u + 14, y + 14), fill=YELLOW + (int(255 * a),),
                      outline=(22, 22, 29, int(255 * a)), width=3)
            text(d, (x0, y - 30), "1920年", 34, alpha=a, stroke=5)
            text(d, (x1, y - 30), "2020年", 34, alpha=a, stroke=5, anchor="rs")
            yr = 1920 + int(100 * u)
            text(d, (x0 + (x1 - x0) * u, y + 62), f"{yr}年", 40, fill=YELLOW, alpha=a, anchor="ms", stroke=6)

    def panel(self, d, t):
        """Top left: what the lights are, the people counted, and the seven centres found so far."""
        a = ramp(t, self.L["lights"]["start"] + 0.3, 0.4)
        if a <= 0:
            return
        x, y = 56, 44
        d.ellipse((x, y + 8, x + 30, y + 38), fill=(255, 222, 202, int(255 * a)))
        text(d, (x + 44, y), "光 = 人が住んでいる場所", 34, alpha=a, stroke=5)
        b = ramp(t, self.t_pop, 0.4)
        if b > 0:
            text(d, (x, y + 56), "1億2614万人", 64, fill=WHITE, alpha=b, stroke=6)
            text(d, (x + font(64).getlength("1億2614万人") + 12, y + 84), "(2020年)", 30, alpha=b, bold=True, stroke=4)
        c = ramp(t, self.t_panel, 0.4)
        if c > 0:
            found = sum(1 for t0 in self.drop if t >= t0 + 0.2)
            yy = y + 160
            text(d, (x, yy), "日本の中心", 46, alpha=c, stroke=6)
            text(d, (x + 250, yy - 6), f"{found}/7", 56, fill=YELLOW, alpha=c, stroke=6)
            for i in range(7):
                cx = x + 18 + i * 46
                on = i < found
                d.ellipse((cx - 15, yy + 78 - 15, cx + 15, yy + 78 + 15), outline=YELLOW + (int(255 * c),), width=4,
                          fill=YELLOW + (int(255 * c),) if on else (0, 0, 0, int(120 * c)))


def x0_left(ink):
    """The x of a line drawn beside vertical lettering, on its left, clear of the strokes."""
    return ink[0] - 16


def audio(tl, out: Path, total):
    rate = 24000
    track = np.zeros(int(rate * (total + 1)), np.float32)
    for l in tl["lines"]:
        with wave.open(str(HERE / l["wav"])) as w:
            rate = w.getframerate()
            a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32)
        i = int(l["start"] * rate)
        track[i:i + len(a)] += a[: len(track) - i]
    with wave.open(str(out), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(np.clip(track, -32768, 32767).astype(np.int16).tobytes())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("parquet")
    ap.add_argument("--stills", type=float)
    args = ap.parse_args()
    op = Opening(args.parquet)
    n = int(round(op.total * FPS))
    if args.stills:
        ts = np.arange(0, op.total, args.stills)
        cols = 5
        sheet = Image.new("RGB", (cols * 384, math.ceil(len(ts) / cols) * 216))
        for k, t in enumerate(ts):
            sheet.paste(op.frame(t).resize((384, 216), Image.LANCZOS), ((k % cols) * 384, (k // cols) * 216))
        sheet.save(HERE / "out" / "stills.jpg", quality=88)
        print(HERE / "out" / "stills.jpg")
        return
    out = HERE / "candidates"
    out.mkdir(exist_ok=True)
    wav = HERE / "out" / "narration.wav"
    audio(op.tl, wav, op.total)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r",
           str(FPS), "-i", "-", "-i", str(wav), "-c:v", "libx264", "-preset", "medium", "-crf", "18",
           "-pix_fmt", "yuv420p", "-c:a", "libmp3lame", "-b:a", "192k", "-shortest", str(out / "opening.mp4")]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(op.frame(i / FPS).tobytes())
    p.stdin.close()
    assert p.wait() == 0
    print(out / "opening.mp4", n / FPS)


if __name__ == "__main__":
    main()
