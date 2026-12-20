import csv
from functools import lru_cache

import cv2
import numpy as np
from PIL import Image, ImageDraw

from design import CORAL, ICE, MINT, WHITE, blank, circle, ease, label
from people import place
from sun import DATA, capture, data


def special(key, u):
    im = blank()
    d = ImageDraw.Draw(im)
    j = int(key[-1]) - 1
    t = ease(u * 1.45)
    if key.startswith("office"):
        label(
            d,
            530,
            110,
            [
                "「ランチ、どこで買う？」",
                "千代田区",
                "住民で割ると",
                "平日 11〜14時",
                "昼の人数で割ると",
                "同じ街でも…",
            ][j],
            64,
        )
        if j in (0, 1, 2):
            place(
                im,
                "calculator_businessman" if j else "businessman_question",
                310,
                875,
                523,
            )
            label(
                d, 785, 533, ["？", f"{round(277 * t)}店", "１位"][j], 116, CORAL, 414
            )
            label(d, 785, 706, ["お昼休み", "コンビニ", "41.5店／万人"][j], 51)
        else:
            place(im, "group_people_no_dog", 530, 960, 353)
            for i, (txt, n, c) in enumerate(
                [("住民", 66680, ICE), ("昼", 1538731, MINT)]
            ):
                y = 244 + i * 167
                label(d, 163, y, txt, 47, c)
                d.rounded_rectangle(
                    (
                        255,
                        y - 18,
                        265 + 711 * n / 1538731 * (t if j == 3 else 1),
                        y + 18,
                    ),
                    14,
                    c,
                )
                label(d, 519, y + 61, f"{n:,}人", 43)
            if j == 4:
                label(d, 530, 917, "23位", 105, CORAL)
        label(d, 533, 1014, "住民 2020年  /  昼の人流 2019年", 34)
    elif key.startswith("kanda"):
        n = [3, 10, 14, 14 + round(3 * t), 24 + round(14 * u), round(47 * u)][j]
        sky, az, el, _ = data("神田")
        lit = el > sky[az.astype(int)]
        assert lit.sum() == 18
        c = CORAL if lit[n] else ICE
        label(
            d,
            530,
            92,
            f"{8 + n // 6:02}:{n % 6 * 10:02}  " + ("日なた" if lit[n] else "日陰"),
            76,
            c,
        )
        circle(d, 227 + 14 * n, 410 - 6 * min(n, 48 - n), 88, CORAL)
        for i in range(9):
            y = [345, 504, 274, 221, 478, 451, 329, 516, 295][i]
            d.rectangle((120 * i, y, 120 * i + 112, 803), "#363642")
            for h in range(y + 30, 790, 72):
                d.line((120 * i + 22, h, 120 * i + 85, h), "#676779", 14)
        d.rectangle((0, 805, 1080, 831), c)
        place(
            im, "businessman_question" if j < 4 else "walking", 290 + 130 * u, 806, 475
        )
        d.polygon([(708, 575), (864, 575), (841, 769), (731, 769)], WHITE)
        d.rectangle((695, 551, 877, 585), c)
        d.rectangle((722, 632, 851, 702), "#895749")
        if j == 2:
            label(d, 532, 384, "西口から270 m", 72)
        for i, on in enumerate(lit):
            d.rectangle(
                (60 + i * 20, 894, 76 + i * 20, 940), CORAL if on else "#505061"
            )
        circle(d, 68 + 20 * n, 876, 12, WHITE)
        label(d, 519, 999, "８時　　　日なたの時間帯　　　16時", 43)
    else:
        return technique(key, j, u)
    return im


@lru_cache(32)
def wards(n):
    im = blank()
    d = ImageDraw.Draw(im)
    rows = list(
        csv.DictReader(open("../tokyo-dominated-by-konbini/results/walk5_cells.csv"))
    )
    tail = ["千代田区", "港区", "新宿区", "豊島区", "中央区", "渋谷区"]
    order = sorted(set(r["ward"] for r in rows) - set(tail)) + tail
    for r in rows:
        i = order.index(r["ward"])
        x = round(540 + 2420 * (float(r["lon"]) - 139.74))
        y = round(540 - 2900 * (float(r["lat"]) - 35.676))
        c = (
            CORAL
            if i < 17
            else MINT
            if i < 21
            else [MINT, CORAL][(x // 8 + y // 6) % 2]
        )
        d.rectangle((x - 3, y - 2, x + 3, y + 2), c if i < n else "#424251")
    return im


stations = ["新宿", "渋谷", "東京", "池袋", "上野", "品川"]


@lru_cache(None)
def tiles(st):
    cap = capture(st)
    frames = []
    for n in range(354):
        assert cap.grab()
        if n == len(frames) * 360 // 48:
            a = cap.retrieve()[1]
            frames.append(
                Image.fromarray(
                    cv2.resize(a[135:1005, 260:1660], (510, 304))[:, :, ::-1]
                )
            )
    return frames


@lru_cache(None)
def dots(st):
    p = DATA / st
    rows = list(csv.DictReader(open(p / "eyes.csv")))
    z = np.load(p / "sunlit.npz")
    xy = np.array(
        [[float(rows[i]["east"]), -float(rows[i]["north"])] for i in z["rows"]]
    )
    xy = (xy - (xy.max(0) + xy.min(0)) / 2) * min([470, 276] / np.ptp(xy, 0)) + [
        255,
        151,
    ]
    return xy.astype(int), z["lit"]


def technique(key, j, u):
    t = ease(u * 1.25)
    if key.startswith("chains"):
        n = [
            round(17 * t),
            round(17 * t),
            17,
            17 + round(4 * t),
            21,
            21 + round(2 * t),
        ][j]
        im = wards(n).copy()
        d = ImageDraw.Draw(im)
        label(
            d,
            525,
            58,
            [
                f"残り {23 - n} 区",
                f"セブン  {n} 区",
                "残り６区",
                f"ファミマ  {n - 17} 区",
                "残るは２区",
                "２区で同点",
            ][j],
            65,
        )
        if j >= 2:
            for i, (x, y) in enumerate(
                [(570, 525), (537, 622), (434, 479), (442, 353), (633, 572), (430, 585)]
            ):
                if i >= n - 17:
                    circle(d, x, y, 10 + 6 * abs(np.sin(u * 10)), WHITE)
        label(d, 245, 1007, "セブン", 47, CORAL)
        label(d, 532, 1007, "ファミマ", 47, MINT)
        label(d, 837, 1007, "混色＝同点", 40)
        return im
    im = blank()
    d = ImageDraw.Draw(im)
    if j < 3:
        n = [round(u * 15), 15 + round(u * 32), round(u * 47)][j]
        label(d, 530, 48, f"{8 + n // 6:02}:{n % 6 * 10:02}", 60)
        for i, st in enumerate(stations):
            x, y = 19 + 524 * (i % 2), 100 + 322 * (i // 2)
            if j < 2:
                im.paste(tiles(st)[n], (x, y))
            else:
                xy, lit = dots("ueno" if i == 4 else st)
                for on, c in [(False, "#61616d"), (True, MINT)]:
                    a = xy[lit[:, n] == on] + [x, y]
                    for dx in range(3):
                        d.point((a + [dx, 0]).flatten().tolist(), c)
            label(d, x + 90, y + 42, st, 45)
    else:
        for i, st in enumerate(stations):
            v = round(data("ueno" if i == 4 else st)[3]["winter_sun_h_pointcloud"] * 60)
            y = 109 + 145 * i
            q = round(v * t) if j == 3 else v
            label(d, 121, y, st, 53)
            d.rounded_rectangle((211, y - 24, 793, y + 24), 18, "#464650")
            d.rounded_rectangle(
                (211, y - 24, 217 + q * 1.2, y + 24), 18, MINT if i == 4 else ICE
            )
            label(d, 909, y, f"{q}分", 52)
        label(
            d,
            522,
            972,
            ["日なたの累計", "上野が最長", "480分 − 460分 ＝ 20分"][j - 3],
            63,
            MINT,
        )
    return im
