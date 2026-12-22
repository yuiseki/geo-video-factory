"""サムネイルの候補 6 案 (1280x720) と縮小の一覧を thumbnails/candidates/ に書く。

地形の画は flyover/assets/{wall,climb}.mp4 (先に flyover/render.sh)、断面は profile.parquet、差の棒は official/results.json。
共通の部品は scripts/thumbnail_v5.py。
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pyarrow.parquet as pq
from PIL import Image, ImageDraw, ImageEnhance

PROJ = Path(__file__).resolve().parents[1]
REPO = next(p for p in PROJ.parents if (p / "AGENTS.md").exists())
sys.path.insert(0, str(REPO / "scripts"))
from thumbnail_v5 import INK, RED, SANS, bright, fade, paper, stamp, text  # noqa: E402

CACHE = REPO / "tmp/.cache/hakone-ekiden-terrain"
RUNNER = REPO / "tmp/.cache/hakone-ekiden-terrain/img/runner.png"
OUT = PROJ / "thumbnails/candidates"
HOT, COOL = "#ff5a45", "#57c3e6"


def plate(name, sec, box=None):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(sec), "-i", str(PROJ / f"flyover/assets/{name}.mp4"), "-frames:v", "1",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], check=True, capture_output=True).stdout
    im = Image.frombytes("RGB", (1920, 1080), raw).crop(box or (0, 0, 1848, 1040))
    return ImageEnhance.Brightness(im.resize((1280, 720), Image.LANCZOS)).enhance(1.25)


def profile_art(w, h, bg, land, hot, ymax=950):
    """往路の断面。横は距離、縦は標高。5 区だけ色を変える。"""
    t = pq.read_table(CACHE / "profile.parquet").to_pydict()
    s, z, leg = (np.array(t[k]) for k in ("cum_m", "z", "leg"))
    k = 2
    im = Image.new("RGB", (w * k, h * k), bg)
    d = ImageDraw.Draw(im)
    base = h * k * 0.93
    pt = [(a / s[-1] * w * k, base - max(b, 6) / ymax * h * k * 0.88) for a, b in zip(s, z)]
    five = leg == 5
    i5 = int(np.argmax(five))
    d.polygon([(0, h * k), *pt[: i5 + 1], (pt[i5][0], h * k)], fill=land)
    d.polygon([(pt[i5][0], h * k), *pt[i5:], (w * k, h * k)], fill=hot)
    return im.resize((w, h), Image.LANCZOS)


def runner(h, flip=False):
    im = Image.open(RUNNER).convert("RGBA")
    im = im.crop(im.getbbox())
    im = im.resize((im.width * h // im.height, h), Image.LANCZOS)
    return im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im


def a():
    im = paper("五区だけが", "おかしい")
    art = profile_art(774, 627, "#d9dcd4", "#4d544c", RED)
    im.paste(art, (458, 46))
    d = ImageDraw.Draw(im)
    d.rectangle((458, 46, 1232, 673), outline=INK, width=3)
    d.rectangle((458, 46, 980, 118), fill=INK)
    text(im, 482, 60, "箱根駅伝　往路の高低差", 44, "white", SANS)
    return im


def b():
    im = fade(plate("wall", 6))
    text(im, 48, 44, "地理異変探索室　／　箱根の山", 34, "white", SANS)
    text(im, 44, 150, "この山道が", 104, "white")
    text(im, 44, 282, "勝負を", 124, HOT)
    text(im, 44, 432, "変える？", 124, "white")
    stamp(im, centre=(98, 632), size=100)
    return im


def c():
    im = bright(plate("climb", 27), "箱根駅伝")
    text(im, 36, 104, "山の5区は", 98, font=SANS)
    text(im, 536, 98, "平地の何km？", 108, RED, SANS)
    return im


def d():
    r = json.loads((CACHE / "official/results.json").read_text())
    gap = [np.mean([sorted(r[f"{n}-{s}"])[9] - sorted(r[f"{n}-{s}"])[0] for n in range(93, 103)]) for s in range(1, 11)]
    im = Image.new("RGB", (1280, 720), "#16161d")
    dr = ImageDraw.Draw(im)
    for i, g in enumerate(gap):
        x = 40 + i * 121
        y = 640 - g / max(gap) * 545
        dr.rectangle((x, y, x + 100, 640), fill=HOT if i == 4 else "#6d6f78")
        text(im, x + 50 - len(str(i + 1)) * 17, 652, str(i + 1), 56, "white", SANS)
    dr.rectangle((0, 0, 505, 330), fill="#16161d")
    text(im, 44, 36, "箱根駅伝　10区間", 42, "white", SANS)
    text(im, 40, 104, "なぜ5区だけ", 82, HOT, SANS)
    text(im, 40, 210, "飛び抜ける", 86, "white", SANS)
    text(im, 660, 60, "この棒は何？", 88, "white", SANS)
    return im


def e():
    im = Image.new("RGB", (1280, 720), "#16161d")
    base = plate("climb", 38)
    left = Image.blend(base, Image.new("RGB", base.size, "#b52219"), 0.55)
    right = Image.blend(base.transpose(Image.FLIP_LEFT_RIGHT), Image.new("RGB", base.size, "#1f7f9f"), 0.55)
    m = Image.new("L", (1280, 720), 0)
    ImageDraw.Draw(m).polygon([(0, 0), (720, 0), (560, 720), (0, 720)], fill=255)
    im = Image.composite(left, right, m)
    dr = ImageDraw.Draw(im)
    dr.line([(720, 0), (560, 720)], fill="white", width=12)
    text(im, 60, 60, "登る5区", 128, "white", SANS)
    text(im, 740, 60, "下る6区", 128, "white", SANS)
    ru, rd = runner(330), runner(330, True)
    im.paste(ru, (190, 215), ru)
    im.paste(rd, (880, 215), rd)
    dr.rectangle((0, 566, 1280, 720), fill="#fbfaf4")
    text(im, 150, 586, "本当に速いのはどっち？", 88, RED, SANS)
    return im


def f():
    im = Image.new("RGB", (1280, 720), "#eef1ee")
    dr = ImageDraw.Draw(im)
    x0, x1, y0 = -20, 1300, 662
    y1 = y0 - (x1 - x0) * 0.102         # 5 区の 200 m の窓で最も急な所 (10.2%) の本当の角度
    dr.polygon([(x0, y0), (x1, y1), (x1, 720), (x0, 720)], fill="#3b3f42")
    dr.line([(x0, y0), (x1, y1)], fill=RED, width=14)
    r = runner(330)
    im.paste(r, (900, int(y0 - 1060 * 0.102) - 318), r)
    stamp(im, centre=(75, 60), size=72)
    text(im, 133, 42, "地理異変探索室　／　箱根駅伝", 36, font=SANS)
    text(im, 44, 122, "これが5区の", 112, font=SANS)
    text(im, 44, 262, "本当の坂？", 142, RED, SANS)
    return im


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    names = dict(A=("A-only-leg5", a), B=("B-mountain-decides", b), C=("C-flat-km", c), D=("D-one-bar", d), E=("E-up-or-down", e), F=("F-true-slope", f))
    pick = sys.argv[1:] or list(names)
    for k in pick:
        names[k][1]().save(OUT / f"{names[k][0]}.jpg", quality=94, subsampling=0)
    sheet = Image.new("RGB", (1152, 432))
    for i, (n, _) in enumerate(names.values()):
        if (OUT / f"{n}.jpg").exists():
            sheet.paste(Image.open(OUT / f"{n}.jpg").resize((384, 216), Image.LANCZOS), (i % 3 * 384, i // 3 * 216))
    sheet.save(OUT / "_small.png")


if __name__ == "__main__":
    main()
