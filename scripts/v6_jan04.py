"""1月4日「国道を1号から番号順に走ると、なぜ何度も沖縄から北海道へ飛ばされる？」の v6 サムネイル。

v6 の決まり (絵を先に決め、画面いっぱいに 1 つだけ置く) は scripts/v6_dec28.py にある。
使い方: python3 scripts/v6_jan04.py   (先に制作フォルダの body/prepare.py を流しておく)
"""

import math
import sys

import thumbnail_v51 as v51
from PIL import Image
from thumbnail_v5 import stamp
from v6_dec28 import words
from v6_jan02 import done, land

SLUG = "2027-01/2027-01-04-national-routes-in-order"
BODY = v51.ROOT / "projects/2026/12/27/national-routes-in-order/body"
RED = (255, 40, 24)
DARK = (16, 20, 26)
RED_STAMP = (243, 63, 47)


def common():
    sys.path.insert(0, str(BODY))
    import common as C

    C.shot = C.M.shot  # 縁をぼかさない切り出し
    return C


def arrow(C, im, pts, w):
    """太い線の先に、大きな矢じりを付ける。"""
    (x0, y0), (x1, y1) = pts[-4], pts[-1]
    a = math.atan2(y1 - y0, x1 - x0)
    for k, col in ((14, DARK), (0, RED)):
        r = w * 2.0 + k
        tip = [(x1 + r * 1.25 * math.cos(a), y1 + r * 1.25 * math.sin(a))]
        tip += [(x1 + r * math.cos(a + s * 2.1), y1 + r * math.sin(a + s * 2.1)) for s in (1, -1)]
        C.Pen().line(pts, w + k * 1.4).poly(tip).put(im, col)


def jump():
    """沖縄の 390 号から、北海道の 391 号へ、日本列島を飛びこえる矢印。"""
    C = common()
    c = C.fit(125.6, 24.6, 146.4, 45.8, (560, 10, 1900, 1070))
    im = land(C, "nation", c)
    a, b = C.pt(c, C.NAHA[::-1]), C.pt(c, C.KUSHIRO[::-1])
    b = (b[0] + 20, b[1] + 40)
    m = ((a[0] + b[0]) / 2 + 230, (a[1] + b[1]) / 2 + 190)
    q = [((1 - t) ** 2 * a[0] + 2 * t * (1 - t) * m[0] + t * t * b[0], (1 - t) ** 2 * a[1] + 2 * t * (1 - t) * m[1] + t * t * b[1]) for t in (i / 60 for i in range(61))]
    arrow(C, im, q, 40)
    C.sign(im, a[0] - 60, a[1] - 60, 390, 300)
    C.sign(im, b[0] - 400, b[1] + 60, 391, 270)
    im = words(done(im), ("沖縄の次", "white", 160), ("北海道？", v51.YELLOW, 165), width=660, y=60)
    stamp(im, centre=(1190, 635), size=125, color=RED_STAMP)
    return im


def all_routes():
    """1 号から 507 号までの、国道の全部の線。"""
    C = common()
    c = C.fit(128.6, 30.6, 146.0, 45.7, (640, 0, 1920, 1080))
    im = land(C, "nation", c)
    p, h = C.Pen(), C.Pen()
    for r in C.ORDER:
        for line in C.D["routes"][str(r)]:
            h.line(C.on(c, line), 13)
            p.line(C.on(c, line), 6)
    h.put(im, DARK)
    p.put(im, (255, 255, 255))
    im = words(done(im), ("国道全部", "white", 160), ("何周？", v51.YELLOW, 215), width=660, y=60)
    stamp(im, centre=(1190, 635), size=125, color=RED_STAMP)
    return im


def sea_road():
    """鹿児島から沖縄まで、海の上を通る国道 58 号。"""
    C = common()
    c = C.fit(127.2, 25.9, 131.4, 31.8, (700, 10, 1750, 1070))
    im = land(C, "nansei", c)
    for line in C.sea_lines(58):
        C.dots(im, C.on(c, line), DARK, 42, on=62, off=52)
        C.dots(im, C.on(c, line), RED, 28, on=62, off=52)
    C.fine(im, c, 58, 30, (255, 255, 255))
    C.sign(im, 1660, 540, 58, 400)
    im = words(done(im), ("海の上も", "white", 160), ("国道？", v51.YELLOW, 215), width=660, y=60)
    stamp(im, centre=(1190, 635), size=125, color=RED_STAMP)
    return im


def render(root):
    out = root / SLUG / "thumbnails/v6"
    out.mkdir(parents=True, exist_ok=True)
    sheet = Image.new("RGB", (1152, 216))
    for i, (name, im) in enumerate((("1-jump", jump()), ("2-all-routes", all_routes()), ("3-sea-road", sea_road()))):
        im.save(out / f"{name}.jpg", quality=94, subsampling=0)
        sheet.paste(im.resize((384, 216), Image.Resampling.LANCZOS), (384 * i, 0))
    sheet.save(out / "preview.png")


if __name__ == "__main__":
    render(v51.ROOT / "projects/_release")
