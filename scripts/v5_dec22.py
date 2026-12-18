"""12月22日 東西の境目を、線の数・人口・名古屋から問う。"""

from PIL import ImageDraw, ImageOps, ImageEnhance, ImageFont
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

EPISODE = ROOT / "projects/2026/12/15/east-west-lines"
maps = module(EPISODE / "packaging/thumbs.py")
CHUBU = maps.VIEWS["chubu"]


def archive():
    im = paper("東西の境目", "なぜ")
    text(im, 144, 392, "11", 122, RED, SANS)
    text(im, 215, 508, "本", 124, RED, vertical=True)
    terrain = ImageOps.colorize(
        ImageOps.grayscale(maps.frame("chubu")),
        "#52635e",
        "#fff9e7",
        mid="#d8d4b9",
        midpoint=74,
    )
    # 重なった境界を判別できるように既存の模式図と同様に少しずらす。
    lines = maps.lines_layer(CHUBU, width=8, spread=6, glow=False)
    terrain.paste(RED, (0, 0), lines.getchannel("A"))
    crop = terrain.crop((296, 43, 1484, 1005)).resize((774, 627), LANCZOS)
    im.paste(crop, (458, 46))
    d = ImageDraw.Draw(im)
    d.rectangle((458, 46, 1231, 672), outline=INK, width=2)
    d.rectangle((458, 46, 784, 103), fill=INK)
    text(im, 474, 57, "中部・近畿　模式図", 32, "white", SANS)
    return im


def observation():
    pop = maps.population({"center": [129.8, 38.45], "zoom": 5.06})
    lights = ImageOps.colorize(
        ImageOps.grayscale(pop), "#100f10", "#fffdf3", mid="#edb495", midpoint=155
    )
    im = fade(lights.resize(SIZE, LANCZOS))
    text(im, 51, 49, "地理異変探索室　／　日本の人口", 30, "white", SANS)
    text(im, 43, 149, "人口を", 112, "white")
    text(im, 39, 277, "半分", 145, "#ff6452")
    text(im, 338, 309, "にする", 94, "white")
    text(im, 42, 445, "線はどこ？", 106, "white")
    stamp(im, centre=(101, 633), size=95, color=(243, 63, 47))
    return im


def nagoya():
    photo = ImageEnhance.Brightness(maps.frame("chubu")).enhance(1.68)
    im = bright(maps.finish(photo), "東日本と西日本")
    text(im, 57, 96, "名古屋", 133, RED, SANS)
    text(im, 460, 117, "は", 106, INK, SANS)
    text(im, 591, 97, "東？ 西？", 130, INK, SANS)
    x, y = maps.to_px(CHUBU, *maps.NAGOYA)
    x, y = x * SIZE[0] / maps.W, y * SIZE[1] / (maps.H - maps.CREDIT)
    d = ImageDraw.Draw(im)
    # ピンの先端を名古屋の座標に合わせる。
    for radius, tip, color in [(47, 5, "white"), (41, -6, "#d32119")]:
        cy = y - 78
        d.polygon(
            [
                (x - radius * 0.85, cy + radius * 0.5),
                (x, y + tip),
                (x + radius * 0.85, cy + radius * 0.5),
            ],
            fill=color,
        )
        d.ellipse((x - radius, cy - radius, x + radius, cy + radius), fill=color)
    d.ellipse((x - 16, cy - 16, x + 16, cy + 16), fill="white")
    for px, word in [(298, "西日本"), (962, "東日本")]:
        d.text(
            (px, 465),
            word,
            font=ImageFont.truetype(SANS, 81),
            anchor="mm",
            fill="white",
            stroke_width=4,
            stroke_fill=INK,
        )
    return im


def render(root):
    save_set(
        root / "2026-12-22-east-west-lines/thumbnails/v5",
        (archive(), observation(), nagoya()),
    )


if __name__ == "__main__":
    render(ROOT / "projects/_release/2026-12")
