"""1月1日 初日の出を、負ける岬・1分間の人数・昇っていない太陽から問う。"""

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from thumbnail_v5 import (
    ROOT,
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

EPISODE = ROOT / "projects/2026/12/15/first-sunrise"
sun = module(EPISODE / "body/common.py")
NOSAPPU = (43.3853, 145.8169)
MINUTE = 6 * 60 + 50  # 本編 4 章の「6 時 50 分からの 1 分間」


def archive():
    im = paper("東の岬が", "")
    text(im, 215, 125, "なぜ負ける", 106, RED, vertical=True)
    # 2 倍で描いて縮める。線は 10 分おきで、どの線も同じ太さ (答えの場所を目立たせない)。
    m = sun.SunMap(39.3, 140.0, 86, 660, 560)
    fig = Image.new("RGB", (sun.W, sun.H), "#5d6e69")
    fig.paste("#f4ecd6", (0, 0), m.land)
    d = ImageDraw.Draw(fig)
    for t in range(5 * 60 + 50, 7 * 60 + 51, 10):
        d.line(m.line(t, np.linspace(30, 48, 90)), fill=RED, width=8, joint="curve")
    scale = 627 / sun.H
    fig = fig.resize((round(sun.W * scale), 627), LANCZOS).crop((0, 0, 774, 627))
    x, y = (float(v) * scale for v in m.xy(*NOSAPPU))
    d = ImageDraw.Draw(fig)
    d.ellipse((x - 19, y - 19, x + 19, y + 19), fill="white")
    d.ellipse((x - 13, y - 13, x + 13, y + 13), fill=INK)
    d.rectangle((x - 108, y + 30, x + 108, y + 92), fill=INK)
    text(fig, x - 96, y + 38, "納沙布岬", 48, "white", SANS)
    im.paste(fig, (458, 46))
    d = ImageDraw.Draw(im)
    d.rectangle((458, 46, 1231, 672), outline=INK, width=2)
    d.rectangle((458, 46, 750, 103), fill=INK)
    text(im, 474, 57, "元日の日の出の線", 32, "white", SANS)
    return im


def minute_mask():
    """6 時 50 分台に日の出を迎える区画。"""
    m = sun.mesh()
    rise = sun.sunrise(m["lat"], m["lon"])
    return (rise >= MINUTE) & (rise < MINUTE + 1)


def observation():
    people, hit = sun.mesh(), minute_mask()
    k = 1050
    m = sun.SunMap(35.72, 139.72, k, 1290, 560)
    im = Image.new("RGB", (sun.W, sun.H), "#0e1013")
    im.paste("#2b2a2d", (0, 0), m.land)
    x, y = m.xy(people["lat"], people["lon"])
    light = np.clip(np.log10(1 + people["pop"]) / 4.2, 0.12, 1) ** 1.3
    half = k / 120 / 2  # 1 km の区画の半分
    d = ImageDraw.Draw(im)
    red = Image.new("L", im.size, 0)
    r = ImageDraw.Draw(red)
    seen = (x > -9) & (x < sun.W + 9) & (y > -9) & (y < sun.H + 9)
    for a, b, v, h in zip(x[seen], y[seen], light[seen], hit[seen]):
        box = (a - half - 1, b - half - 1, a + half + 1, b + half + 1)
        if h:
            r.rectangle(box, fill=int(90 + 165 * v))
        else:
            d.rectangle(box, fill=tuple(int(43 + c * v) for c in (150, 146, 140)))
    im.paste("#ff4a32", (0, 0), red.filter(ImageFilter.GaussianBlur(9)).point(lambda v: v // 2))
    im.paste("#ff4a32", (0, 0), red)
    im = fade(im.resize((1280, 720), LANCZOS))
    text(im, 51, 49, "地理異変探索室　／　元日の東京", 30, "white", SANS)
    text(im, 43, 149, "初日の出を", 104, "white")
    text(im, 39, 277, "１分", 150, "#ff6452")
    text(im, 345, 314, "で", 100, "white")
    text(im, 42, 451, "何人が見る？", 100, "white")
    stamp(im, centre=(101, 633), size=95, color=(243, 63, 47))
    return im


def mystery(scale=0.68):
    photo = Image.open(sun.CACHE / "photos/hatsuhi.jpg").convert("RGB")
    # 水平線の太陽 (1020, 915) を、見出しの下の広い所に置く。鳥居の下の段としめ縄を残す。
    # この写真の太陽は水平線から少し離れている。「この太陽」と指さず、初日の出一般の問いにする。
    x0, y0 = 1020 - 640 / scale, 915 - 610 / scale
    x0 = min(max(x0, 0), photo.width - 1280 / scale)
    photo = photo.transform(
        (1280, 720),
        Image.Transform.AFFINE,
        (1 / scale, 0, x0, 0, 1 / scale, y0),
        Image.Resampling.BICUBIC,
    )
    # 朝焼けの黄土色を、本編の太陽の色 (朱) に寄せる。空の青と影は変わらない。
    a = np.asarray(photo, "f4")
    warm = np.clip(a[..., 0] - a[..., 2], 0, None)
    a = a + warm[..., None] * np.array([0.05, -0.30, 0.04], "f4")
    photo = Image.fromarray(np.clip(a * 1.12, 0, 255).astype("uint8"))
    im = bright(photo, "元日の太陽")
    text(im, 38, 117, "初日の出は", 86, INK, SANS)
    text(im, 470, 117, "まだ", 86, INK, SANS)
    text(im, 644, 104, "昇ってない？", 104, RED, SANS)
    return im


def render(root):
    save_set(
        root / "2026-12-31-first-sunrise/thumbnails/v5",
        (archive(), observation(), mystery()),
    )


if __name__ == "__main__":
    render(ROOT / "projects/_release/2026-12")
