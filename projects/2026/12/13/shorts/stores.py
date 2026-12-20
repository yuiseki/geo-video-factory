from people import place
from design import BG, MINT, WHITE, CORAL, ICE, blank, circle, label, ease
from aerial import K, background
from PIL import ImageDraw, ImageEnhance
import csv
import math
import numpy as np
from functools import lru_cache

rows = list(csv.DictReader((K / "results/walk5_cells.csv").open()))
assert len(rows) == 8210
cells = np.array(
    [
        [
            (float(r["lon"]) - 139.74) * 2350,
            (35.69 - float(r["lat"])) * 2880,
            int(r["n"]),
        ]
        for r in rows
    ]
)
assert cells[:, 2].max() == 35


def tower(d, x, y, h, c):
    d.rectangle((x - 3, y - h, x + 3, y), c)
    d.line((x - 3, y - h, x + 3, y - h), WHITE if h >= 254 else c, width=2)


@lru_cache(4)
def city(n):
    im = blank()
    d = ImageDraw.Draw(im)
    a = (n - 35) * 0.006
    x, y, z = cells.T
    q = 540 + x * math.cos(a) - y * math.sin(a)
    r = 690 + 0.69 * (x * math.sin(a) + y * math.cos(a))
    growth = ease(n / 26)
    for i in r.argsort():
        h = int(z[i] * 9 * growth)
        color = ("#39464b", "#4c8995", "#74d1ca", "#64efc4", "#fcaa97", "#ff715f")[
            int(np.searchsorted([0, 3, 7, 14, 24], z[i]))
        ]
        tower(d, int(q[i]), int(r[i]), h + 1, color)
    return im


def cityscene(k, u):
    if k == "chain":
        im = blank()
        d = ImageDraw.Draw(im)
        for idx in range(35):
            x = 157 + 122 * (idx % 7)
            y = 228 + 128 * (idx // 7)
            c = MINT if idx < round(23 * ease(u * 1.4)) else "#73727a"
            d.rounded_rectangle((x - 49, y - 39, x + 48, y + 45), 10, fill=c)
            d.rectangle((x - 36, y - 6, x + 34, y + 35), BG)
            d.line((x - 48, y - 18, x + 46, y - 18), WHITE, 6)
        label(d, 512, 927, f"{round(23 * ease(u * 1.4))} / 35 店", 88, MINT)
        return im
    n = {
        "rise": round(30 * u),
        "spin": 30 + round(u * 40),
        "kabuki": 70,
        "north": 70,
        "top": 70,
        "search": 0,
    }[k]
    im = city(n).copy()
    d = ImageDraw.Draw(im)
    if k in ("rise", "spin", "search"):
        label(d, 522, 101, "東京23区 ｜ 8,210地点", 55)
        if k == "search":
            y = round(408 + 550 * ease(u))
            d.line((64, y, 1010, y), MINT, 6)
            label(d, 518, 235, "最寄りの店舗を検索", 50, MINT)
        else:
            label(d, 520, 218, "徒歩５分圏の店舗数", 46, MINT)
    else:
        a = 0.21

        def spot(v):
            x, y, h = cells[cells[:, 2] == v][0]
            return 540 + x * math.cos(a) - y * math.sin(a), 690 + 0.69 * (
                x * math.sin(a) + y * math.cos(a)
            ) - h * 9

        x, y = spot(34)
        X, Y = spot(35)
        if k == "north":
            q = ease(1.35 * u)
            d.line((x, y, x + q * (X - x), y + q * (Y - y)), WHITE, 6)
            label(d, 521, 133, "北へ、約４km", 69)
            circle(d, x + q * (X - x), y + q * (Y - y), 12, MINT)
        else:
            is_top = k == "top"
            if is_top:
                x, y = X, Y
            d.line((x, y, 525, 230), WHITE, 4)
            circle(d, x, y, 15 + 4 * math.sin(u * 14), MINT)
            label(d, 525, 95, "東池袋一丁目" if is_top else "歌舞伎町二丁目", 64)
            label(d, 525, 194, "35 店" if is_top else "34 店", 77, MINT)
    return im


def street(k, u):
    im = blank()
    d = ImageDraw.Draw(im)
    if k == "count":
        n = round(56 * ease(u * 1.35))
        for i in range(n):
            x, y = 130 + (i % 8) * 113, 255 + (i // 8) * 92
            d.line((x - 20, y, x + 20, y), WHITE, 4)
            circle(d, x - 20, y, 15, MINT)
            circle(d, x + 20, y, 15, CORAL)
        label(d, 520, 102, "30m以内の組", 58)
        label(d, 520, 932, f"{n} 組", 97)
        return im
    if k == "locate":
        im = background("pair")[0].copy()
        d = ImageDraw.Draw(im)
        r = 200 - 104 * ease(u)
        d.ellipse((540 - r, 540 - r, 540 + r, 540 + r), outline=MINT, width=8)
        label(d, 515, 268, "旗の台二丁目", 68)
        label(d, 515, 915, "店舗位置データより", 38)
        return im
    d.rectangle((0, 405, 1080, 991), "#424147")
    for i in range(7):
        d.rectangle((522, 443 + i * 79, 559, 477 + i * 79), WHITE)
    for j, c in enumerate([MINT, CORAL]):
        x = 209 + 657 * j
        d.rectangle((x - 161, 313, x + 161, 620), "#dedde0")
        d.rectangle((x - 131, 409, x + 131, 611), "#42737a")
        d.line((x, 409, x, 614), WHITE, 7)
        d.rectangle((x - 178, 292, x + 178, 390), c)
        label(
            d,
            x,
            338,
            ("ファミマ", "セブン")[j] if k in ("pair", "meet") else "コンビニ",
            51,
            BG,
            320,
            0,
        )
        if j == 0 or k != "chat":
            place(
                im,
                ["smartphone_woman", "walking"][j],
                210 + 655 * j + (1 - 2 * j) * (185 * ease(u) if k == "meet" else 0),
                846,
                410,
                j == 0,
            )
    if k == "pair":
        length = 595 * ease(u * 1.65)
        d.line((245, 915, 245 + length, 915), WHITE, 7)
        label(d, 532, 915, "約11 m", 68)
    label(
        d,
        524,
        151,
        {
            "chat": "待ち合わせまで１分",
            "lost": "「どこにいるの？」",
            "pair": "道を挟んで２店舗",
            "meet": "「あ、見つけた！」",
        }[k],
        60,
    )
    label(d, 525, 1030, "待ち合わせはフィクション・模式図", 31)
    return im


def walk(k, u):
    if k == "milk":
        im = blank()
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((210, 96, 834, 952), 35, fill="#354647")
        for i in range(3):
            d.rectangle((221, 336 + 284 * i, 821, 349 + 284 * i), ICE)
        for y in [215, 496]:
            for x in [331, 502, 672]:
                d.rounded_rectangle(
                    (x - 43, y - 50, x + 43, y + 120), 18, fill="#81ab9f"
                )
                d.rectangle((x - 35, y - 78, x + 35, y - 44), WHITE)
        d.rectangle((429, 674, 623, 901), WHITE)
        d.polygon([(429, 674), (485, 631), (588, 631), (623, 674)], ICE)
        label(d, 526, 779, "牛乳", 67, BG, 170, 0)
        if u > 0.22:
            d.rectangle((408, 623, 648, 901), "#354647")
            label(d, 520, 769, "空っぽ", 68, CORAL)
        place(im, "pajama_boy", 172, 940, 495)
        return im
    key = "noge" if k == "noge" else "nerima"
    img, pts = background(key)
    im = ImageEnhance.Brightness(img).enhance(0.68)
    d = ImageDraw.Draw(im)
    (x, y), (a, b) = pts
    q = 0 if k == "nerima" else (1 - ease(u * 1.3) if k == "back" else ease(u * 1.38))
    d.line((x, y, a, b), BG, 14)
    if k == "back":
        d.line((x, y, a, b), CORAL, 10)
    d.line((x, y, x + (a - x) * q, y + (b - y) * q), MINT, 9)
    for px, py, c in [(x, y, WHITE), (a, b, CORAL)]:
        circle(d, px, py, 17, c)
    circle(d, x + (a - x) * q, y + (b - y) * q, 12, MINT)
    label(d, x, y - 68, "出発点", 44)
    label(d, a, b + 62, "店", 44)
    val = 696 if k == "noge" else 723
    if k == "nerima":
        label(d, 528, 182, "練馬区・大泉学園町", 57)
    else:
        label(
            d,
            510,
            393 if k == "noge" else 186,
            f"{round(val * (2 - q if k == 'back' else q)):,} m",
            92,
        )
    if k in ("measure", "back"):
        place(
            im,
            "tired_walking_woman" if k == "back" else "walking",
            830 - 580 * u,
            1050,
            299,
        )
    return im


def scene(k, f):
    u = f / 149
    if k in ["rise", "spin", "kabuki", "north", "top", "chain", "search"]:
        return cityscene(k, u)
    if k in ["chat", "lost", "pair", "meet", "count", "locate"]:
        return street(k, u)
    return walk(k, u)
