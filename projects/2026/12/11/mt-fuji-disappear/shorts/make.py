from pathlib import Path
from io import BytesIO
import json
import subprocess
import os
from functools import lru_cache
import cv2
import requests
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.io import wavfile

os.chdir(Path(__file__).parent)
out = Path("out")
out.mkdir(exist_ok=True)
rate = 24000
lines = [
    (
        0,
        "富士山が見えるまで、ビルを消してみます。",
        "富士山が見えるまで|ビルを消してみた",
    ),
    (3.4, "ここは、東京、にっぽりの富士見坂。", "東京・日暮里の|富士見坂"),
    (6.5, "まずは、正面の一棟。", "まずは正面の１棟"),
    (9, "あれ？　後ろにもビルが。", "あれ？ 後ろにもビルが"),
    (11.6, "五棟消すと、白い山頂が見えてきました。", "５棟消すと…|白い山頂が見えた！"),
    (
        15.6,
        "では、裾野まで見えるように、一気に消します。",
        "裾野まで見えるように|一気に消します",
    ),
    (20, "富士山って、こんなに大きかったんですね。", "富士山って|こんなに大きかった！"),
    (24, "最初の景色と、比べてみましょう。", "最初の景色と|比べてみましょう"),
    (27, "消した建物は、八十二棟です。", "消した建物は 82 棟"),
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
            api + "/audio_query", params=dict(speaker=52, text=text), timeout=30
        ).json()
        duration = (lines + [(30,)])[i + 1][0] - start - 0.08
        q.update(speedScale=1.11, prePhonemeLength=0.04, postPhonemeLength=0.07)
        for _ in range(4):
            r = requests.post(
                api + "/synthesis", params=dict(speaker=52), json=q, timeout=60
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
    for t, f in (
        [(7.5, 392), (11.8, 494), (12.5, 587), (13.2, 784), (14, 988)]
        + [(16.6 + i * 0.17, 392 * 2 ** (i / 12)) for i in range(18)]
        + [(19.8, 784), (20, 988), (20.2, 1175), (27, 587), (27.2, 880)]
    ):
        x = np.arange(rate // 2) / rate
        a = round(t * rate)
        mix[a : a + len(x)] += (
            0.042 * np.sin(2 * np.pi * f * x) * np.exp(-10 * x) * np.minimum(1, x * 160)
        )
    mp3(out / "fujimizaka.mp3", mix * 29000 / max(abs(mix)), normalize=True)


if __name__ == "__main__":
    sound()

cv2.setNumThreads(1)
ends = [
    b["rise"][2][0]
    for b in json.load(open("../shots/ch01.json"))["plateauBuildings"]["focus"]
]
mint = "#70f5cb"


@lru_cache(None)
def font(size):
    return ImageFont.truetype(
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc", size
    )


@lru_cache(10)
def source(n):
    return cv2.imread(f"../out/ch01/frames/{n:05}.jpg")


def frame(i):
    t = i / 30
    n = round(
        np.interp(
            t,
            [0, 6.5, 7.8, 11, 14.2, 16, 19.8, 24, 24.04, 26.95, 27, 30],
            [1670, 1870, 1920, 2020, 2238, 2250, 2405, 2405, 1700, 1700, 2405, 2405],
        )
    )
    if 1801 <= n < 1916:
        n = 1800 if t < 7.5 else 1916
    count = sum(n >= round(v * 30) for v in ends)
    im = Image.new("RGB", (1080, 1920), "#16161d")
    d = ImageDraw.Draw(im)

    def label(y, s, size, c="white", x=520):
        f = font(size)
        assert d.textlength(s, font=f) < 1040, s
        d.text((x, y), s, font=f, fill=c, anchor="mm")

    label(126, "東京  ／  日暮里富士見坂", 42, mint)
    label(
        244,
        "富士山を隠すビルは？"
        if t < 7.5
        else ("消去前" if count == 0 and t >= 24 else f"{count} 棟を消去"),
        86,
    )
    w = int(np.interp(t, [0, 5, 11, 15, 20, 30], [834, 696, 696, 750, 834, 834]))
    h = int(w * 0.96)
    patch = source(n)[550 - h // 2 : 550 + h // 2, 960 - w // 2 : 960 + w // 2]
    im.paste(
        Image.fromarray(
            cv2.cvtColor(cv2.resize(patch, (1080, 1040)), cv2.COLOR_BGR2RGB)
        ),
        (0, 360),
    )
    d.rectangle((0, 360, 360, 428), fill="#16161d")
    label(390, "3D シミュレーション", 32, mint, 180)
    if 4 < t < 7.5:
        x = 540
        y = 550 + round(10 * np.sin(6 * t))
        d.polygon(
            [(x - 34, y), (x + 34, y), (x, y + 40)],
            fill=mint,
            outline="#16161d",
            width=4,
        )
    caption = [s for a, _, s in lines if a <= t][-1].split("|")
    for j, s in enumerate(caption):
        label(
            1510 + 94 * j - (len(caption) - 1) * 47,
            s,
            76,
            mint if j or t >= 27 else "white",
        )
    label(
        1670,
        "地理院タイル加工  /  国土交通省 PLATEAU  /  © OpenStreetMap contributors",
        24,
        "#cccbd1",
    )
    d.rectangle((0, 1394, 1080 * t / 30, 1400), fill=mint)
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
            "out/fujimizaka.mp3",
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
            "out/fujimizaka.mp4",
        ],
        stdin=subprocess.PIPE,
    ) as p:
        for i in range(900):
            p.stdin.write(frame(i).tobytes())
        p.stdin.close()
        assert p.wait() == 0


if __name__ == "__main__":
    render()
