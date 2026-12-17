"""What every chapter of the body draws the same way: the Kanto map with the circle of the one-storey Tokyo, the
town labels, the corner tag of the four ways of laying the floor, the PLATEAU++ stills and frames, photos,
subtitles, the credit bar, and the encoder. Chapters import this (sys.path gets body/); they do not import each other.

The map is the opening's (../opening/compose.py): the same aerial photo from straight above, the 23 wards in white,
circles centred on the Imperial Palace, km measured at the palace's latitude.
"""
from __future__ import annotations

import json
import math
import re
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

BODY = Path(__file__).resolve().parent
PROJ = BODY.parent
REPO = next(p for p in BODY.parents if (p / "packages" / "pipeline").is_dir())
IRASUTOYA = REPO / "tmp" / ".cache" / "irasutoya"
sys.path.insert(0, str(REPO / "packages" / "pipeline"))
sys.path.insert(0, str(PROJ / "packaging"))
import thumbs  # noqa: E402  (the 23 wards' shape and the top-down projection, shared with the opening)

W, H, FPS = 1920, 1080, 30
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
FONT_B = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"

# ---------------------------------------------------------------- colours: one meaning each (STYLE.md)
CORAL = (255, 102, 85)        # buildings and their floor (延べ床面積), the floor laid flat
CYAN = (120, 220, 255)        # the edge of the one-storey Tokyo (the circle) and its radius
YELLOW = (255, 238, 84)       # towns named in the narration (the opening's "？" labels)
PINK = (255, 120, 170)        # people: population, density (chapters 7 to 9)
WHITE = (255, 255, 255)       # the 23 wards today, things compared with, text
PALE = (205, 214, 232)        # small text
GREY = (150, 158, 176)        # the others in a chart, a town not reached
DARK = (22, 22, 29)
CARD = (22, 22, 29)

PALACE = (139.7528, 35.6852)
VIEW = {"center": [139.74, 35.70], "zoom": 9.45}        # opening/out/kanto (the opening's map)
PLACES = json.loads((BODY / "data" / "places.json").read_text())["places"]

# the four ways of laying the floor (chapters 2 to 5): coverage, radius (PLATEAU floor), radius (survey floor)
LAYOUTS = [
    ("隙間なく", 100.0, 15.2, 15.7),
    ("今の23区", 30.4, 28.3, 29.2),
    ("多摩の市街化区域", 23.1, 32.4, 33.3),
    ("町田市", 17.2, 37.3, 38.4),
]

CREDIT_PLATEAU = "建物: 国土交通省 PLATEAU 建築物モデル (2025年度、東京23区)"
CREDIT_PP = "建物: 国土交通省 PLATEAU 建築物モデル (2025年度、東京23区) を PLATEAU++ で表示"
CREDIT_GSI = "空中写真と標高: 国土地理院 (地理院タイル)"
CREDIT_SURVEY = "東京都 土地利用現況調査 (令和3年 区部、令和4年 多摩)"
CREDIT_ADMIN = "市区町村の境界: 国勢調査の小地域 (総務省統計局) をもとに作成"
CREDIT_VOICE = "VOICEVOX:四国めたん"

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
        timing = json.loads((BODY / "out" / "timing.json").read_text())["lines"]
        self.phrases = [[(re.sub(r"['_]", "", k), t) for k, t in r["phrases"]]
                        for r in timing if int(r["chapter"]) == n]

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


def credits(*parts):
    """The credit line of a scene: its materials, then the voice."""
    return "、".join([p for p in parts if p] + [CREDIT_VOICE])


def credit_bar(d, credit: str):
    """Always the very bottom of the frame (y 1050 to 1080), subtitles or not. Covers the renderer's own bar."""
    d.rectangle((0, H - 30, W, H), fill=(16, 16, 20, 255))
    f = font(15, True)
    size = 15 if f.getlength(credit) < W - 40 else int(15 * (W - 40) / f.getlength(credit))
    text(d, (W / 2, H - 9), credit, size, fill=(160, 172, 196), anchor="ms", bold=True)


def card(d, box, alpha=1.0, fill=CARD, outline=(120, 140, 180)):
    d.rounded_rectangle(box, 16, fill=fill + (int(232 * alpha),), outline=outline + (int(255 * alpha),), width=2)


def layout_tag(d, n, alpha=1.0):
    """The corner tag of the four ways of laying the floor (chapters 2 to 5): 並べ方 n/4 and its coverage.
    Always the same place (top right); it does not move between scenes."""
    if alpha <= 0.01:
        return
    name, cov, _, _ = LAYOUTS[n - 1]
    x1, y0 = W - 48, 40
    x0 = x1 - 660
    card(d, (x0, y0, x1, y0 + 124), alpha)
    text(d, (x0 + 26, y0 + 58), f"並べ方 {n}/4", 42, fill=CORAL, alpha=alpha, anchor="ls")
    pips = x1 - 150
    for k in range(4):
        c = CORAL if k < n else (82, 82, 91)
        d.ellipse((pips + k * 30, y0 + 28, pips + k * 30 + 18, y0 + 46), fill=c + (int(255 * alpha),))
    cov_s = "100 %" if cov == 100 else f"{cov} %"
    text(d, (x0 + 26, y0 + 104), f"{name}  建物が覆う地面 {cov_s}", 30, fill=PALE, alpha=alpha, bold=True, anchor="ls")


def hbars(d, x, y, w, rows, vmax, *, row_h=78, size=34, fmt="{:.1f} %", alpha=1.0, grow=1.0, label_w=330):
    """A horizontal bar chart from 0. rows: [(label, value, colour)]; grow 0..1 lets the bars grow in."""
    for k, (label, v, c) in enumerate(rows):
        yy = y + k * row_h
        text(d, (x + label_w - 16, yy + row_h * 0.62), label, size, anchor="rs", alpha=alpha)
        bw = max(2.0, (w - label_w - 200) * v / vmax * grow)
        d.rectangle((x + label_w, yy + 12, x + label_w + bw, yy + row_h - 14), fill=tuple(c[:3]) + (int(255 * alpha),))
        text(d, (x + label_w + bw + 14, yy + row_h * 0.62), fmt.format(v), size, fill=c, anchor="ls", alpha=alpha * grow)


# ---------------------------------------------------------------- the Kanto map (the opening's)
class KantoMap:
    """The opening's map: the aerial photo of the Kanto plain from straight above, 1920x1080.
    base() -> RGBA copy; xy(lon, lat) -> px; km(r) -> px; draw_wards(im, a); circle(d, r_km, ...); town(d, ...);
    zoomed(im, z) crops round the palace (digital zoom, keep z <= 1.6, the photo is 1920 px wide)."""

    def __init__(self):
        f = sorted((PROJ / "opening" / "out" / "kanto" / "frames").glob("*.jpg"))[0]
        self._base = Image.open(f).convert("RGBA").resize((W, H), Image.LANCZOS)
        m = thumbs.wards_mask(VIEW)
        self._wards = Image.new("RGBA", (W, H), (255, 255, 255, 0))
        self._wards.putalpha(m.point(lambda p: 130 if p else 0))
        edge = m.filter(ImageFilter.FIND_EDGES).filter(ImageFilter.MaxFilter(7))
        self._edge = Image.new("RGBA", (W, H), (255, 255, 255, 0))
        self._edge.putalpha(edge)
        self.cx, self.cy = self.xy(*PALACE)
        self.px_km = 512 * 2 ** VIEW["zoom"] / (40075.0 * math.cos(math.radians(PALACE[1])))

    def base(self):
        return self._base.copy()

    def xy(self, lon, lat):
        x, y = thumbs.to_px(VIEW, lon, lat)
        return float(x), float(y)

    def km(self, r_km):
        return r_km * self.px_km

    def draw_wards(self, im, alpha=1.0):
        """The 23 wards today, white (the opening's)."""
        for lay in (self._wards, self._edge):
            l = lay.copy()
            l.putalpha(l.split()[3].point(lambda p: int(p * alpha)))
            im.alpha_composite(l)

    def disc(self, im, r_km, colour=CORAL, alpha=0.45):
        """A filled disc of radius r_km round the palace (the floor laid flat)."""
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        r = self.km(r_km)
        ImageDraw.Draw(lay).ellipse((self.cx - r, self.cy - r, self.cx + r, self.cy + r), fill=colour + (int(255 * alpha),))
        im.alpha_composite(lay)

    def circle(self, d, r_km, colour=CYAN, width=7, alpha=1.0):
        """The edge of the one-storey Tokyo (cyan, the opening's rings)."""
        r = self.km(r_km)
        a = int(255 * alpha)
        for w_, c in ((width + 5, (0, 0, 0, a // 3)), (width, tuple(colour[:3]) + (a,))):
            d.ellipse((self.cx - r, self.cy - r, self.cx + r, self.cy + r), outline=c, width=w_)

    def town(self, d, label, place, colour=YELLOW, alpha=1.0, size=40, above=True):
        """A town's dot and label; place is a key of body/data/places.json (the same points as the distances)."""
        if alpha <= 0.01:
            return
        p = PLACES[place]
        x, y = self.xy(p["lon"], p["lat"])
        r = 10
        d.ellipse((x - r - 4, y - r - 4, x + r + 4, y + r + 4), fill=(0, 0, 0, int(200 * alpha)))
        d.ellipse((x - r, y - r, x + r, y + r), fill=tuple(colour[:3]) + (int(255 * alpha),))
        if above:
            text(d, (x, y - 24), label, size, fill=colour, anchor="ms", alpha=alpha, stroke=6)
        else:
            text(d, (x, y + 30 + size * 0.8), label, size, fill=colour, anchor="ms", alpha=alpha, stroke=6)

    def zoomed(self, im, z, centre=None):
        if z <= 1.0001:
            return im
        cx, cy = centre or (self.cx, self.cy)
        cw, chh = W / z, H / z
        x0 = min(max(cx - cw / 2, 0), W - cw)
        y0 = min(max(cy - chh / 2, 0), H - chh)
        return im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + chh))).resize((W, H), Image.BILINEAR)


# ---------------------------------------------------------------- PLATEAU++ (rendered already; reuse, do not re-render)
SINK_FRAMES = sorted((PROJ / "opening" / "out" / "sink" / "frames").glob("*.jpg"))   # the opening's 499 frames


def sink_frame(i):
    """Frame i of the opening's Nishi-Shinjuku shot (0: before; about 215 to 425: sinking; 498: all one storey)."""
    return Image.open(SINK_FRAMES[max(0, min(len(SINK_FRAMES) - 1, int(i)))]).convert("RGBA")


def still(name):
    """A packaging still, 1920x1080: chiyoda, musashino (top-down aerial), shinjuku, shinjuku-near (PLATEAU++ 3D),
    yamanote, yamanote-ring (oblique aerial; the ring is magenta), kanto."""
    return Image.open(PROJ / "packaging" / "out" / name / "frames" / "00000.jpg").convert("RGBA")


def push(img: Image.Image, t, t0, t1, zoom=(1.0, 1.08), focus=(0.5, 0.5)):
    """Slowly push in on a full-frame image from t0 to t1."""
    u = ease((t - t0) / max(0.1, t1 - t0))
    z = zoom[0] + (zoom[1] - zoom[0]) * u
    if z <= 1.0001:
        return img.copy()
    cw, chh = W / z, H / z
    x0, y0 = (W - cw) * focus[0], (H - chh) * focus[1]
    return img.crop((int(x0), int(y0), int(x0 + cw), int(y0 + chh))).resize((W, H), Image.BILINEAR)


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


def dark_bg():
    """A plain dark background for cards and charts (a soft vertical gradient)."""
    g = np.linspace(0, 1, H)[:, None]
    top, bot = np.array([36, 36, 44]), np.array([16, 16, 21])
    arr = (top * (1 - g) + bot * g)[:, None, :].repeat(W, 1)
    return Image.fromarray(arr.reshape(H, W, 3).astype(np.uint8)).convert("RGBA")


# ---------------------------------------------------------------- output
def render(frame, ch: Chapter, out: Path):
    """frame(t) -> RGBA image (with subtitles and credit bar drawn by the chapter); writes out with the voice."""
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
