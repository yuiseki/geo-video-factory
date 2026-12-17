"""What every chapter of the body draws the same way. Chapters import this (sys.path gets body/); they do not
import each other. Read only: do not change it from a chapter.

The 3D city, the Kanto map, the clock, the ring and the shadow physics are the opening's own (../opening/compose.py),
imported as they are, so the body looks like the opening and shows the same numbers as the research.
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
PHOTOS = REPO / "tmp" / ".cache" / "skytree-shadow" / "photos"
sys.path.insert(0, str(PROJ / "opening"))
sys.path.insert(0, str(PROJ / "trial"))
import compose  # noqa: E402  (the opening)
from compose import (W, H, FPS, FONT, FONT_B, font, ease, ramp, pop, ink, text, boxed, ring, question, dashed,  # noqa: E402,F401
                     clock_label, width_at, blocked_fraction, width_seen, seen_darkness, tone, Layers3D, zoom_crop,
                     Kanto, dest, SKYTREE, MOROYAMA)

# ---------------------------------------------------------------- colours: one meaning each (STYLE.md)
WHITE = (255, 255, 255)       # the geometric shadow (white dashes), the tower, names of places, text
YELLOW = (255, 238, 84)       # time and distance: the clock, km, minutes, km/h (the opening's clock and "55km")
RED = (235, 36, 36)           # look here: the one thing to look at now (ring, "？", the racing tip)
SUN = (255, 150, 50)          # the sun and its light (diagrams, the sun disc, sun rays)
SHADOW = (0, 0, 0)            # the shadow one sees (black band, umbra in diagrams)
PEN = (120, 130, 150)         # the penumbra in diagrams (grey shades)
CYAN = (120, 220, 255)        # the LOD3 model's measured sizes (68 m, 48 m, 6 m) and the builder's survey
PALE = (205, 214, 232)        # small text
GREY = (150, 158, 176)        # the others in a chart, places not yet reached
DARK = (22, 22, 29)
CARD = (22, 22, 29)

PLACES = json.loads((BODY / "data" / "places.json").read_text())["places"]
SUMMARY = json.loads((PROJ / "trial" / "out" / "summary.json").read_text())
PATH_AREA = json.loads((PROJ / "trial" / "out" / "path_and_area.json").read_text())

CREDIT_PP = "3D 都市モデル: PLATEAU (国土交通省) を加工"
CREDIT_TOWER = "スカイツリー: 公開資料の寸法から作成した模型"
CREDIT_GSI = "空中写真: 地理院タイル (全国最新写真) を加工"
CREDIT_SUN = "太陽: NOAA の式で計算"
CREDIT_TERRAIN = "標高: 地理院タイル (標高タイル)"
CREDIT_VOICE = "VOICEVOX:四国めたん"

_three: dict = {}


def city(name):
    """The opening's PLATEAU++ renders, as Layers3D (at(jst_min) -> RGB image, point(jst_min) -> shadow end px):
    "morning": from the south-east past the tower, 7:25 to 8:03 (../opening/out/sun3d_b, the opening's shot)
    "day":     straight above the tower, 8:10 to 15:50 every 10 min (../opening/out/sun3d_day)
    "evening": from the south-west past the tower to the north-east, 15:20 to 16:28 every 2 min (out/sun3d_eve)"""
    if name not in _three:
        work = PROJ / "opening" / "out" / "work"
        d, s = {"morning": (PROJ / "opening" / "out" / "sun3d_b", work / "sun.json"),
                "day": (PROJ / "opening" / "out" / "sun3d_day", work / "sun_day.json"),
                "evening": (BODY / "out" / "sun3d_eve", work / "sun_eve.json")}[name]
        _three[name] = Layers3D(d, s)
    return _three[name]


_kanto = None


def kanto():
    """The opening's Kanto map: view((lon, lat), km_across) -> (background RGB, P(lon, lat) -> px, metres per px);
    row(jst_min) -> the research's minute (bearing, app_alt, half_end, umbra_end ...); tip(jst_min) -> (lon, lat)."""
    global _kanto
    if _kanto is None:
        _kanto = Kanto()
    return _kanto


def place(d, P, key, label=None, colour=WHITE, alpha=1.0, size=44, side="above"):
    """A place's dot and name on the map; key is a key of body/data/places.json (the research's own points)."""
    if alpha <= 0.01:
        return
    p = PLACES[key]
    x, y = P(p["lon"], p["lat"])
    r = 9
    d.ellipse((x - r - 4, y - r - 4, x + r + 4, y + r + 4), fill=(0, 0, 0, int(210 * alpha)))
    d.ellipse((x - r, y - r, x + r, y + r), fill=tuple(colour[:3]) + (int(255 * alpha),))
    s = label or key
    if side == "above":
        text(d, (x, y - 26), s, size, fill=colour, anchor="ms", alpha=alpha, stroke=6)
    elif side == "below":
        text(d, (x, y + 26), s, size, fill=colour, alpha=alpha, stroke=6, ink_at="mt")
    elif side == "right":
        text(d, (x + 24, y), s, size, fill=colour, alpha=alpha, stroke=6, ink_at="lm")
    else:
        text(d, (x - 24, y), s, size, fill=colour, alpha=alpha, stroke=6, ink_at="rm")


def tower_mark(d, P, alpha=1.0, label=True):
    """The tower on the map: the opening's white triangle and its name."""
    x, y = P(*SKYTREE)
    a = int(255 * alpha)
    d.polygon([(x, y - 34), (x - 16, y + 10), (x + 16, y + 10)], fill=WHITE + (a,), outline=(0, 0, 0, a), width=5)
    if label:
        text(d, (x, y + 34), "東京スカイツリー", 46, ink_at="mt", stroke=6, alpha=alpha)


def seen_shadow(d, P, jst_min, length_m=30000.0, width=18, alpha=1.0):
    """The shadow one sees on the map at that minute: black, as dark as the share of the sun it hides (the opening's
    drawing, from the LOD3 model's smoothed width). Returns (lon, lat) where half the sun is hidden last."""
    row = kanto().row(jst_min)
    bearing, alt = row["bearing"], row["app_alt"]
    Ds = np.arange(0, length_m, 150.0)
    f = seen_darkness(Ds, alt)
    for D0, ff in zip(Ds, f):
        if ff < 0.02:
            continue
        d.line([P(*dest(*SKYTREE, bearing, D0)), P(*dest(*SKYTREE, bearing, D0 + 170))],
               fill=(0, 0, 0, int(250 * min(1.0, ff * 1.15) * alpha)), width=width)
    return dest(*SKYTREE, bearing, row["half_end"])


def proof_tag(d, n, alpha=1.0):
    """The corner tag of the two reasons (chapters 7 and 8): 理由 n/2 with two pips, and the reason's name below.
    Always the same place (top right, x 1452 to 1872, y 40 to 170); it does not move between scenes."""
    if alpha <= 0.01:
        return
    x1, y0 = W - 48, 40
    x0 = x1 - 420
    card(d, (x0, y0, x1, y0 + 130), alpha)
    names = {1: "太陽の大きさ", 2: "塔の太さ"}
    text(d, (x0 + 26, y0 + 22), f"理由 {n}/2", 40, fill=RED, alpha=alpha, ink_at="lt")
    for k in range(2):
        c = RED if k < n else (83, 83, 90)
        d.ellipse((x1 - 92 + k * 34, y0 + 30, x1 - 92 + k * 34 + 22, y0 + 52), fill=c + (int(255 * alpha),))
    text(d, (x0 + 26, y0 + 108), names[n], 30, fill=PALE, alpha=alpha, bold=True, ink_at="lb")


def turntable(k):
    """Frame k (0..239, one full turn) of the LOD3 Skytree alone over transparency (data/model_turntable)."""
    files = sorted((BODY / "data" / "model_turntable").glob("frame_*.png"))
    return Image.open(files[int(k) % len(files)]).convert("RGBA")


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


def hbars(d, x, y, w, rows, vmax, *, row_h=78, size=34, fmt="{:.1f} %", alpha=1.0, grow=1.0, label_w=330):
    """A horizontal bar chart from 0. rows: [(label, value, colour)]; grow 0..1 lets the bars grow in."""
    for k, (label, v, c) in enumerate(rows):
        yy = y + k * row_h
        text(d, (x + label_w - 16, yy + row_h * 0.62), label, size, anchor="rs", alpha=alpha)
        bw = max(2.0, (w - label_w - 200) * v / vmax * grow)
        d.rectangle((x + label_w, yy + 12, x + label_w + bw, yy + row_h - 14), fill=tuple(c[:3]) + (int(255 * alpha),))
        text(d, (x + label_w + bw + 14, yy + row_h * 0.62), fmt.format(v), size, fill=c, anchor="ls", alpha=alpha * grow)


# ---------------------------------------------------------------- photos and illustrations
def photo(path):
    """A photo kept in tmp/.cache/skytree-shadow/photos/ (a file name there, or a full path)."""
    p = Path(path)
    return Image.open(p if p.is_absolute() else PHOTOS / p).convert("RGB")


def push(img: Image.Image, t, t0, t1, zoom=(1.0, 1.08), focus=(0.5, 0.5)):
    """Slowly push in on a full-frame image from t0 to t1 (a 3D frame, a still)."""
    u = ease((t - t0) / max(0.1, t1 - t0))
    z = zoom[0] + (zoom[1] - zoom[0]) * u
    if z <= 1.0001:
        return img.copy()
    cw, chh = W / z, H / z
    x0, y0 = (W - cw) * focus[0], (H - chh) * focus[1]
    return img.crop((int(x0), int(y0), int(x0 + cw), int(y0 + chh))).resize((W, H), Image.BILINEAR)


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
    top, bot = np.array([35, 35, 43]), np.array([22, 22, 29])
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
