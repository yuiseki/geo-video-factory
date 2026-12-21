"""縦型の独立した２話。既存の公開先スラッグを維持する。"""

import json
from functools import lru_cache
from PIL import Image, ImageDraw, ImageOps
from aerial import pairs, background, K, project
from design import blank, label, MINT, CORAL, BG, circle, ease
from sun import data, polar, video, clock

deck = data("../open_sky_decks/ueno")[3]
assert deck["kind"] == "deck" and deck["winter_sun_h_pointcloud"] == 8
pairs["bridge"] = [[deck["lon"], deck["lat"]]] * 2
overlays = json.loads((K / "chapters/ch06.json").read_text())["shots"][0]["overlays"]


def center(o):
    return [(min(a) + max(a)) / 2 for a in zip(*o["coords"])]


pairs["shops"] = [center(overlays[0])] * 2


def position(o):
    x, y = project(*center(o), 17)
    a, b = project(*pairs["shops"][0], 17)
    return 540 + (x - a) * 512, 540 + (y - b) * 512


shops = [position(o) for o in overlays if o["type"] == "polygon"]
radius = position({"coords": overlays[0]["coords"][:1]})[0] - 540
assert len(shops) == 6


@lru_cache(None)
def photo(i):
    return ImageOps.fit(
        Image.open(K / f"work/photos/{[102, 90][i]}.jpg").convert("RGB"), (1080, 500)
    )


def frame(key, u):
    j = int(key[-1]) - 1
    t = ease(u * 1.25)
    im = blank()
    d = ImageDraw.Draw(im)
    if key.startswith("bridge"):
        if j < 3:
            im.paste(video("上野", [u * 0.35, u, 0.75 + 0.24 * u][j]))
            label(d, 520, 110, ["上野駅", clock(u), "地上の最長地点"][j], 73)
            if j == 2:
                d.rounded_rectangle((80, 817, 990, 888), 25, BG)
                d.rounded_rectangle((88, 825, 110 + 862 * t * 460 / 480, 880), 22, MINT)
                label(d, 538, 968, f"{round(460 * t)} 分 / 480 分", 66)
        elif j < 5:
            im.paste(background("bridge")[0])
            if j == 3:
                d.line((466, 492, 466 + 270 * t, 492 + 137 * t), MINT, 26)
            else:
                circle(d, 540, 540, 45, BG)
                circle(d, 540, 540, 32, CORAL)
                label(d, 515, 933, clock(u) + "  日なた", 70)
            label(d, 532, 117, "パンダ橋", 81)
        else:
            polar(d, "../open_sky_decks/ueno", 531, 520, 417, u, "mask")
            label(d, 532, 491, "天空率", 59)
            label(d, 533, 605, f"{round(deck['svf_pointcloud'] * 100)}％", 120)
            label(d, 530, 1008, "白い線は太陽の通り道", 44)
    elif j == 2:
        a = background("shops")[0]
        im.paste(
            a.resize((2160, 2160), Image.Resampling.BILINEAR).crop(
                (540, 540, 1620, 1620)
            )
        )
        r = radius * 2
        d.arc(
            (540 - r, 540 - r, 540 + r, 540 + r), -90, -90 + 360 * ease(u * 4), MINT, 12
        )
        n = min(6, int(8 * u))
        for x, y in shops[:n]:
            circle(d, x * 2 - 540, y * 2 - 540, 38, BG)
            circle(d, x * 2 - 540, y * 2 - 540, 28, CORAL)
        label(d, 519, 79, "祐天寺駅  /  半径100 m", 57)
        label(d, 530, 982, f"{n} 店", 97)
    else:
        for i, (name, c) in enumerate([("祐天寺", MINT), ("田町", CORAL)]):
            y = 550 * i
            im.paste(photo(i), (0, y))
            label(d, 230, 89 + y, name + "駅", 69, c)
            count = j >= 4
            if count:
                n = 6 if not i else (round(7 * t) if j == 4 else 7)
                for k in range(n):
                    x = 92 + k * 100
                    d.rounded_rectangle((x, 371 + y, x + 76, 449 + y), 11, c)
                    label(d, x + 38, 409 + y, str(k + 1), 44, BG, 70, 0)
                label(d, 891, 410 + y, f"{n}店", 77)
            else:
                q = [29907, 251710][i]
                if j == 0 and i == 1:
                    label(d, 529, 396 + y, "乗降は約８倍", 71)
                    continue
                width = (t if j == 0 or j == 1 or i else 1) * q / 251710
                d.rounded_rectangle((74, 424 + y, 96 + 857 * width, 466 + y), 15, c)
                label(d, 514, 353 + y, f"{q:,} 人 / 日", 65)
    return im
