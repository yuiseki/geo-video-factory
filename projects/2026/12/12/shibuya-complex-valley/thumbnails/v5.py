"""渋谷駅のサムネイル v5。既存の試作と同じレンダーを使う。"""

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFont, ImageOps

from anomaly import (
    FONT_SANS_BLK,
    FONT_SANS_BOLD,
    FONT_SERIF_BLK,
    HERE,
    OUT,
    load_clean_frame,
    paste_direct_hanko,
)

INK = "#211f1d"
RED = "#ba241b"
SIZE = (1280, 720)
X = np.arange(1280)[None, :]
Y = np.arange(720)[:, None]


def frame(name):
    return load_clean_frame(f"thumb-bg-{name}/frames/00000.jpg")


def label(im, x, y, text, size, color=INK, face=FONT_SERIF_BLK, vertical=False):
    font = ImageFont.truetype(face, size)
    draw = ImageDraw.Draw(im)
    if vertical:
        for i, char in enumerate(text):
            draw.text((x, y + i * size), char, color, font, anchor="mt")
    else:
        draw.text((x, y), text, color, font, anchor="lt")


def mask(values):
    return Image.fromarray((255 * np.clip(values, 0, 1)).astype("uint8"))


def archive():
    rng = np.random.default_rng(19)
    paper = np.array([239, 231, 211]) + rng.normal(0, 4, (720, 1280, 1))
    im = Image.fromarray(paper.astype("uint8"))
    draw = ImageDraw.Draw(im, "RGBA")
    for i in range(0, 1280, 54):
        draw.line((i, 0, i, 720), (96, 74, 44, 23))
        draw.line((0, i, 1280, i), (96, 74, 44, 23))
    draw.rectangle((19, 19, 1260, 700), outline=(51, 39, 25, 170), width=2)
    label(im, 54, 50, "地理異変探索室", 31, face=FONT_SANS_BOLD)
    draw.line((55, 99, 432, 99), INK, 2)
    label(im, 370, 125, "渋谷の建物を", 89, vertical=True)
    label(im, 238, 122, "消したら", 123, RED, vertical=True)
    paste_direct_hanko(im, centre=(92, 597), size=109, color=(180, 39, 22))
    for y, scene, caption in [
        (44, "buildings-x3", "現在の渋谷"),
        (371, "valley-x3", "建物なし"),
    ]:
        tile = ImageOps.fit(frame(scene), (766, 304), centering=(0.5, 0.57))
        if scene == "valley-x3":
            tile = ImageEnhance.Color(tile).enhance(0.80)
        im.paste(tile, (466, y))
        draw.rectangle((465, y - 1, 1232, y + 304), outline=INK, width=2)
        draw.rectangle((466, y, 660, y + 52), fill=INK)
        label(im, 480, y + 10, caption, 32, "white", FONT_SANS_BOLD)
    return im


def observation():
    city = (
        frame("dense-lines")
        .crop((0, 73, 945, 605))
        .resize(SIZE, Image.Resampling.LANCZOS)
    )
    city = ImageEnhance.Contrast(city).enhance(1.22)
    im = Image.composite(
        city,
        Image.new("RGB", SIZE, "#17191a"),
        mask(0.06 + 0.94 * np.clip((X - 375 + Y * 0.22) / 524, 0, 1)),
    )
    label(im, 55, 53, "地理異変探索室　／　渋谷駅", 31, "white", FONT_SANS_BOLD)
    label(im, 44, 178, "地下鉄が", 131, "white")
    label(im, 43, 348, "地上", 135, "white")
    label(im, 325, 317, "3", 206, "#ff513f", FONT_SANS_BLK)
    label(im, 456, 347, "階", 135, "white")
    paste_direct_hanko(im, centre=(111, 602), size=120, color=(246, 64, 48))
    return im


def mystery():
    city = (
        frame("buildings-x3")
        .crop((147, 94, 1107, 634))
        .resize(SIZE, Image.Resampling.LANCZOS)
    )
    city = ImageEnhance.Contrast(city).enhance(1.19)
    im = Image.composite(
        city,
        Image.new("RGB", SIZE, "#faf9f3"),
        mask(np.broadcast_to(0.02 + (Y - 157) / 142, (720, 1280))),
    )
    label(im, 135, 34, "地理異変探索室", 32, face=FONT_SANS_BOLD)
    label(im, 35, 102, "渋谷駅", 132, face=FONT_SANS_BLK)
    label(im, 425, 123, "で", 106, face=FONT_SANS_BLK)
    label(im, 523, 99, "迷う", 135, RED, FONT_SANS_BLK)
    label(im, 799, 127, "のはなぜ？", 92, face=FONT_SANS_BLK)
    paste_direct_hanko(im, centre=(74, 49), size=68)
    return im


def main():
    target = OUT / "v5"
    target.mkdir(parents=True, exist_ok=True)
    sheet = Image.new("RGB", (1152, 216))
    for i, (name, render) in enumerate(
        [("1-archive", archive), ("2-observation", observation), ("3-mystery", mystery)]
    ):
        path = target / (name + ".jpg")
        render().save(path, quality=94, subsampling=0)
        with Image.open(path) as saved:
            sheet.paste(
                saved.resize((384, 216), Image.Resampling.LANCZOS), (384 * i, 0)
            )
    (HERE / "out").mkdir(exist_ok=True)
    sheet.save(HERE / "out/v5.png")


if __name__ == "__main__":
    main()
