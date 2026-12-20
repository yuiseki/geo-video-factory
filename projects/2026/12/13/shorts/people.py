from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageOps


@lru_cache(None)
def figure(name, h, flip):
    for root in [
        "../../../11/24/tokaido-hakone-video/assets/irasutoya",
        "../../11/mt-fuji-disappear/assets/irasutoya",
        "../../../../../tmp/.cache/irasutoya",
    ]:
        p = Path(root) / (name + ".png")
        if p.exists():
            break
    a = Image.open(p).convert("RGBA")
    a = a.crop(a.getbbox())
    a = a.resize((round(a.width * h / a.height), h), Image.Resampling.LANCZOS)
    return ImageOps.mirror(a) if flip else a


def place(im, name, x, y, h, flip=False):
    a = figure(name, h, flip)
    im.paste(a, (round(x - a.width / 2), round(y - h)), a)
