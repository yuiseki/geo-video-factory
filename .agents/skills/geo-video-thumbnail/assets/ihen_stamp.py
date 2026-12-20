"""The 「異変」 mark of the series 地理異変探索室, and the series' headline lettering, for thumbnails.

Every thumbnail of the series carries this two-character mark somewhere (the owner, 2026-12-16).
Two looks, same words:

  hanko    a red ink seal, as stamped on an investigation file: double border, rough ink, tilted
  sticker  a round yellow sticker with red letters and a white rim, as stuck on a shop shelf

    python ihen_stamp.py OUT_DIR            # writes ihen_hanko.png and ihen_sticker.png (RGBA, 600 px)

From another script:

    sys.path.insert(0, "<REPO>/.agents/skills/geo-video-thumbnail/assets")
    from ihen_stamp import stamp, paste_stamp, headline
    paste_stamp(img, "hanko", centre=(1090, 400), size=300)       # img is a 1280x720 RGB(A) PIL image
    headline(img, ["日本の中心が", "7か所ある"], x=44, y=36, size=118)

The headline is yellow letters with a red edge and a white outer edge (the owner's choice, 2026-12-15),
in Dela Gothic One (SIL Open Font License, github.com/google/fonts ofl/delagothicone), fetched once into
tmp/.cache/fonts/. Without the network it falls back to Noto Sans CJK JP Black.
Do not imitate a game's or a brand's look: only the word and the idea of spotting an anomaly are used.
"""
from __future__ import annotations

import math
import sys
import urllib.request
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

REPO = Path(__file__).resolve().parents[4]
FONT_DIR = REPO / "tmp" / ".cache" / "fonts"
DELA = FONT_DIR / "DelaGothicOne-Regular.ttf"
DELA_URL = "https://raw.githubusercontent.com/google/fonts/main/ofl/delagothicone/DelaGothicOne-Regular.ttf"


def _noto(name: str) -> str:
    """A Noto CJK .ttc: the Linux package's path, or a copy in tmp/.cache/fonts (macOS has no /usr/share/fonts)."""
    system = Path("/usr/share/fonts/opentype/noto") / name
    return str(system if system.exists() else FONT_DIR / name)


NOTO_SANS = _noto("NotoSansCJK-Black.ttc")
NOTO_SERIF = _noto("NotoSerifCJK-Black.ttc")
RED = (214, 18, 26)
YELLOW = (255, 230, 0)
WORD = "異変"


def display_font(px: int) -> ImageFont.FreeTypeFont:
    if not DELA.exists():
        try:
            FONT_DIR.mkdir(parents=True, exist_ok=True)
            urllib.request.urlretrieve(DELA_URL, DELA)
        except OSError:
            return ImageFont.truetype(NOTO_SANS, px)
    return ImageFont.truetype(str(DELA), px)


def _ink(mask: Image.Image, seed: int) -> Image.Image:
    """Make a clean mask look stamped: blotchy coverage and slightly eaten edges."""
    rng = np.random.default_rng(seed)
    w, h = mask.size
    m = np.asarray(mask, np.float32) / 255
    blot = Image.fromarray((rng.random((h // 6, w // 6)) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
    blot = np.asarray(blot.filter(ImageFilter.GaussianBlur(3)), np.float32) / 255
    grain = rng.random((h, w)).astype(np.float32)
    edge = np.asarray(mask.filter(ImageFilter.GaussianBlur(2.2)), np.float32) / 255
    keep = (edge > 0.35 + 0.25 * grain) & (blot > 0.18)
    a = m * keep * (0.82 + 0.18 * blot)
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))


def _hanko(n: int, seed: int) -> Image.Image:
    s = n
    mask = Image.new("L", (s, s), 0)
    d = ImageDraw.Draw(mask)
    pad, r = int(s * 0.06), int(s * 0.12)
    d.rounded_rectangle([pad, pad, s - pad, s - pad], radius=r, outline=255, width=int(s * 0.055))
    p2 = int(s * 0.13)
    d.rounded_rectangle([p2, p2, s - p2, s - p2], radius=int(r * 0.6), outline=255, width=int(s * 0.018))
    f = ImageFont.truetype(NOTO_SERIF, int(s * 0.40))
    tw = d.textlength(WORD, font=f)
    box = d.textbbox((0, 0), WORD, font=f)
    d.text(((s - tw) / 2, (s - (box[3] - box[1])) / 2 - box[1]), WORD, font=f, fill=255)
    a = _ink(mask, seed)
    # stamped on a cream paper slip, so the red reads on dark night maps as well as on photos
    out = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    ImageDraw.Draw(out).rounded_rectangle([pad * 0.6, pad * 0.6, s - pad * 0.6, s - pad * 0.6], radius=r,
                                          fill=(247, 240, 224, 240))
    ink = Image.new("RGBA", (s, s), RED + (0,))
    ink.putalpha(a)
    out.alpha_composite(ink)
    return out


def _sticker(n: int) -> Image.Image:
    s = n
    out = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    shadow = Image.new("L", (s, s), 0)
    ImageDraw.Draw(shadow).ellipse([s * 0.06, s * 0.09, s * 0.96, s * 0.99], fill=150)
    out.putalpha(shadow.filter(ImageFilter.GaussianBlur(s * 0.025)))
    d = ImageDraw.Draw(out)
    d.ellipse([s * 0.03, s * 0.03, s * 0.93, s * 0.93], fill=(255, 255, 255, 255))
    d.ellipse([s * 0.07, s * 0.07, s * 0.89, s * 0.89], fill=RED + (255,))
    d.ellipse([s * 0.125, s * 0.125, s * 0.835, s * 0.835], fill=YELLOW + (255,))
    f = display_font(int(s * 0.33))
    cx = cy = s * 0.48
    box = d.textbbox((0, 0), WORD, font=f, stroke_width=int(s * 0.018))
    d.text((cx - (box[2] - box[0]) / 2 - box[0], cy - (box[3] - box[1]) / 2 - box[1]), WORD, font=f,
           fill=RED + (255,), stroke_width=int(s * 0.018), stroke_fill=(255, 255, 255, 255))
    return out


def stamp(style: str = "hanko", size: int = 600, angle: float | None = None, seed: int = 7) -> Image.Image:
    """The mark as an RGBA image `size` px wide, tilted (hanko -11 degrees, sticker +9 by default)."""
    base = _hanko(size, seed) if style == "hanko" else _sticker(size)
    angle = (-11 if style == "hanko" else 9) if angle is None else angle
    return base.rotate(angle, resample=Image.BICUBIC, expand=True)


def paste_stamp(img: Image.Image, style: str = "hanko", centre=(1090, 400), size: int = 300, **kw) -> Image.Image:
    """Paste the mark onto `img` (1280x720 coordinates scaled to the image), centred at `centre`."""
    k = img.width / 1280
    st = stamp(style, int(size * k * 2), **kw)
    st = st.resize((int(st.width / 2), int(st.height / 2)), Image.LANCZOS)
    x, y = int(centre[0] * k - st.width / 2), int(centre[1] * k - st.height / 2)
    if img.mode != "RGBA":
        base = img.convert("RGBA")
        base.alpha_composite(st, (x, y))
        img.paste(base.convert(img.mode))
    else:
        img.alpha_composite(st, (x, y))
    return img


def headline(img: Image.Image, lines, x=44, y=36, size=118, gap=10, colours=None):
    """Yellow letters, red edge, white outer edge. `colours` maps a line index to a fill colour."""
    k = img.width / 1280
    d = ImageDraw.Draw(img)
    f = display_font(int(size * k))
    red_w, white_w = int(size * k * 0.10), int(size * k * 0.18)
    yy = y * k
    for i, line in enumerate(lines):
        fill = (colours or {}).get(i, YELLOW)
        d.text((x * k, yy), line, font=f, fill=(255, 255, 255), stroke_width=white_w, stroke_fill=(255, 255, 255))
        d.text((x * k, yy), line, font=f, fill=RED, stroke_width=red_w, stroke_fill=RED)
        d.text((x * k, yy), line, font=f, fill=fill)
        yy += (size + gap) * k
    return img


if __name__ == "__main__":
    out = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    out.mkdir(parents=True, exist_ok=True)
    for st in ("hanko", "sticker"):
        p = out / f"ihen_{st}.png"
        stamp(st).save(p)
        print(p)


# --- the "something is off" lettering (the owner, 2026-12-16: blood is too much; the unease should come from
# the letters themselves). Each character gets its own typeface, size, tilt and baseline, black with a white
# edge, and one or two characters in red. Generic ransom-note grammar; no show's or game's logo is copied.
YUSEI = FONT_DIR / "YuseiMagic-Regular.ttf"
YUSEI_URL = "https://raw.githubusercontent.com/google/fonts/main/ofl/yuseimagic/YuseiMagic-Regular.ttf"
INK = (22, 22, 26)


def marker_font(px: int) -> ImageFont.FreeTypeFont:
    if not YUSEI.exists():
        try:
            FONT_DIR.mkdir(parents=True, exist_ok=True)
            urllib.request.urlretrieve(YUSEI_URL, YUSEI)
        except OSError:
            return display_font(px)
    return ImageFont.truetype(str(YUSEI), px)


def _faces(px: int):
    return [ImageFont.truetype(NOTO_SERIF, px), marker_font(px), display_font(px), ImageFont.truetype(NOTO_SANS, px)]


def uneasy_headline(img: Image.Image, lines, x=40, y=40, size=130, gap=10, red=(), seed=11, jitter=1.0,
                    ink=INK, edge=(255, 255, 255)):
    """Letters that do not sit right: per character a different face, size (0.8-1.2), tilt (up to 9 degrees)
    and baseline. `red` is a set of (line, character) to paint red. Returns the right edge of each line."""
    rng = np.random.default_rng(seed)
    k = img.width / 1280
    rgba = img.convert("RGBA")
    ends, yy = [], y * k
    for li, line in enumerate(lines):
        xx = x * k
        for ci, ch in enumerate(line):
            sc = 1 + jitter * rng.uniform(-0.2, 0.2)
            is_red = (li, ci) in set(red)
            if is_red:
                sc = max(sc, 1.22)  # the red character is the one the eye should land on
            px = int(size * k * sc)
            f = _faces(px)[int(rng.integers(0, 4))]
            box = f.getbbox(ch)
            w, h = box[2] - box[0], box[3] - box[1]
            pad = int(px * 0.25)
            tile = Image.new("RGBA", (w + 2 * pad, int(px * 1.5) + 2 * pad), (0, 0, 0, 0))
            d = ImageDraw.Draw(tile)
            col = RED if is_red else ink
            d.text((pad - box[0], pad), ch, font=f, fill=col, stroke_width=max(2, int(px * 0.07)), stroke_fill=edge)
            tile = tile.rotate(jitter * rng.uniform(-9, 9), resample=Image.BICUBIC, expand=True)
            dy = jitter * rng.uniform(-0.08, 0.08) * size * k + (size * k - px) * 0.5
            rgba.alpha_composite(tile, (int(xx - pad), int(yy + dy - pad)))
            xx += w + size * k * (0.04 + jitter * rng.uniform(-0.02, 0.05))
        ends.append(xx)
        yy += (size + gap) * k
    img.paste(rgba.convert(img.mode))
    return ends


# --- Refined horror/mystery/documentary helpers (2026-12-16) ---
# Three worldviews without loud POP strokes or toy stickers:
#   - direct_hanko / paste_direct_hanko: unbacked red seal stamped directly onto paper or wall
#   - alert_badge: stark crimson-bordered monitor warning tag for night-observation thumbnails
#   - quiet_uneasy_headline: stroke-free serif/antique lettering with subtle per-character unease
CRIMSON = (178, 18, 24)
SHIPPORI = FONT_DIR / "ShipporiAntiqueB1-Regular.ttf"
ZEN_ANTIQUE = FONT_DIR / "ZenAntique-Regular.ttf"
YUJI_SYUKU = FONT_DIR / "YujiSyuku-Regular.ttf"


def _serif_font(path: Path | str, px: int) -> ImageFont.FreeTypeFont:
    try:
        return ImageFont.truetype(str(path), px)
    except OSError:
        return ImageFont.truetype(NOTO_SERIF, px)


def add_grain(arr: np.ndarray, strength: float = 0.03, seed: int = 42) -> np.ndarray:
    """Add subtle film/paper grain to a float32 HxWx3 RGB array in [0, 1]."""
    rng = np.random.default_rng(seed)
    h, w = arr.shape[:2]
    noise = rng.normal(0.0, strength, (h // 2, w // 2, 1)).astype(np.float32)
    noise_up = np.repeat(np.repeat(noise, 2, axis=0), 2, axis=1)[:h, :w, :]
    return np.clip(arr + noise_up, 0.0, 1.0)


def vignette_mask(w: int, h: int, cx: float = 0.56, cy: float = 0.46,
                  strength: float = 0.50, power: float = 1.7) -> np.ndarray:
    """Return a float32 HxWx1 radial vignette multiplier."""
    yy, xx = np.mgrid[0:h, 0:w]
    r = np.hypot((xx / w - cx) * 1.15, (yy / h - cy) * 1.15)
    v = 1.0 - strength * np.clip(r ** power, 0.0, 1.5)
    return np.clip(v, 0.14, 1.0)[..., None].astype(np.float32)


def direct_hanko(size: int = 360, angle: float = -8.5, color=CRIMSON, seed: int = 7) -> Image.Image:
    """Sharp square red seal with no paper backing, for direct stamping onto maps or archival files."""
    s = size
    mask = Image.new("L", (s, s), 0)
    d = ImageDraw.Draw(mask)
    pad = int(s * 0.06)
    d.rectangle([pad, pad, s - pad, s - pad], outline=255, width=max(2, int(s * 0.055)))
    p2 = int(s * 0.14)
    d.rectangle([p2, p2, s - p2, s - p2], outline=255, width=max(1, int(s * 0.018)))
    f = ImageFont.truetype(NOTO_SERIF, int(s * 0.42))
    box = d.textbbox((0, 0), WORD, font=f)
    tw, th = box[2] - box[0], box[3] - box[1]
    d.text(((s - tw) / 2 - box[0], (s - th) / 2 - box[1]), WORD, font=f, fill=255)
    a = _ink(mask, seed)
    ink = Image.new("RGBA", (s, s), color + (0,))
    ink.putalpha(a)
    return ink.rotate(angle, resample=Image.BICUBIC, expand=True)


def paste_direct_hanko(img: Image.Image, centre=(168, 570), size: int = 185,
                       angle: float = -8.5, color=CRIMSON, seed: int = 7) -> Image.Image:
    """Stamp `direct_hanko` onto `img` using 1280x720 coordinates."""
    k = img.width / 1280
    st = direct_hanko(int(size * k * 2), angle=angle, color=color, seed=seed)
    st = st.resize((max(1, st.width // 2), max(1, st.height // 2)), Image.LANCZOS)
    x, y = int(centre[0] * k - st.width / 2), int(centre[1] * k - st.height / 2)
    base = img.convert("RGBA")
    base.alpha_composite(st, (x, y))
    img.paste(base.convert(img.mode))
    return img


def alert_badge(img: Image.Image, x: int = 58, y: int = 540, w: int = 250, h: int = 100,
                label: str = "異 変", sub: str = "地理異変探索室") -> Image.Image:
    """Draw a stark night-monitor warning badge in 1280x720 coordinates."""
    k = img.width / 1280
    base = img.convert("RGBA")
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    bx, by, bw, bh = int(x * k), int(y * k), int(w * k), int(h * k)
    d.rectangle([bx, by, bx + bw, by + bh], fill=(155, 16, 22, 225),
                outline=(255, 72, 78, 240), width=max(2, int(4 * k)))
    f = ImageFont.truetype(NOTO_SERIF, int(56 * k))
    box = d.textbbox((0, 0), label, font=f)
    tw, th = box[2] - box[0], box[3] - box[1]
    d.text((bx + (bw - tw) / 2 - box[0], by + (bh - th) / 2 - box[1]), label, font=f, fill=(250, 245, 245, 255))
    if sub:
        f_sub = _serif_font(_noto("NotoSerifCJK-Medium.ttc"), int(26 * k))
        d.text((bx + bw + int(22 * k), by + int(34 * k)), sub, font=f_sub, fill=(180, 190, 200, 215))
    base.alpha_composite(ov)
    img.paste(base.convert(img.mode))
    return img


def quiet_uneasy_headline(img: Image.Image, lines, x: int = 52, y: int = 96, size: int = 114,
                          red=(), seed: int = 19, ink=(18, 18, 20), accent=CRIMSON) -> Image.Image:
    """Stroke-free serif/antique lettering with subtle per-character scale/tilt unease (no POP white edge)."""
    k = img.width / 1280
    faces = [NOTO_SERIF, SHIPPORI, ZEN_ANTIQUE, NOTO_SERIF, YUJI_SYUKU]
    rng = np.random.default_rng(seed)
    base_rgba = img.convert("RGBA")
    d = ImageDraw.Draw(base_rgba)
    red_set = set(red)
    base_size = size * k
    yy = y * k
    for li, line in enumerate(lines):
        xx = x * k
        for ci, ch in enumerate(line):
            is_red = (li, ci) in red_set
            scale = 1.24 if is_red else float(rng.uniform(0.86, 1.08))
            ang = float(rng.uniform(-2.5, 2.5)) if is_red else float(rng.uniform(-4.5, 4.5))
            dy = -14 * k if is_red else float(rng.uniform(-10, 12)) * k
            fpath = NOTO_SERIF if is_red else faces[(li * 5 + ci) % len(faces)]
            f = _serif_font(fpath, int(base_size * scale))
            box = d.textbbox((0, 0), ch, font=f)
            cw, chh = box[2] - box[0], box[3] - box[1]
            pad = int(24 * k)
            tile = Image.new("RGBA", (cw + pad * 2, chh + pad * 2), (0, 0, 0, 0))
            dt = ImageDraw.Draw(tile)
            col = accent + (255,) if is_red else ink + (248,)
            dt.text((pad - box[0], pad - box[1]), ch, font=f, fill=col)
            tile = tile.rotate(ang, resample=Image.BICUBIC, expand=True)
            base_rgba.alpha_composite(tile, (int(xx - pad * 0.5), int(yy + (base_size - chh) * 0.55 + dy - pad * 0.5)))
            xx += cw + int(rng.uniform(2, 14) * k)
        yy += base_size * 1.28
    img.paste(base_rgba.convert(img.mode))
    return img
