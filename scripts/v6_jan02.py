"""1月2日「四国の海沿いの鉄道は、なぜ室戸岬の手前で両側とも止まった？」の v6 サムネイル。

v6 の決まり (絵を先に決め、画面いっぱいに 1 つだけ置く) は scripts/v6_dec28.py にある。
使い方: python3 scripts/v6_jan02.py   (先に制作フォルダの body/prepare.py を流しておく)
"""

import sys

import numpy as np
import thumbnail_v51 as v51
from PIL import Image, ImageFilter
from thumbnail_v5 import stamp
from v6_dec28 import DEEP, sea, words

SLUG = "2027-01/2027-01-02-muroto-missing-railway"
BODY = v51.ROOT / "projects/2026/12/26/muroto-missing-railway/body"
LINE = (255, 255, 255)
GAP = (255, 40, 24)


def common():
    sys.path.insert(0, str(BODY))
    import common as C

    return C


def land(C, name, c, over=None):
    """灰色の陰影を、山の緑に塗り、海を深い青にする。"""
    im = C.shot(name, c, 1.0, False)
    if over:
        im = C.over(im, over, c)
    g = np.asarray(im.convert("L"), "f4")
    t = np.clip((g - 34) / 120, 0, 1)[..., None]
    col = np.array([24, 74, 52.0]) * (1 - t) + np.array([196, 226, 150.0]) * t
    m = Image.fromarray(((g > 30) * 255).astype("uint8")).filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.GaussianBlur(1.2))
    return Image.composite(Image.fromarray(col.astype("uint8")), sea((C.W, C.H)), m)


def track(C, im, pts, w, col=LINE):
    """線路。太い線に、枕木のような切れ目を入れる。"""
    C.Pen().line(pts, w + 12).put(im, (16, 20, 26))
    C.Pen().line(pts, w).put(im, col)
    C.dots(im, pts, (16, 20, 26), w * 0.34, on=16, off=16)


def done(im):
    return im.resize((1280, 720), Image.Resampling.LANCZOS)


def cape():
    """岬の両側から来た線路が、途中でぷつりと止まっている。"""
    C = common()
    c = C.fit(133.86, 33.21, 134.42, 33.66, (640, 40, 1800, 1060))
    im = land(C, "shikoku", c, "cape")
    for q in (C.EAST, C.WEST):
        track(C, im, C.on(c, q), 26)
    for n in ("甲浦", "奈半利"):
        x, y = C.pt(c, C.station(n))
        C.Pen().line([(x - 44, y - 44), (x + 44, y + 44)], 34).line([(x - 44, y + 44), (x + 44, y - 44)], 34).put(im, (16, 20, 26))
        C.Pen().line([(x - 40, y - 40), (x + 40, y + 40)], 22).line([(x - 40, y + 40), (x + 40, y - 40)], 22).put(im, GAP)
    im = words(done(im), ("なぜ", "white", 190), ("止まる？", v51.YELLOW, 200), width=660, y=300)
    stamp(im, centre=(1190, 635), size=125, color=(243, 63, 47))
    return im


def shikoku():
    """四国の形と、海沿いを回る線路。2 か所だけ途切れている。"""
    C = common()
    c = C.fit(132.0, 32.68, 134.85, 34.45, (800, 40, 1890, 1070))
    im = land(C, "wide", c)
    for w, col in ((26, (16, 20, 26)), (15, LINE)):
        p = C.Pen()
        for q in C.D["ring"]:
            p.line(C.on(c, q), w)
        p.put(im, col)
    for a, b in ((C.ST["甲浦"], C.ST["奈半利"]), *[(p, q) for a, p, _, q in C.D["pairs"] if a == "宇和島"]):
        x, y = C.on(c, [a, b])[0], C.on(c, [a, b])[1]
        m = ((x[0] + y[0]) / 2, (x[1] + y[1]) / 2)
        C.Pen().ring(*m, 78, 18).put(im, GAP)
    im = words(done(im), ("なぜここ", "white", 152), ("線路なし", v51.YELLOW, 152), width=620, y=60)
    stamp(im, centre=(1190, 635), size=125, color=(243, 63, 47))
    return im


def gap50():
    """途切れた区間だけを大きく見せ、長さを書く。"""
    C = common()
    c = C.fit(133.93, 33.21, 134.40, 33.60, (560, 40, 1700, 1060))
    im = land(C, "shikoku", c, "cape")
    C.dots(im, C.on(c, C.MISS), GAP, 26, on=44, off=34)
    for q in (C.EAST, C.WEST):
        track(C, im, C.on(c, q), 30)
    im = words(done(im), ("あと", "white", 190), ("50km", v51.YELLOW, 230), width=620, y=300)
    stamp(im, centre=(1190, 635), size=125, color=(243, 63, 47))
    return im


def render(root):
    out = root / SLUG / "thumbnails/v6"
    out.mkdir(parents=True, exist_ok=True)
    sheet = Image.new("RGB", (1152, 216))
    for i, (name, im) in enumerate((("1-cape", cape()), ("2-shikoku", shikoku()), ("3-gap50", gap50()))):
        im.save(out / f"{name}.jpg", quality=94, subsampling=0)
        sheet.paste(im.resize((384, 216), Image.Resampling.LANCZOS), (384 * i, 0))
    sheet.save(out / "preview.png")


if __name__ == "__main__":
    render(v51.ROOT / "projects/_release")
