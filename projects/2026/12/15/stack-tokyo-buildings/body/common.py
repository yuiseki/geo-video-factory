"""What every chapter of the body draws the same way: the tower, the sky, the Earth and the Moon, photos, subtitles,
the credit bar, and the encoder. Chapters import this (sys.path gets body/); they do not import each other.

The tower is the opening's (../opening/compose.py): the buildings of the 23 wards in one random order (seed 1),
each block its measured height, its width the square root of its roof area (held at 28 px or more on screen).
tower_data() caches the order with each block's use in out/tower_seed1.npz.
"""
from __future__ import annotations

import csv
import json
import math
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

BODY = Path(__file__).resolve().parent
PROJ = BODY.parent
REPO = next(p for p in BODY.parents if (p / "packages" / "pipeline").is_dir())
CACHE = REPO / "tmp" / ".cache" / "plateau-heights" / "2025"
ASSETS = PROJ / "thumbnails" / "assets"
IRASUTOYA = REPO / "tmp" / ".cache" / "irasutoya"
sys.path.insert(0, str(REPO / "packages" / "pipeline"))
sys.path.insert(0, str(PROJ / "thumbnails"))

W, H, FPS = 1920, 1080, 30
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
FONT_B = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"

# ---------------------------------------------------------------- colours: one meaning each (STYLE.md)
AMBER = (255, 196, 92)        # buildings and the tower
SPACE = (140, 200, 255)       # the edge of space, orbits, distances in space (dotted lines)
WHITE = (255, 255, 255)       # things compared with (landmarks), labels
PALE = (205, 214, 232)        # small text
GREY = (150, 158, 176)        # the others in a chart
DARK = (5, 7, 14)
RED = (235, 60, 50)           # a warning mark: the 31 m wall (chapters 4 and 5 only)
USE_COLOURS = {               # chapter 2 only, legend first
    "住宅": (255, 196, 92), "共同住宅": (255, 132, 60), "店舗等併用住宅": (236, 98, 130),
    "業務施設": (110, 186, 255), "その他": (120, 126, 140),
}
USE_NAMES = ["住宅", "共同住宅", "店舗等併用住宅", "業務施設", "その他"]

R_EARTH, R_MOON, MOON_KM = 6371.0, 1737.4, 384_400.0
TOWER_KM = 17_755.0
G = 900                        # the ground line in a tower scene
TX = 840                       # the tower's centre in a tower scene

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
    d.text(xy, s, font=font(size, bold), fill=tuple(fill[:3]) + (int(255 * min(alpha, 1)),), anchor=anchor,
           stroke_width=stroke, stroke_fill=(0, 0, 0, int(220 * min(alpha, 1))) if stroke else None)


def fmt_h(m):
    return f"{m:,.0f} m" if m < 1000 else f"{m / 1000:,.1f} km" if m < 1e6 else f"{m / 1000:,.0f} km"


# ---------------------------------------------------------------- narration of a chapter
class Chapter:
    """lines.json and voice.wav of body/out/chNN (split_chapters.py)."""

    def __init__(self, n: int):
        self.n = n
        self.dir = BODY / "out" / f"ch{n:02d}"
        self.voice = self.dir / "voice.wav"
        raw = json.loads((self.dir / "lines.json").read_text())
        self.lines = raw if isinstance(raw, list) else raw["lines"]
        with wave.open(str(self.voice)) as w:
            self.total = w.getnframes() / w.getframerate()
        # accent phrases of each line, from the body's timing.json (seconds from the line's start)
        timing = json.loads((BODY / "out" / "timing.json").read_text())["lines"]
        mine = [r for r in timing if int(r["chapter"]) == n]
        self.phrases = []
        for r in mine:
            q = _phrases_of(r)
            self.phrases.append(q)

    def at(self, i, kana=None):
        """When line i starts, or one of its accent phrases (kana as VOICEVOX writes them, without marks)."""
        l = self.lines[i]
        if kana is None:
            return l["start"]
        for k, t in self.phrases[i]:
            if k.startswith(kana):
                return l["start"] + t
        raise KeyError(f"{kana} not in line {i}: {[k for k, _ in self.phrases[i]]}")

    def end(self, i):
        return self.lines[i]["start"] + self.lines[i]["dur"]


def _phrases_of(row):
    """(kana without marks, seconds from the line's start) of each accent phrase (VOICEVOX's own timing)."""
    import re
    return [(re.sub(r"['_]", "", k), t) for k, t in row["phrases"]]


# ---------------------------------------------------------------- furniture
def subtitles(d, t, ch: Chapter):
    for l in ch.lines:
        if l["start"] - 0.05 <= t <= l["start"] + l["dur"] + 0.25:
            s = l["text"]
            size = 44 if len(s) <= 36 else 40 if len(s) <= 42 else 36
            if len(s) > 46:                                      # two rows, split at the last 、 or 。 before the middle
                cut = max(s.rfind("、", 0, len(s) // 2 + 6), s.rfind("。", 0, len(s) // 2 + 6))
                if cut > 0:
                    text(d, (W / 2, 958), s[:cut + 1], 40, anchor="ms", stroke=5)
                    text(d, (W / 2, 1008), s[cut + 1:], 40, anchor="ms", stroke=5)
                    continue
            text(d, (W / 2, 1008), s, size, anchor="ms", stroke=5)


def credit_bar(d, credit: str):
    """Always the very bottom of the frame, subtitles or not."""
    d.rectangle((0, H - 30, W, H), fill=(3, 5, 10, 255))
    f = font(15, True)
    size = 15 if f.getlength(credit) < W - 40 else int(15 * (W - 40) / f.getlength(credit))
    text(d, (W / 2, H - 9), credit, size, fill=(160, 172, 196), anchor="ms", bold=True)


CREDIT_BUILDINGS = "建物: 国土交通省 PLATEAU 建築物モデル (2025年度、東京23区)"
CREDIT_EARTH = "衛星画像: NASA Blue Marble (NASA GIBS)、月: NASA SVS「CGI Moon Kit」"
CREDIT_VOICE = "VOICEVOX:四国めたん"


def credits(*parts):
    return "、".join([p for p in parts if p] + [CREDIT_VOICE])


# ---------------------------------------------------------------- the tower
_tower = None


def tower_data():
    """Heights (m), widths (m), uses (index into USE_NAMES) and tops (m) of the tower's blocks, in the opening's order."""
    global _tower
    if _tower is not None:
        return _tower
    npz = BODY / "out" / "tower_seed1.npz"
    if not npz.exists():
        h, a, u = [], [], []
        for p in sorted(CACHE.glob("131*.csv")):
            with p.open() as f:
                for r in csv.DictReader(f):
                    try:
                        hh = float(r["height_m"]); float(r["lon"]); float(r["lat"])
                    except ValueError:
                        continue
                    if not (0 < hh < 700):
                        continue
                    try:
                        aa = min(max(float(r["roof_area_m2"]), 1.0), 1e6)
                    except ValueError:
                        aa = 60.0
                    use = r["usage"] if r["usage"] in USE_NAMES[:4] else "その他"
                    h.append(hh), a.append(aa), u.append(USE_NAMES.index(use))
        h, a, u = np.asarray(h, np.float32), np.asarray(a, np.float32), np.asarray(u, np.int8)
        idx = np.random.default_rng(1).permutation(len(h))   # the same order as the opening (thumbs.load reads alike)
        npz.parent.mkdir(parents=True, exist_ok=True)
        np.savez(npz, h=h[idx], a=a[idx], u=u[idx])
    z = np.load(npz)
    h = z["h"].astype(np.float64)
    _tower = {"h": h, "w": np.clip(np.sqrt(z["a"].astype(np.float64)), 6, 40), "u": z["u"],
              "top": np.cumsum(h), "g": np.random.default_rng(5).uniform(0.72, 1.0, len(h))}
    return _tower


def stacked_at(height_m):
    """How many blocks reach height_m."""
    td = tower_data()
    return int(min(len(td["h"]), np.searchsorted(td["top"], height_m) + 1))


def sky(view_m, stars_img=None):
    """The sky behind a tower scene: night blue near the ground, black with stars once the view is tens of km high."""
    lv = math.log10(max(view_m, 100))
    u = min(max((lv - 2.6) / (5.0 - 2.6), 0), 1)
    top = np.array([10, 22, 54]) * (1 - u) + np.array([2, 3, 8]) * u
    hor = np.array([46, 74, 122]) * (1 - u) ** 1.5 + np.array([6, 10, 22]) * (1 - (1 - u) ** 1.5)
    grad = np.linspace(0, 1, G)[:, None, None]
    img = np.zeros((H, W, 3), np.float32)
    img[:G] = (top + (hor - top) * grad) * np.ones((G, W, 1))
    img[G:] = (6, 8, 14)
    im = Image.fromarray(img.astype(np.uint8)).convert("RGBA")
    if u > 0.3:
        st = np.asarray(stars_img or stars()).astype(np.float32)
        st[..., 3] = 255 * min(1, (u - 0.3) / 0.5)
        im.alpha_composite(Image.fromarray(st.astype(np.uint8)))
    return im


_stars = None


def stars():
    global _stars
    if _stars is None:
        import thumbs
        _stars = thumbs.stars(seed=3, n=420).resize((W, H))
    return _stars


def draw_tower(im, whole, s, x=TX, colour=None, base=G, min_w=28, start=0):
    """Blocks start..whole-1 of the tower, block `start` standing on `base`, at s px per metre.
    colour(i) -> (r, g, b) or None for the opening's amber. Thin parts are drawn per pixel row."""
    td = tower_data()
    d = ImageDraw.Draw(im)
    if whole <= start:
        return
    z0 = td["top"][start - 1] if start else 0.0
    tops = td["top"][start:whole] - z0
    hp = td["h"][start:whole] * s
    bottoms = tops * s - hp
    ytop = base - tops[-1] * s
    big = hp >= 2.0
    if not big.all():
        # the thin part as a column, one pixel row at a time: a row takes the colour of the block at its height
        last_small = np.nonzero(~big)[0].max()
        y_small = base - (bottoms[last_small] + hp[last_small])
        rows = np.arange(max(0, int(y_small)), base)
        if len(rows):
            hm_rows = (base - rows - 0.5) / s
            bi = np.clip(np.searchsorted(tops, hm_rows), 0, len(tops) - 1) + start
            if colour is None:
                cols = np.tile(np.array([236, 196, 132]), (len(rows), 1)).astype(float)
                cols[(rows % 5) == 0] = (190, 150, 96)
            else:
                cols = np.array([colour(int(i)) for i in bi], float)
            arr = np.asarray(im).copy()
            x0, x1 = int(x - min_w / 2), int(x + min_w / 2)
            arr[rows[:, None], np.arange(max(0, x0), min(W, x1))[None, :], :3] = cols[:, None, :].astype(np.uint8)
            arr[rows[:, None], np.arange(max(0, x0), min(W, x1))[None, :], 3] = 255
            im.paste(Image.fromarray(arr))
            d = ImageDraw.Draw(im)
    for j in np.nonzero(big)[0][-500:]:
        i = start + j
        _block(d, i, base - bottoms[j], hp[j], s, x, colour, min_w)
    if s < 0.5:                                    # a soft glow round the thin column
        glow = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(glow).rectangle((x - 26, ytop, x + 26, base), fill=(255, 190, 90, 50))
        base_img = im.copy()
        im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(14)))
        # the column itself back on top of the glow
        im.paste(base_img.crop((int(x - min_w / 2), max(0, int(ytop)), int(x + min_w / 2), base)),
                 (int(x - min_w / 2), max(0, int(ytop))))


def _block(d, i, ybot, hp, s, x, colour, min_w):
    td = tower_data()
    wp = max(float(min_w), td["w"][i] * s)
    g = td["g"][i]
    if colour is None:
        fill = (int(250 * g), int(214 * g), int(150 * g), 255)
    else:
        c = colour(i)
        fill = tuple(int(v * (0.8 + 0.2 * g)) for v in c) + (255,)
    x0, x1 = x - wp / 2, x + wp / 2
    d.rectangle((x0, ybot - hp, x1, ybot), fill=fill, outline=(70, 48, 24, 255), width=2 if hp > 12 else 1)
    if hp > 26:
        fl = max(8.0, 3.2 * s)
        for y in np.arange(ybot - hp + fl * 0.35, ybot - fl * 0.4, fl):
            for xx in np.arange(x0 + 7, x1 - 9, max(12.0, 2.4 * s)):
                d.rectangle((xx, y, xx + max(4, 1.0 * s), y + max(3, fl * 0.35)), fill=(86, 64, 36, 255))


def use_colour(i):
    return USE_COLOURS[USE_NAMES[int(tower_data()["u"][i])]]


def tower_scene(height_m, view_m=None, colour=None, edge_of_space=True, stars_img=None):
    """The opening's tower scene with the tower `height_m` tall (rounded to whole blocks), the frame showing the
    ground to view_m (default: 1.32 x the tower). Returns (RGBA image, px per metre, blocks)."""
    whole = stacked_at(height_m) if height_m > 0 else 0
    hm = tower_data()["top"][whole - 1] if whole else 0.0
    view = view_m or math.sqrt(120.0 ** 2 + (hm * 1.32) ** 2)
    s = (G - 40) / view
    im = sky(view, stars_img)
    if edge_of_space:
        ky = G - 100_000 * s
        if 60 < ky < G - 20:
            d = ImageDraw.Draw(im)
            dashed_h(d, ky, SPACE + (220,))
            text(d, (W - 60, ky - 14), "宇宙の入口 (高さ100 km)", 40, fill=(160, 210, 255), anchor="rs", stroke=4)
    draw_tower(im, whole, s, colour=colour)
    return im, s, whole


def dashed_h(d, y, fill, x0=0, x1=W, dash=20, gap=16, width=3):
    for x in range(int(x0), int(x1), dash + gap):
        d.line((x, y, min(x + dash, x1), y), fill=fill, width=width)


def tower_hud(d, hm, whole, alpha=1.0):
    """The opening's top-left panel: the tower's height, the blocks on it, the bar of the 1.96 million."""
    text(d, (72, 60), "塔の高さ", 36, fill=AMBER, alpha=alpha, stroke=4)
    text(d, (68, 100), fmt_h(hm), 100, alpha=alpha, stroke=6)
    text(d, (72, 236), f"積んだ建物  {whole:,} 棟", 40, alpha=alpha, stroke=4)
    bx, by, bw = 72, 300, 520
    frac = whole / 1_963_285
    d.rounded_rectangle((bx, by, bx + bw, by + 26), 6, outline=PALE + (int(255 * alpha),), width=2)
    d.rectangle((bx + 2, by + 2, bx + 2 + max(2, (bw - 4) * frac), by + 24), fill=AMBER + (int(255 * alpha),))
    text(d, (bx + bw + 16, by + 24), "196万棟", 30, fill=PALE, alpha=alpha, bold=True, stroke=3)


# ---------------------------------------------------------------- the Earth and the Moon
_tex = {}


def texture(name):
    if name not in _tex:
        f = {"earth": "earth_bluemarble_4096.jpg", "moon": "moon_lroc_color_1k.jpg"}[name]
        _tex[name] = np.asarray(Image.open(ASSETS / f).convert("RGB")).astype(np.float32) / 255
    return _tex[name]


def sphere(img, tex, cx, cy, r, lon0, lat0, amb=0.35, light=(-0.45, -0.3, 0.84)):
    """An orthographic sphere into img (float HxWx3, 0..1)."""
    ss = 1 if r > 260 else 3
    x0, x1 = max(0, int(cx - r - 2)), min(img.shape[1], int(cx + r + 3))
    y0, y1 = max(0, int(cy - r - 2)), min(img.shape[0], int(cy + r + 3))
    if x0 >= x1 or y0 >= y1 or r < 0.5:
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


def space_bg():
    img = np.asarray(stars().convert("RGB")).astype(np.float32) / 255
    return img.copy()


def earth(img, cx, cy, r, lon0=139.75, lat0=20.0, lift=1.3):
    sphere(img, np.clip(texture("earth") * lift, 0, 1), cx, cy, r, lon0, lat0)


def moon(img, cx, cy, r, lift=1.5):
    sphere(img, np.clip(texture("moon") * lift, 0, 1), cx, cy, r, 0, 0, amb=0.45)


def to_image(img):
    return Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).convert("RGBA")


def dotted(d, p0, p1, fill, step=22, r=3, upto=1.0):
    (x0, y0), (x1, y1) = p0, p1
    n = max(1, int(math.hypot(x1 - x0, y1 - y0) / step))
    for k in range(n + 1):
        u = k / n
        if u > upto:
            break
        x, y = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
        d.ellipse((x - r, y - r, x + r, y + r), fill=fill)


# ---------------------------------------------------------------- photos and illustrations
def photo(ref):
    from photos import photo_store
    return Image.open(photo_store.path(ref)).convert("RGB")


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


def card(d, box, alpha=1.0, fill=(14, 22, 40), outline=(120, 140, 180)):
    d.rounded_rectangle(box, 16, fill=fill + (int(232 * alpha),), outline=outline + (int(255 * alpha),), width=2)


# ---------------------------------------------------------------- output
def render(frame, ch: Chapter, out: Path):
    """frame(t) -> RGBA image without subtitles and credit bar; out: candidates/chNN.mp4 with the chapter's voice."""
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
