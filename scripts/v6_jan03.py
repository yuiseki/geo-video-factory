"""1月3日「新幹線の駅ができた街は、本当に大きくなった？」の v6 サムネイル。

v6 の決まり (絵を先に決め、画面いっぱいに 1 つだけ置く) は scripts/v6_dec28.py にある。
使い方: python3 scripts/v6_jan03.py   (先に制作フォルダの body/prepare.py を流しておく)
"""

import sys

import numpy as np
import thumbnail_v51 as v51
from PIL import Image, ImageFilter
from thumbnail_v5 import stamp
from v6_dec28 import sea, words

SLUG = "2027-01/2027-01-03-shinkansen-towns-growth"
BODY = v51.ROOT / "projects/2026/12/26/shinkansen-towns-growth/body"
DARK = (16, 20, 26)
UP, DOWN = (70, 200, 255), (255, 60, 40)


def common():
    sys.path.insert(0, str(BODY))
    import common as C

    return C


def done(im):
    return im.resize((1280, 720), Image.Resampling.LANCZOS)


def tint(im, low, high):
    """灰色にそろえた写真に、2 色の間の色を付ける。"""
    g = np.asarray(im.convert("L"), "f4")
    a, b = np.percentile(g, (2, 98))
    t = np.clip((g - a) / (b - a), 0, 1)[..., None]
    return Image.fromarray((np.array(low, "f4") * (1 - t) + np.array(high, "f4") * t).astype("uint8"))


def fields():
    """左は田んぼ、右は街。同じ場所の昔と今を、新幹線の線路で 1 枚につなぐ。"""
    C = common()
    y, x = C.D["spots"]["三河安城"][::-1]
    out = Image.new("RGB", (C.W, C.H))
    for i, (tag, low, high) in enumerate((("old", (20, 60, 20), (200, 220, 120)), ("now", (30, 34, 48), (235, 235, 240)))):
        c = C.cam(y, x, 34000, 480 + 960 * i, 470)
        p = tint(C.shot(f"anjo-{tag}", c, 1.0, False), low, high)
        for q in C.D["rail"]["near"]:
            C.Pen().line(C.on(c, q), 24).put(p, DARK)
            C.Pen().line(C.on(c, q), 13).put(p, (255, 255, 255))
        out.paste(p.crop((960 * i, 0, 960 + 960 * i, C.H)), (960 * i, 0))
    C.Pen().line([(960, 0), (960, 1080)], 14).put(out, (255, 255, 255))
    im = words(done(out), ("駅ができて", "white", 150), ("どうなった？", v51.YELLOW, 170), width=1060, y=350)
    stamp(im, centre=(1190, 90), size=125, color=(243, 63, 47))
    return im


def village():
    """新幹線が通る 1 つの村だけを光らせる。"""
    C = common()
    c = C.fit(139.99, 37.04, 140.27, 37.26, (820, 40, 1880, 1060))
    im = tint(C.shot("fukushima", c, 1.0, False), (10, 24, 30), (110, 140, 130))
    p = C.Pen()
    for r in C.D["muni"]["西郷村"]:
        p.poly(C.on(c, r))
    m = p.m.reduce(2)
    im.paste(tint(C.shot("fukushima", c, 1.0, False), (20, 110, 60), (210, 255, 170)), (0, 0), m)
    e = C.Pen()
    for r in C.D["muni"]["西郷村"]:
        e.line(C.on(c, r + [r[0]]), 12)
    e.put(im, (255, 255, 255))
    for w, col in ((34, DARK), (20, (255, 255, 255))):
        for q in C.D["rail"]["fukushima"]:
            C.Pen().line(C.on(c, q), w).put(im, col)
    x, y = C.pt(c, C.D["spots"]["新白河"][::-1])
    C.Pen().dot(x, y, 46).put(im, DARK)
    C.Pen().dot(x, y, 34).put(im, DOWN)
    im = words(done(im), ("日本で1つ", "white", 160), ("駅のある村", v51.YELLOW, 160), width=820, y=330)
    stamp(im, centre=(100, 90), size=125, color=(243, 63, 47))
    return im


def dots():
    """増えた街と減った街を、同じ大きさの 2 色の丸で置く。"""
    C = common()
    c = C.fit(129.4, 31.0, 142.0, 41.9, (620, 30, 1900, 1060))
    g = np.asarray(C.shot("japan", c, 1.0, False).convert("L"), "f4")
    land = Image.fromarray(((g > 30) * 255).astype("uint8")).filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.GaussianBlur(1.2))
    im = Image.composite(tint(C.shot("japan", c, 1.0, False), (40, 60, 60), (150, 170, 160)), sea((C.W, C.H)), land)
    C.spots(im, c, 1, lambda t: UP if C.UPS(t) else DOWN, r=20)
    im = words(done(im), ("増えた街は", "white", 150), ("どっち？", v51.YELLOW, 190), width=800, y=30)
    stamp(im, centre=(1190, 635), size=125, color=(243, 63, 47))
    return im


def render(root):
    out = root / SLUG / "thumbnails/v6"
    out.mkdir(parents=True, exist_ok=True)
    sheet = Image.new("RGB", (1152, 216))
    for i, (name, im) in enumerate((("1-fields", fields()), ("2-village", village()), ("3-dots", dots()))):
        im.save(out / f"{name}.jpg", quality=92, subsampling=0)
        sheet.paste(im.resize((384, 216), Image.Resampling.LANCZOS), (384 * i, 0))
    sheet.save(out / "preview.png")


if __name__ == "__main__":
    render(v51.ROOT / "projects/_release")
