"""地理異変探索室 v5 の紙面、観測図、明るい問いと縮小見本。"""

import importlib.util
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
SIZE = (1280, 720)
INK = "#221f1a"
RED = "#b52219"
SERIF = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Black.ttc"
SANS = SERIF.replace("Serif", "Sans")
LANCZOS = Image.Resampling.LANCZOS


def module(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    obj = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(obj)
    return obj


stamp = module(
    ROOT / ".agents/skills/geo-video-thumbnail/assets/ihen_stamp.py"
).paste_direct_hanko


def text(im, x, y, s, size, fill=INK, font=SERIF, vertical=False):
    f = ImageFont.truetype(font, size)
    d = ImageDraw.Draw(im)
    if vertical:
        for i, c in enumerate(s):
            d.text((x, y + i * size), c, fill, f, anchor="mt")
    else:
        d.text((x, y), s, fill, f, anchor="lt")


def paper(first, second):
    noise = np.random.default_rng(20).normal(0, 4, (720, 1280, 1))
    im = Image.fromarray((noise + [239, 231, 211]).astype("uint8"))
    d = ImageDraw.Draw(im, "RGBA")
    for i in range(0, 1280, 54):
        d.line((i, 0, i, 720), (96, 74, 44, 24))
        d.line((0, i, 1280, i), (96, 74, 44, 24))
    d.rectangle((19, 19, 1260, 700), outline=INK, width=2)
    text(im, 50, 49, "地理異変探索室", 32, font=SANS)
    d.line((50, 97, 420, 97), INK, 2)
    text(im, 353, 128, first, 100, vertical=True)
    text(im, 215, 125, second, 129, RED, vertical=True)
    stamp(im, centre=(87, 593), size=102, color=(181, 37, 26))
    return im


def fade(im, dark=True):
    x = np.arange(1280)[None, :]
    y = np.arange(720)[:, None]
    opacity = (
        (x - 342 + y * 0.11) / 490
        if dark
        else np.broadcast_to((y - 151) / 134, (720, 1280))
    )
    mask = Image.fromarray((np.clip(opacity, 0.05, 1) * 255).astype("uint8"))
    bg = Image.new("RGB", SIZE, "#191918" if dark else "#fbfaf4")
    return Image.composite(im, bg, mask)


def bright(im, subject):
    im = fade(im, False)
    stamp(im, centre=(75, 51), size=68)
    text(im, 133, 36, "地理異変探索室　／　" + subject, 33, font=SANS)
    return im


def save_set(out, images):
    out.mkdir(parents=True, exist_ok=True)
    sheet = Image.new("RGB", (1152, 216))
    for i, (name, im) in enumerate(
        zip(("1-archive", "2-observation", "3-mystery"), images, strict=True)
    ):
        path = out / (name + ".jpg")
        im.save(path, quality=94, subsampling=0)
        with Image.open(path) as saved:
            sheet.paste(saved.resize((384, 216), LANCZOS), (384 * i, 0))
    sheet.save(out / "preview.png")
