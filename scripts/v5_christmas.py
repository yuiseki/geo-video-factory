"""12月23日・24日のみのクリスマス特別編。制作中の映像には依存しない。"""

from functools import lru_cache
import csv
import json
import math
from collections import defaultdict

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from thumbnail_v5 import ROOT, SIZE, SANS, LANCZOS, module, stamp, text, save_set, paper

SNOW = ROOT / "projects/2026/12/15/white-christmas-odds"
SANTA = ROOT / "projects/2026/12/16/santa-delivers-japan"
SLEIGH = SANTA / "opening/assets/christmas_santa_sori.png"
weather = module(SNOW / "packaging/thumbs.py")
delivery = module(SANTA / "packaging/thumbs.py")
PINE = "#094638"
BERRY = "#b81f30"
MILK = "#fff9e9"
ICE = "#c8ebe3"


def flake(d, x, y, r, color, width=3):
    for i in range(6):
        t = i * math.pi / 3
        u, v = math.sin(t), math.cos(t)
        d.line((x, y, x + r * u, y + r * v), fill=color, width=width)
        for sign in (-1, 1):
            d.line(
                (
                    x + 0.55 * r * u,
                    y + 0.55 * r * v,
                    x + r * (0.78 * u + sign * 0.24 * v),
                    y + r * (0.78 * v - sign * 0.24 * u),
                ),
                fill=color,
                width=width,
            )


def holly(im, x, y):
    d = ImageDraw.Draw(im)
    for angle in (-2.9, -1.8, -0.62):
        u, v = math.cos(angle), math.sin(angle)

        def point(a, b):
            return (x + 0.72 * (a * u - b * v), y + 0.72 * (a * v + b * u))

        d.polygon(
            [
                point(a, b)
                for a, b in [
                    (0, 0),
                    (15, 17),
                    (25, 13),
                    (39, 24),
                    (46, 15),
                    (68, 16),
                    (70, 7),
                    (97, 0),
                    (70, -8),
                    (67, -17),
                    (47, -16),
                    (40, -24),
                    (24, -14),
                    (14, -17),
                ]
            ],
            fill=PINE,
        )
        d.line([point(0, 0), point(77, 0)], fill="#8abc94", width=2)
    for dx, dy in [(-14, -7), (12, -11), (3, 10)]:
        d.ellipse(
            (x + dx - 13, y + dy - 13, x + dx + 13, y + dy + 13),
            fill=BERRY,
            outline=MILK,
            width=2,
        )
        d.ellipse((x + dx - 6, y + dy - 7, x + dx - 2, y + dy - 3), fill=MILK)


def sleigh(im, cx, cy, width):
    src = Image.open(SLEIGH).convert("RGBA")
    src.thumbnail((width, 400), LANCZOS)
    src = src.rotate(-8, expand=True, resample=Image.Resampling.BICUBIC)
    im.paste(src, (cx - src.width // 2, cy - src.height // 2), src)


def route(im, frame, color):
    lat, lon, _ = delivery.load_route()
    x, y = frame.xy(lat, lon)
    ImageDraw.Draw(im).line(list(zip(x.tolist(), y.tolist())), fill=color, width=1)


def snowfall(frame, im):
    # 1991〜2020年の12月25日、観測可能年のみ。積雪率を円の半径に反映。
    counts = defaultdict(list)
    with (weather.CACHE / "station_year.csv").open() as f:
        for row in csv.DictReader(f):
            if 1991 <= int(row["year"]) <= 2020 and int(row["has_depth"]):
                counts[row["block"]].append(int(row["B"]))
    d = ImageDraw.Draw(im)
    for st in json.loads((weather.CACHE / "stations.json").read_text()):
        values = counts[st["block"]]
        if not values:
            continue
        x, y = frame.xy(st["lat"], st["lon"])
        r = 3 + 9 * math.sqrt(sum(values) / len(values))
        d.ellipse((x - r, y - r, x + r, y + r), fill=MILK, outline=PINE, width=1)


@lru_cache(maxsize=2)
def land(*params):
    frame = weather.Frame(*params)
    return frame, *weather.load_land(frame)


def archive(santa):
    im = paper("サンタの", "配達地図") if santa else paper("降る雪と", "積もる雪")
    d = ImageDraw.Draw(im)
    for k in range(0, 1280, 48):
        for y in (5, 705):
            d.polygon(
                [(k, y), (k + 16, y), (k + 7, y + 10), (k - 9, y + 10)],
                fill=BERRY if k % 96 else PINE,
            )
    holly(im, 88, 231)
    frame, mask, edge = land(778, 626, 122.0, 25.65, 46.75)
    card = Image.new("RGB", mask.size, "#d6e6d9")
    cd = ImageDraw.Draw(card)
    for x in range(0, 778, 52):
        cd.line((x, 0, x, 626), fill="#bfd5c8")
    for y in range(0, 626, 52):
        cd.line((0, y, 778, y), fill="#bfd5c8")
    card.paste("#f9f3dd" if santa else "#277365", (0, 0), mask)
    card.paste("#7ca190", (0, 0), edge)
    if santa:
        route(card, frame, BERRY)
        sleigh(card, 189, 209, 307)
    else:
        snowfall(frame, card)
        flake(cd, 171, 200, 88, "#ffffff", 9)
        flake(cd, 171, 200, 60, "#599989", 3)
    cd.rectangle((1, 1, 776, 624), outline=PINE, width=3)
    cd.rectangle((0, 0, 393, 61), fill=PINE)
    text(
        card,
        18,
        13,
        "聖夜の巡回ルート" if santa else "12月25日の積雪率",
        37,
        MILK,
        SANS,
    )
    if not santa:
        text(card, 20, 78, "1991–2020　円の大きさは積雪率", 21, PINE, SANS)
    im.paste(card, (455, 46))
    return im


def tree(d, x, y, h, decor=False):
    d.rectangle((x - h * 0.03, y - h * 0.24, x + h * 0.03, y), fill="#533933")
    for j in range(5):
        top = y - h * (1 - 0.135 * j)
        bottom = top + h * (0.28 + 0.03 * j)
        r = h * (0.115 + j * 0.053)
        d.polygon(
            [(x, top), (x - r, bottom), (x, bottom - 0.03 * h), (x + r, bottom)],
            fill=["#137761", "#0d604d", "#0b5344", "#09483c", "#073d33"][j],
        )
        d.line(
            [
                (x - r, bottom),
                (x - r * 0.56, bottom - 0.03 * h),
                (x, bottom - 0.045 * h),
                (x + r * 0.56, bottom - 0.03 * h),
                (x + r, bottom),
            ],
            fill=ICE,
            width=max(2, int(h * 0.012)),
        )

    if decor:
        for j in range(5):
            strand = []
            for i in range(2 * j + 3):
                t = i / (2 * j + 2) - 0.5
                a = x + t * (61 + 49 * j)
                b = y - h * (0.806 - 0.153 * j + 0.168 * t * t)
                strand.append((a, b))
            d.line(strand, fill="#ffd3a3", width=3)
            for i, (a, b) in enumerate(strand):
                q = 10 if (i + j) % 2 else 7
                d.ellipse(
                    (a - q, b - q, a + q, b + q),
                    fill=["#ff5555", "#fff7d9", "#ffbf92"][(i + j) % 3],
                )
        d.polygon(
            [
                (
                    x + math.sin(i * math.pi / 5) * (44 if i % 2 == 0 else 19),
                    y - h - math.cos(i * math.pi / 5) * (44 if i % 2 == 0 else 19),
                )
                for i in range(10)
            ],
            fill="#ffcc57",
        )


def night(santa):
    rng = np.random.default_rng(24)
    sky = Image.new("RGB", SIZE)
    d = ImageDraw.Draw(sky)
    for y in range(720):
        c = np.array([4, 35, 35]) + np.array([54, 103, 90]) * (y / 720) ** 2
        d.line((0, y, 1280, y), fill=tuple(c.astype(int)))
    d.ellipse((848, 59, 1168, 379), fill="#fff3d5")
    for _ in range(460):
        x, y = rng.integers([0, 0], [1280, 708])
        if x < 696 and y < 596:
            continue
        q = int(rng.choice([1, 2, 3, 5]))
        d.ellipse((x - q, y - q, x + q, y + q), fill=ICE)
    for x, y, r in [(736, 103, 25), (1200, 399, 29), (803, 357, 19), (548, 605, 23)]:
        flake(d, x, y, r, MILK)
    d.ellipse((-100, 592, 1790, 1045), fill="#a6d3cb")
    for x in range(180, 1300, 38):
        tree(d, x, 674, int(rng.integers(65, 163)))
    for x, h in [(320, 55), (464, 85), (627, 59), (783, 105), (1118, 81)]:
        y = 692 - h
        d.rectangle((x - 54, y, x + 54, 675), fill="#963134")
        d.polygon([(x - 68, y), (x, y - 53), (x + 68, y)], fill=BERRY)
        d.line([(x - 68, y), (x, y - 53), (x + 68, y)], fill=MILK, width=11)
        for off in (-31, 16):
            d.rectangle((x + off, y + 12, x + off + 17, y + 38), fill="#ffe7a5")
    d.ellipse((-200, 650, 1510, 940), fill="#e5f5ee")
    if santa:
        sleigh(sky, 955, 305, 592)
        tree(d, 1207, 695, 228)
    else:
        tree(d, 978, 694, 507, True)
    text(
        sky,
        47,
        46,
        "地理異変探索室　／　クリスマス特別編"
        if santa
        else "地理異変探索室　／　12月25日の観測記録",
        30,
        MILK,
        SANS,
    )
    for y, line, size, col in (
        [
            (119, "サンタは", 120, MILK),
            (261, "一晩で", 137, "#ff7665"),
            (413, "間に合う？", 118, MILK),
        ]
        if santa
        else [
            (128, "東京の", 120, MILK),
            (263, "クリスマス", 121, MILK),
            (403, "積雪は何回？", 111, "#ff8474"),
        ]
    ):
        text(sky, 39, y, line, size, col)
    stamp(sky, centre=(102, 618), size=110, color=(255, 83, 72))

    return sky


def city(santa):
    frame, mask, edge = land(*SIZE, 128.9, 13.0, 38.26)
    im = Image.new("RGB", SIZE, "#c4e6e2")
    im.paste("#488670", (0, 0), mask)
    im.paste("#8cb7a0", (0, 0), edge)
    if santa:
        route(im, frame, "#ffe9d6")
    veil = Image.new("L", SIZE)
    d = ImageDraw.Draw(veil)
    for y in range(356):
        d.line((0, y, 1280, y), fill=int(255 * min(1, (356 - y) / 146)))
    im.paste(MILK, (0, 0), veil)
    stamp(im, centre=(72, 52), size=73)
    text(
        im,
        129,
        37,
        "地理異変探索室　／　クリスマスイブ"
        if santa
        else "地理異変探索室　／　クリスマスの雪",
        31,
        PINE,
        SANS,
    )
    holly(im, 1193, 83)
    if santa:
        text(im, 40, 111, "サンタは", 115, PINE, SANS)
        text(im, 500, 100, "何時", 127, BERRY, SANS)
        text(im, 759, 117, "に来る？", 110, PINE, SANS)
        sleigh(im, 335, 381, 450)
    else:
        text(im, 41, 114, "雪が", 117, PINE, SANS)
        text(im, 279, 104, "降りやすい", 120, BERRY, SANS)
        text(im, 887, 117, "のは？", 108, PINE, SANS)
    d = ImageDraw.Draw(im)
    for name, lat, lon, dx, dy in (
        [("大阪", 34.69, 135.5, -80, 121), ("東京", 35.68, 139.69, 30, 98)]
        if santa
        else [("福岡", 33.59, 130.402, 15, -114), ("東京", 35.69, 139.69, 30, 98)]
    ):
        x, y = frame.xy(lat, lon)
        a, b = x + dx, y + dy
        d.line((x, y, a, b), fill=PINE, width=7)
        d.rounded_rectangle(
            (a - 100, b - 50, a + 100, b + 50),
            radius=14,
            fill=PINE,
            outline=MILK,
            width=4,
        )
        d.text(
            (a, b - 4), name, font=ImageFont.truetype(SANS, 73), fill=MILK, anchor="mm"
        )
        d.ellipse((x - 18, y - 18, x + 18, y + 18), fill=BERRY, outline=MILK, width=5)
    for x, y, r in [(857, 585, 32), (1175, 558, 54), (967, 544, 18)]:
        flake(d, x, y, r, "#ffffff", 5)
    return im


def render(root):
    for santa, slot in [
        (False, "23-white-christmas-odds"),
        (True, "24-santa-delivers-jp"),
    ]:
        save_set(
            root / f"2026-12-{slot}/thumbnails/v5",
            (archive(santa), night(santa), city(santa)),
        )


if __name__ == "__main__":
    render(ROOT / "projects/_release/2026-12")
