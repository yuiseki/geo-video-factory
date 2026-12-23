"""1月2日 箱根駅伝の5区を、断面・登りと下り・平地の距離から問う。"""

import subprocess

from PIL import Image, ImageDraw, ImageEnhance, ImageOps
from thumbnail_v5 import (
    ROOT,
    SIZE,
    INK,
    RED,
    SANS,
    LANCZOS,
    module,
    stamp,
    text,
    paper,
    fade,
    bright,
    save_set,
)

EPISODE = ROOT / "projects/2026/12/15/hakone-ekiden-terrain"
FLYOVER = EPISODE / "flyover/assets"
SLUG = "2027-01-02-hakone-ekiden-terrain"
UP, DOWN = "#ff5a45", "#57c3e6"  # 本編と同じ、登りは朱、下りは青


def plate(name, sec, scale, x, y, light=1.25):
    """3D の画の1コマを scale 倍し、左上を (x, y) に置いた 1280x720。

    下の出典の帯 (1040 px より下) と、右の端は使わない。
    """
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-ss", str(sec), "-i", str(FLYOVER / f"{name}.mp4"),
         "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
        check=True, capture_output=True,
    ).stdout
    im = Image.frombytes("RGB", (1920, 1080), raw).crop((0, 0, 1920, 1040))
    im = im.resize((round(1920 * scale), round(1040 * scale)), LANCZOS)
    if y + im.height < SIZE[1] or x + im.width < SIZE[0]:
        raise ValueError("3D の画が右か下で足りない")
    out = Image.new("RGB", SIZE, im.getpixel((im.width // 2, 2)))
    if x > 0:  # 左の余白は暗幕の下に隠れる。継ぎ目が見えないように、画を折り返して埋める
        out.paste(ImageOps.mirror(im.crop((0, 0, x, im.height))), (0, y))
    out.paste(im, (x, y))
    return ImageEnhance.Brightness(out).enhance(light)


def archive():
    im = paper("五区だけが", "なぜ壁に")
    # 往路の標高の断面。横は距離、縦は標高で、縦を大きく強調している。
    art = module(EPISODE / "packaging/thumbs.py").profile_art(
        774, 627, "#d9dcd4", "#4d544c", RED
    )
    im.paste(art, (458, 46))
    d = ImageDraw.Draw(im)
    d.rectangle((458, 46, 1231, 672), outline=INK, width=2)
    d.rectangle((458, 46, 1070, 111), fill=INK)
    text(im, 476, 60, "箱根駅伝　往路　高さを強調", 44, "white", SANS)
    return im


def arrow(im, points, color, width=20, head=46):
    """points の折れ線を矢印にする。最後の点が先端。"""
    k = 3
    big = Image.new("RGBA", (SIZE[0] * k, SIZE[1] * k))
    d = ImageDraw.Draw(big)
    (ax, ay), (bx, by) = points[-2:]
    n = ((bx - ax) ** 2 + (by - ay) ** 2) ** 0.5
    ux, uy = (bx - ax) / n, (by - ay) / n
    for grow, fill in ((6, "white"), (0, color)):
        h, w = head + grow, width + 2 * grow
        tip = (bx + ux * grow * 1.6, by + uy * grow * 1.6)
        neck = (bx - ux * h, by - uy * h)
        line = [*points[:-1], (neck[0] + ux * 4, neck[1] + uy * 4)]
        d.line([(x * k, y * k) for x, y in line], fill, w * k, joint="curve")
        d.polygon(
            [(x * k, y * k) for x, y in (
                tip,
                (neck[0] - uy * h * 0.72, neck[1] + ux * h * 0.72),
                (neck[0] + uy * h * 0.72, neck[1] - ux * h * 0.72),
            )],
            fill,
        )
    big = big.resize(SIZE, LANCZOS)
    im.paste(big, (0, 0), big)


def observation():
    im = fade(plate("climb", 35, 0.78, 130, -70, 1.35))
    text(im, 51, 49, "地理異変探索室　／　箱根駅伝", 30, "white", SANS)
    text(im, 43, 149, "同じ山の", 112, "white")
    text(im, 43, 289, "登りと下り", 112, "white")
    text(im, 43, 429, "何が違う？", 122, UP)
    stamp(im, centre=(101, 633), size=95, color=(243, 63, 47))
    arrow(im, [(1010, 628), (880, 535), (838, 395)], UP)
    arrow(im, [(985, 350), (1040, 440), (1185, 535)], DOWN)
    return im


def mystery():
    im = bright(plate("wall", 11.5, 0.8, -200, 120, 1.3), "箱根駅伝の山登り")
    text(im, 44, 108, "5区は", 112, INK, SANS)
    text(im, 352, 106, "平地の何km分？", 115, RED, SANS)
    return im


def render(root):
    save_set(root / SLUG / "thumbnails/v5", (archive(), observation(), mystery()))


if __name__ == "__main__":
    render(ROOT / "projects/_release/2027-01")
