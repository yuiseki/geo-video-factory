import sys
from pathlib import Path
from io import BytesIO
import json
import subprocess
import os
from functools import lru_cache

import requests
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.io import wavfile

os.chdir(Path(__file__).parent)
out = Path("out")
out.mkdir(exist_ok=True)
rate = 24000
lines = [
    (0, "東京の建物、全部積んだら、月まで届く？", "東京の建物を積んだら|月まで届く？"),
    (
        3.5,
        "東京二十三区、高さのわかる、およそ百八十七万棟。",
        "東京23区で高さがわかる|約187万棟を積みます",
    ),
    (8, "富士山を超えて、", "富士山を超えて…"),
    (10, "およそ一万一千棟で、もう宇宙です。", "約１万１千棟で|もう宇宙！"),
    (
        13.6,
        "四万三千棟ほどで、宇宙ステーションの高さに。",
        "約４万３千棟で|宇宙ステーションの高さ",
    ),
    (17.5, "まだ、全体の、たった二パーセント。", "ここまでで|まだ約２％"),
    (20.5, "全部積むと、一万七千百三十七キロ。", "全部で|17,137 km"),
    (24.1, "地球の直径を超えました。", "地球の直径を超えた！"),
    (26.6, "でも、月までは、その二十二倍です。", "月までの距離は|この塔の約22倍！"),
]


def mp3(path, samples, normalize=False):
    filters = ["-af", "loudnorm=I=-16:TP=-1.5:LRA=7"] if normalize else []
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-v",
            "error",
            "-f",
            "s16le",
            "-ar",
            str(rate),
            "-ac",
            "1",
            "-i",
            "pipe:0",
            *filters,
            "-ar",
            "48000",
            "-c:a",
            "libmp3lame",
            "-b:a",
            "192k",
            path,
        ],
        input=samples.astype("<i2").tobytes(),
        check=True,
    )


def sound():
    mix = np.zeros(rate * 30)
    api = os.getenv("VOICEVOX_URL", "http://localhost:50021")
    for i, (start, text, _) in enumerate(lines):
        p = out / f"{i}.mp3"
        q = requests.post(
            api + "/audio_query", params=dict(speaker=2, text=text), timeout=30
        ).json()
        duration = (lines + [(30,)])[i + 1][0] - start - 0.08
        q.update(speedScale=1.11, prePhonemeLength=0.04, postPhonemeLength=0.07)
        for _ in range(4):
            r = requests.post(
                api + "/synthesis", params=dict(speaker=2), json=q, timeout=60
            )
            r.raise_for_status()
            sr, y = wavfile.read(BytesIO(r.content))
            assert sr == rate
            if len(y) / rate <= duration:
                break
            q["speedScale"] *= len(y) / rate / duration * 1.015
        assert len(y) / rate <= duration
        mp3(p, y)
        print(i, round(len(y) / rate, 2), round(q["speedScale"], 2))
        a = round(start * rate)
        mix[a : a + len(y)] = y / 32768
    for t, f in [(i * 0.32, 185 * 2 ** (i / 22)) for i in range(24)] + [
        (8.6, 440),
        (10.9, 554),
        (14.9, 659),
        (22.6, 880),
        (23, 1108),
        (27, 440),
        (27.2, 659),
    ]:
        x = np.arange(rate // 2) / rate
        a = round(t * rate)
        mix[a : a + len(x)] += (
            0.042 * np.sin(2 * np.pi * f * x) * np.exp(-10 * x) * np.minimum(1, x * 160)
        )
    mp3(out / "tower.mp3", mix * 29000 / max(abs(mix)), normalize=True)


if __name__ == "__main__":
    sound()

sys.path.insert(0, "../opening")
import compose as c  # noqa: E402

data = c.records.arrays()
idx = np.random.default_rng(1).permutation(len(data["h"]))
top = np.cumsum(data["h"][idx], dtype=float)
width = np.clip(np.sqrt(data["a"][idx]), 6, 40)
stats = json.loads(Path("../trial/records_summary_2025.json").read_text())
assert (
    len(top) == stats["records_with_height"]
    and round(top[-1] / 1000, 1) == stats["total_km"]
)
assert (
    np.searchsorted(top, 100000) + 1 == 10968
    and np.searchsorted(top, 400000) + 1 == 43344
)
bg = Image.new("RGB", (1080, 1920), "#16161d")
rng = np.random.default_rng(3)
for x, y in rng.integers([0, 0], [1080, 1920], (600, 2)):
    v = int(rng.integers(55, 190))
    ImageDraw.Draw(bg).ellipse((x, y, x + 2, y + 2), fill=(v, v, v))
city = c.building_views.city(
    data, 1080, 850, horizon=490, exag=9.0, cam_back_km=6.0, cam_up_km=2.0
)


def globe(name):
    tex = np.asarray(
        Image.open("../thumbnails/assets/" + name).convert("RGB"), dtype=float
    )
    img = np.zeros((600, 600, 3), dtype=float)
    c.Opening.sphere(None, img, tex, 300, 300, 297, 137, 24)
    p = Image.fromarray(img.astype("uint8"))
    mask = Image.new("L", p.size)
    ImageDraw.Draw(mask).ellipse((3, 3, 596, 596), fill=255)
    p.putalpha(mask)
    return p


earth = globe("earth_bluemarble_4096.jpg")
moon = globe("moon_lroc_color_1k.jpg")


@lru_cache(None)
def face(size):
    return ImageFont.truetype(c.FONT, size)


red = "#ff8271"
mint = "#82efd4"


def frame(i):
    t = i / 30
    im = bg.copy()
    d = ImageDraw.Draw(im)

    def text(y, msg, size, color="white", x=520):
        f = face(size)
        assert d.textlength(msg, font=f) < 1030, msg
        d.text(
            (x, y),
            msg,
            font=f,
            fill=color,
            anchor="mm",
            stroke_width=3,
            stroke_fill="#16161d",
        )

    def ball(obj, x, y, r):
        size = max(2, round(2 * r))
        a = obj.resize((size, size), Image.Resampling.BILINEAR)
        im.paste(a, (round(x - r), round(y - r)), a)

    target = np.exp(
        np.interp(
            t,
            [0, 3.5, 6, 8.6, 11, 13.5, 15, 17.5, 20.5, 22.7],
            [
                *np.log(
                    [
                        top[0],
                        top[10],
                        top[85],
                        3776,
                        100000,
                        100000,
                        400000,
                        400000,
                        400000,
                        top[-1],
                    ]
                )
            ],
        )
    )
    n = min(len(top), np.searchsorted(top, target) + 1)
    h = top[n - 1]
    if t < 20.5:
        if t < 8:
            offset = int(750 * c.ease((t - 5) / 3))
            if offset < 710:
                strip = city.crop((0, 0, 1080, 710 - offset))
                im.paste(strip, (0, 650 + offset), strip)
        scale = min(6, 850 / max(120, target))
        y = 1360
        x = 445
        if 350 < y - 3776 * scale < 1340:
            base = y - 3776 * scale
            d.polygon([(0, y), (670, base), (748, base), (1080, y)], fill="#716b83")
            d.polygon(
                [
                    (510, base + 0.24 * (y - base)),
                    (670, base),
                    (748, base),
                    (828, base + 0.24 * (y - base)),
                    (724, base + 0.15 * (y - base)),
                    (655, base + 0.26 * (y - base)),
                    (620, base + 0.19 * (y - base)),
                ],
                fill="white",
            )
        if n < 520:
            for j in range(n):
                a = y - top[j] * scale
                b = y - (top[j - 1] if j else 0) * scale
                w = max(22, width[j] * scale)
                d.rectangle(
                    (x - w, a, x + w, b),
                    fill=red if j % 2 else "#e45f51",
                    outline="#361f25",
                )
                if b - a > 14:
                    for u in range(int(x - w + 5), int(x + w - 6), 13):
                        for v in range(int(a + 4), int(b - 6), 14):
                            d.rectangle((u, v, u + 6, v + 7), fill="#392e39")
        else:
            d.rectangle((x - 16, y - h * scale, x + 16, y), fill=red)
        d.line((90, y, 950, y), fill="white", width=3)
        for m, label in [(3776, "富士山"), (100000, "宇宙の入口"), (400000, "ISS")]:
            yy = y - m * scale
            if 410 < yy < 1250:
                d.line((120, yy, 920, yy), fill=mint, width=3)
                text(yy - 52, label, 46, mint, 735)
                text(yy + 47, f"{m:,} m", 40, "white", 735)
        if t < 3.5:
            ball(moon, 770, 555, 104)
        if 14.98 < t < 20.5:
            d.rectangle((617, 646, 853, 658), fill="white")
            for xx in (618, 670, 760, 812):
                d.rectangle(
                    (xx, 589, xx + 39, 716), fill="#5280ba", outline="white", width=2
                )
                for yy in range(600, 715, 12):
                    d.line((xx, yy, xx + 39, yy), fill="#16161d")
            d.rectangle((721, 600, 749, 687), fill="white")
    else:
        zoom = c.ease((t - 26.55) / 1.35)
        s = 0.030 * (1 - zoom) + 0.00251 * zoom
        r = 6371 * s
        x = 415
        y = 1180 + 180 * zoom
        ball(earth, x, y, r)
        tip = y - r - h / 1000 * s
        d.line((x, tip, x, y - r), fill=red, width=15)
        if t < 26.55:
            text(tip, "← 東京の塔", 45, red, 615)
            if t > 24:
                d.line((680, y - r, 680, y + r), fill=mint, width=4)
                for yy in (y - r, y + r):
                    d.line((660, yy, 700, yy), fill=mint, width=4)
                text(y - 33, "地球の直径", 38, mint, 830)
                text(y + 30, "12,742 km", 38, "white", 830)
        else:
            my = y - 384400 * s
            for v in range(int(tip - 15), max(350, int(my + 8)), -20):
                d.line((x, v, x, v - 6), fill="white", width=3)
            if my > 350:
                ball(moon, x, my, 1737 * s)
                text(my, "← 月", 42, "white", 555)
                text(820, "384,400 km", 52, mint, 685)
                text(1285, "← 東京の塔", 41, red, 600)
                text(1360, "← 地球", 41, "white", 555)
    text(130, f"東京23区   /   {n:,} 棟", 43, mint)
    text(265, (f"{h:,.0f} m" if h < 10000 else f"{h / 1000:,.0f} km"), 100, red)
    caption = [s for a, _, s in lines if a <= t][-1].split("|")
    for j, line in enumerate(caption):
        text(1510 + j * 96 - (len(caption) - 1) * 48, line, 72, mint if j else "white")
    text(1680, "国土交通省 PLATEAU（2025） / NASA Blue Marble・SVS", 29, "#c5c3ca")
    d.rectangle((0, 1750, 1080 * t / 30, 1756), fill=red)
    return im


def render():
    with subprocess.Popen(
        [
            "ffmpeg",
            "-y",
            "-loglevel",
            "error",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-s",
            "1080x1920",
            "-r",
            "30",
            "-i",
            "-",
            "-i",
            "out/tower.mp3",
            "-c:v",
            "libx264",
            "-threads",
            "3",
            "-preset",
            "veryfast",
            "-crf",
            "16",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "copy",
            "-movflags",
            "+faststart",
            "out/tower.mp4",
        ],
        stdin=subprocess.PIPE,
    ) as p:
        for i in range(900):
            p.stdin.write(frame(i).tobytes())
        p.stdin.close()
        assert p.wait() == 0


if __name__ == "__main__":
    render()
