from people import place
from design import BG, MINT, WHITE, CORAL, ICE, blank, circle, label, ease
import cv2
import math
import json
import csv
import numpy as np
from pathlib import Path
from PIL import Image, ImageDraw
from functools import lru_cache

S = Path("../tokyo-sky-view-factor")
DATA = S / "trial/out/open_sky"
cv2.setNumThreads(1)


@lru_cache(8)
def data(st):
    p = DATA / st
    z = np.load(p / "skylines.npz")
    best = json.loads((p / "picks.json").read_text())[0]
    return z["skyline"][0], z["sun_az"], z["sun_el"], best


assert [
    round(data(s)[3]["winter_sun_h_pointcloud"] * 60)
    for s in ["渋谷", "池袋", "原宿", "日暮里"]
] == [230, 370, 480, 480]
assert data("渋谷")[3]["gate_on_foot_m"] == 176


@lru_cache(2)
def capture(st):
    return cv2.VideoCapture(
        str(S / "scenes/sun3d" / f"{st}.mp4"),
        cv2.CAP_FFMPEG,
        [cv2.CAP_PROP_N_THREADS, 2],
    )


def video(st, t):
    return decoded(st, min(359, round(360 * t))).copy()


@lru_cache(8)
def decoded(st, n):
    cap = capture(st)
    current = int(cap.get(cv2.CAP_PROP_POS_FRAMES))
    if n < current or n - current > 12:
        cap.set(cv2.CAP_PROP_POS_FRAMES, n)
    else:
        for _ in range(n - current):
            cap.grab()
    ok, b = cap.read()
    assert ok
    return Image.fromarray(
        cv2.cvtColor(b[120:1020, 510:1410], cv2.COLOR_BGR2RGB)
    ).resize((1080, 1080), Image.Resampling.BILINEAR)


def clock(t):
    m = 480 + round(48 * t) * 10
    return f"{m // 60:02}:{m % 60:02}"


def shadow(k, u):
    if k in ("fast", "again", "noon"):
        t = {"fast": u, "again": u * 0.31, "noon": 0.47 + 0.06 * u}[k]
        im = video("渋谷", t)
        d = ImageDraw.Draw(im)
        label(d, 504, 119, "渋谷駅  " + clock(t), 76)
        if k == "noon":
            label(d, 520, 939, "正午の日なたは約１割", 56, MINT)
        return im
    im = blank()
    d = ImageDraw.Draw(im)
    a = 30.9 if k != "morning" else 30.9 - (30.9 - 8.1) * ease(u * 1.5)
    if k == "angle":
        a = 8.1 + 22.8 * ease(u * 1.3)
    length = 100 / math.tan(math.radians(a))
    scale = min(2.77, 671 / length)
    x, y = 287, 768
    h = 100 * scale
    d.rectangle((0, y, 1080, 1080), "#354941")
    d.rectangle((x, y, x + length * scale, y + 48), "#09090c")
    d.rectangle((x - 107, y - h, x, y), "#b2bebd")
    for j in range(1, 9):
        for b in range(3):
            wy = y - h * j / 9
            d.rectangle(
                (x - 95 + b * 32, wy, x - 75 + b * 32, wy + h * 0.05), "#3d565c"
            )
    sx, sy = 67, y - h - (x - 67) * math.tan(math.radians(a))
    d.line((sx, sy, x + length * scale, y), CORAL, 6)
    circle(d, sx, sy, 39, CORAL)
    label(
        d,
        525,
        107,
        {"angle": "朝８時 → 正午", "length": "南中時", "morning": "正午 → 朝８時"}[k],
        55,
    )
    label(d, 525, 247, f"{a:.1f}°", 98, CORAL)
    label(d, x - 45, y - h - 55, "100 m", 44)
    if k == "length":
        circle(d, x + length * scale * ease(u * 1.4), 860, 17, WHITE)
    d.line((x, 860, x + length * scale, 860), MINT, 6)
    for b in (x, x + length * scale):
        d.line((b, 846, b, 875), MINT, 6)
    label(
        d,
        520,
        939,
        "影  約" + str(round(length) if length < 690 else 700) + " m",
        66,
        MINT,
    )
    return im


def polar(d, st, x, y, r, u, mode):
    heights, az, el, info = data(st)
    circle(d, x, y, r + 5, WHITE)
    circle(d, x, y, r, "#54515b")

    def point(azim, elev):
        rad = r * math.cos(math.radians(elev))
        theta = math.radians(azim)
        return x + rad * math.sin(theta), y - rad * math.cos(theta)

    pts = [point(i, v) for i, v in enumerate(heights)]
    d.polygon(pts, MINT if mode == "mask" else "#6fbbe2")
    if mode == "mask":
        d.line([point(i, 0) for i in range(1, int(u * 359) + 2)], WHITE, 8)
    path = [point(a, b) for a, b in zip(az, el)]
    n = round(47 * u)
    if n:
        d.line(path[: n + 1], WHITE, 7)
    circle(d, *path[n], 20, BG)
    circle(d, *path[n], 15, CORAL)


def sky(k, u):
    im = blank()
    d = ImageDraw.Draw(im)
    if k in ("hara", "nip"):
        st = "原宿" if k == "hara" else "日暮里"
        polar(d, st, 520, 487, 370, u, k)
        val = round(data(st)[3]["svf_pointcloud"] * 100)
        label(d, 520, 964, f"{st}   {val}％", 75, MINT)
    else:
        for i, st in enumerate(("原宿", "日暮里")):
            polar(d, st, 327, 265 + 540 * i, 232, u, k)
            label(
                d, 790, 216 + i * 540, st if k in ("names", "mask") else "ＡＢ"[i], 68
            )
            label(
                d,
                790,
                321 + i * 540,
                {"arc": clock(u), "quiz": "？", "names": "８時間", "mask": "空の部分"}[
                    k
                ],
                51,
                MINT,
            )
    return im


@lru_cache(1)
def points():
    p = DATA / "渋谷"
    z = np.load(p / "sunlit.npz")
    rows = list(csv.DictReader(open(p / "eyes.csv")))
    return [(float(rows[i]["east"]), float(rows[i]["north"])) for i in z["rows"]], z[
        "lit"
    ]


def meeting(k, u):
    im = blank()
    d = ImageDraw.Draw(im)
    if k == "choice":
        for i, st in enumerate(["渋谷", "池袋"]):
            v = video(st, 0.31 + u * 0.32)
            im.paste(v.crop((0, 252, 1080, 781)), (0, i * 541))
            label(d, 255, 118 + 541 * i, st, 77)
            place(
                im, ["smartphone_woman", "smartphone_map"][i], 754, 501 + 541 * i, 420
            )
    elif k in ("eyes", "gate"):
        coords, lit = points()
        n = int(u * 47)
        b = data("渋谷")[3]

        def pos(x, y):
            return (510 + 1.52 * x, 527 - 1.52 * y)

        for (x, y), on in zip(coords, lit[:, n]):
            circle(d, *pos(x, y), 4, MINT if on else "#777583")
        if k == "gate":
            x, y = pos(b["east"], b["north"])
            d.line((x, y, x - 90, y - 129, 440, y - 129), CORAL, 6)
            circle(d, x, y, 34 + 8 * math.sin(12 * u), CORAL)
            circle(d, x, y, 13, WHITE)
            label(d, 530, 365, "最長地点", 57, CORAL)
        label(d, 524, 92, "渋谷駅前  " + clock(u), 60)
        label(d, 515, 981, "緑の点は日なたの歩道", 48, MINT)
    else:
        for i, st in enumerate(["渋谷", "池袋"]):
            if k != "diff" and st != ("渋谷" if k == "shibuya" else "池袋"):
                continue
            y = 262 + 475 * i if k == "diff" else 675
            if k != "diff":
                im.paste(video(st, u).crop((0, 206, 1080, 748)), (0, 0))
                place(
                    im,
                    "smartphone_woman" if i == 0 else "smartphone_map",
                    773,
                    530,
                    318,
                )
            val = round(data(st)[3]["winter_sun_h_pointcloud"] * 60)
            q = val if k == "diff" else round(ease(u * 1.46) * val)
            label(
                d,
                491,
                y,
                st + "  " + str(q // 60) + "時間" + str(q % 60).zfill(2) + "分",
                62,
            )
            d.rounded_rectangle((105, y + 91, 945, y + 163), 24, "#45434b")
            if q > 1:
                d.rectangle(
                    (105, y + 91, 105 + 840 * q / 480, y + 163), [CORAL, MINT][i]
                )
            label(d, 514, y + 222, "８時間のうちの累計", 35)
        if k == "diff":
            label(d, 520, 575, "差は140分", 83, ICE)
    return im


def scene(k, f):
    u = f / 149
    if k in ["fast", "noon", "angle", "length", "morning", "again"]:
        return shadow(k, u)
    if k in ["quiz", "arc", "names", "mask", "hara", "nip"]:
        return sky(k, u)
    return meeting(k, u)
