"""Chapter 7 (そりを引くのは誰か). Script: ../../script.md, section "7."; rules: ../STYLE.md.

    python3 render.py              # candidates/ch07.mp4
    python3 render.py --stills 2   # out/stills.jpg

Everything semi-transparent is drawn on a transparent layer and alpha-composited (never on the opaque frame).
"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(c_repo := next(p for p in HERE.parents if (p / "packages" / "pipeline").is_dir()) / "packages" / "pipeline"))
import common as c  # noqa: E402

W, H = c.W, c.H
ch = c.Chapter(7)
REF = "commons:Close-up_of_three_reindeer_on_a_snowcovered_plain.jpg"
CREDIT_PHOTO = "写真: Preus museum (Elisabeth Meyer) / Wikimedia Commons (CC BY 2.0)"
GOLD = (190, 130, 40)         # the reindeer's eye in summer (only in the eye figure, named on screen)
DEEPBLUE = (40, 84, 214)      # the reindeer's eye in winter (same)
WOOD = (122, 84, 52)

_cache: dict = {}


def photo():
    if "photo" not in _cache:
        _cache["photo"] = c.photo(REF)
    return _cache["photo"]


def spr(name, h, flip=False):
    k = (name, h, flip)
    if k not in _cache:
        im = c.irasutoya(name, h)
        _cache[k] = im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im
    return _cache[k]


def layer():
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    return L, ImageDraw.Draw(L, "RGBA")


def put(im, sprite, xy, a=1.0):
    """Paste a sprite onto the frame with its own alpha (and a fade)."""
    if a <= 0.01:
        return
    s = c.fade(sprite, a)
    im.paste(s, (int(xy[0]), int(xy[1])), s)


def label_card(d, cx, cy, s, size, a, w=None, h=None, outline=(120, 160, 146)):
    f = c.font(size, True)
    w = w or f.getlength(s) + 70
    h = h or size + 44
    c.card(d, (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), a, outline=outline)
    c.text(d, (cx, cy), s, size, anchor="mm", alpha=a, bold=True)


def sled(d, x, y, a=1.0):
    """A plain wooden sled (x, y = its left end, runners on the ground line y), drawn in Python."""
    col = WOOD + (int(255 * a),)
    d.rounded_rectangle((x, y - 110, x + 300, y - 40), 10, fill=col, outline=(70, 46, 28, int(255 * a)), width=4)
    d.arc((x - 40, y - 70, x + 20, y + 4), 90, 270, fill=(200, 200, 210, int(255 * a)), width=9)
    d.line((x - 8, y - 4, x + 290, y - 4), fill=(200, 200, 210, int(255 * a)), width=9)
    d.line((x + 40, y - 40, x + 40, y - 6), fill=(200, 200, 210, int(255 * a)), width=7)
    d.line((x + 250, y - 40, x + 250, y - 6), fill=(200, 200, 210, int(255 * a)), width=7)


def scene_question(t):
    im, _ = c.canvas()
    L, d = layer()
    a = c.ramp(t, ch.at(0), 0.4)
    c.text(d, (W / 2, 190), "サンタのそりを引くのは、誰？", 84, anchor="mm", bold=True, alpha=a, stroke=4)
    im.alpha_composite(L)
    sa = c.ramp(t, ch.at(0, "ソリオ"), 0.5)
    s = c.santa(760, flip=True)
    put(im, s, (W / 2 - s.width / 2, 330 + c.bob(t, 0.2, 10)), sa)
    return im


def scene_sanmon(t):
    im, _ = c.canvas()
    L, d = layer()
    t0 = ch.at(1)
    tn = ch.at(1, "トナカイデワ")
    ta, tb = ch.at(1, "キュウヒャク"), ch.at(1, "サンタクロオ")
    out = 1 - c.ramp(t, tn - 0.4, 0.3)
    if out > 0:
        c.card(d, (160, 250, 1500, 600), out * c.ramp(t, ta - 0.2, 0.3), outline=c.WHITE)
        c.text(d, (830, 360), "1900年 (明治33年)", int(110 * c.pop(t, ta - 0.2, 0.35)), anchor="mm", bold=True,
               alpha=c.ramp(t, ta - 0.2, 0.3) * out)
        c.text(d, (830, 505), "『三太九郎』", int(120 * c.pop(t, tb - 0.2, 0.35)), anchor="mm", bold=True,
               alpha=c.ramp(t, tb - 0.2, 0.3) * out)
    c.text(d, (W / 2, 95), "1900年 『三太九郎』のそり", 64, anchor="mm", bold=True, alpha=c.ramp(t, tn - 0.1, 0.4), stroke=3)
    # 45 young men: 3 rows of 15, appearing one by one from "四十五人の" to the end of the line
    ts = ch.at(1, "ヨンジュウ")
    te = ch.at(1, "ワカモノ")
    n = int(min(45, max(0, (t - ts) / max(0.1, te + 0.3 - ts) * 45 + 0.999))) if t >= ts else 0
    ys = [330, 500, 670]
    man = spr("snow_kanjiki_man.png", 128)
    sx = 1540
    a = c.ramp(t, t0 + 0.3, 0.5)
    sled(d, sx + 60, 600, a)
    if t >= tn - 0.2:
        label_card(d, 800, 480, "引くのは、トナカイではなく…", int(64 * c.pop(t, tn - 0.2, 0.4)), c.ramp(t, tn - 0.2, 0.4) * (1 - c.ramp(t, ts - 0.3, 0.3)), w=1000, h=130)
    im.alpha_composite(L)
    L, d = layer()
    if True:
        sa = spr("christmas_santa.png", 190)
        put(im, sa, (sx + 110, 600 - 110 - 150 + c.bob(t, 0.1, 3)), c.ramp(t, t0 + 0.3, 0.5))
    for k in range(n):
        r, j = divmod(k, 15)
        x = 50 + j * 96
        yy = ys[r] + c.bob(t, k * 0.07, 4) - man.height // 2
        put(im, man, (x, yy), c.ramp(t, ts + (te + 0.3 - ts) * k / 45, 0.12))
    for r in range(3):
        if n > r * 15:
            m = min(15, n - r * 15)
            d.line((50 + m * 96 + 20, ys[r], sx + 40, 600 - 60), fill=(215, 202, 187, 150), width=3)
    if n:
        k = c.pop(t, ts + 2.4, 0.4) if n >= 45 else 1
        c.text(d, (1700, 215), f"{n}人", int(110 * k), anchor="mm", bold=True, stroke=4)
    im.alpha_composite(L)
    return im


def scene_tono(t):
    im, _ = c.canvas()
    L, d = layer()
    t0 = ch.at(2)
    a0 = c.ramp(t, t0, 0.4)
    tn = spr("otonosama.png", 600)
    put(im, tn, (230, 170 + c.bob(t, 0.3, 7)), a0)
    x = 920
    c.text(d, (x, 150), "1874年", 84, anchor="lm", bold=True, alpha=a0, stroke=3)
    c.text(d, (x + 330, 150), "築地", 84, anchor="lm", bold=True, alpha=c.ramp(t, ch.at(2, "ツキジ"), 0.3), stroke=3)
    c.text(d, (x, 250), "クリスマスの会のサンタは", 52, anchor="lm", alpha=c.ramp(t, ch.at(2, "クリスマスノ"), 0.3), stroke=3)
    items = [("裃を着て", ch.at(2, "カミシモ")), ("刀を差した", ch.at(2, "カタナ")), ("殿様の姿だった", ch.at(2, "トノサマ"))]
    for i, (s, ta) in enumerate(items):
        yy = 370 + i * 105
        pa = c.ramp(t, ta, 0.3)
        k = c.pop(t, ta, 0.35)
        label_card(d, x + 260, yy, s, int(58 * k), pa, w=520)
    c.text(d, (x, 710), "と伝えられています", 52, anchor="lm", alpha=c.ramp(t, ch.at(2, "ツタエラレテ"), 0.3), stroke=3)
    im.alpha_composite(L)
    return im


def scene_three(t):
    im, _ = c.canvas()
    L, d = layer()
    t0 = ch.at(3)
    items = [("otonosama.png", 400, "1874年 殿様姿", ch.at(3, "ムカシカラ")),
             ("snow_kanjiki_man.png", 400, "1900年 45人の若者", ch.at(3, "ニホンニ")),
             ("christmas_santa.png", 400, "いまのサンタ", ch.at(3, "カエテ"))]
    xs = [370, 960, 1550]
    c.text(d, (W / 2, 100), "日本のサンタは、日本に合わせて姿を変えてきた", 56, anchor="mm", bold=True, alpha=c.ramp(t, t0, 0.4), stroke=3)
    im.alpha_composite(L)
    L, d = layer()
    for (nm, h, lab, ta), x in zip(items, xs):
        a = c.ramp(t, ta - 0.3, 0.4)
        s = spr(nm, h)
        k = c.pop(t, ta - 0.3, 0.4)
        put(im, s, (x - s.width / 2, 250 + c.bob(t, x * 0.001, 6)), a)
        label_card(d, x, 760, lab, int(48 * k), a)
    im.alpha_composite(L)
    return im


def reindeer(t, t0, t1, focus, zoom=(1.0, 1.1)):
    """The photo always covers the whole frame (no blurred side bars), pushing slowly from zoom[0] to zoom[1]."""
    img = photo()
    u = c.ease((t - t0) / max(0.1, t1 - t0))
    z = zoom[0] + (zoom[1] - zoom[0]) * u
    iw, ih = img.size
    sc = max(W / iw, H / ih) * z
    cw, chh = W / sc, H / sc
    x = (iw - cw) * focus[0]
    y = (ih - chh) * focus[1]
    return img.crop((int(x), int(y), int(x + cw), int(y + chh))).resize((W, H), Image.LANCZOS).convert("RGBA")


def dim(im, a=70):
    L = Image.new("RGBA", (W, H), (0, 0, 0, a))
    im.alpha_composite(L)


def scene_photo_a(t):
    return reindeer(t, ch.at(4), ch.end(4), (0.3, 0.5))


def eye(d, cx, cy, ring, a, pupil_r=70, r=190):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(14, 28, 25, int(255 * a)), outline=(160, 172, 196, int(255 * a)), width=4)
    d.ellipse((cx - r + 30, cy - r + 30, cx + r - 30, cy + r - 30), fill=ring + (int(255 * a),))
    d.ellipse((cx - pupil_r, cy - pupil_r, cx + pupil_r, cy + pupil_r), fill=(0, 0, 0, int(255 * a)))
    d.ellipse((cx - pupil_r * 0.5, cy - pupil_r * 0.9, cx - pupil_r * 0.1, cy - pupil_r * 0.5), fill=(255, 255, 255, int(200 * a)))


def scene_eye(t):
    im, _ = c.canvas()
    L, d = layer()
    t0 = ch.at(5)
    c.text(d, (W / 2, 110), "北極圏のトナカイの目の奥", 66, anchor="mm", bold=True, alpha=c.ramp(t, t0, 0.4), stroke=3)
    ta, tb = ch.at(5, "ナツワ"), ch.at(5, "フユワ")
    aa, ab = c.ramp(t, ta - 0.2, 0.4), c.ramp(t, tb - 0.2, 0.4)
    k = c.pop(t, ta - 0.2, 0.4)
    eye(d, 560, 430, GOLD, aa)
    label_card(d, 560, 700, "夏は金色", int(56 * k), aa)
    k = c.pop(t, tb - 0.2, 0.4)
    eye(d, 1360, 430, DEEPBLUE, ab)
    label_card(d, 1360, 700, "冬は濃い青", int(56 * k), ab)
    if ab > 0:
        x0, x1 = 800, 1120
        d.line((x0, 430, x1, 430), fill=(205, 214, 232, int(255 * ab)), width=10)
        d.polygon([(x1 + 30, 430), (x1 - 10, 400), (x1 - 10, 460)], fill=(205, 214, 232, int(255 * ab)))
    tc = ch.at(5, "クライ")
    if t >= tc - 0.2:
        label_card(d, W / 2, 835, "暗い冬に、少ない光を集めるためだと考えられている", 44, c.ramp(t, tc - 0.2, 0.4), w=1500, h=84)
    im.alpha_composite(L)
    return im


def scene_cards(t):
    im = reindeer(t, ch.at(6), ch.end(6), (0.62, 0.5), zoom=(1.05, 1.18))
    dim(im)
    L, d = layer()
    t1 = ch.at(6, "メスニモ")
    t2 = ch.at(6, "オスワ")
    a1, a2 = c.ramp(t, t1 - 0.2, 0.35), c.ramp(t, t2 - 0.2, 0.35)
    k1, k2 = c.pop(t, t1 - 0.2, 0.35), c.pop(t, t2 - 0.2, 0.35)
    label_card(d, 520, 190, "トナカイは、雌にも角", int(80 * k1), a1, w=900, h=150, outline=c.WHITE)
    if a2 > 0:
        c.card(d, (180, 330, 1160, 590), a2, outline=c.WHITE)
        c.text(d, (670, 420), "雄は冬の初めに、角を落とす", int(60 * k2), anchor="mm", alpha=a2, bold=True)
        c.text(d, (670, 515), "雌は春まで、角を保つ", int(60 * c.pop(t, ch.at(6, "メスワ") - 0.2, 0.35)), anchor="mm",
               alpha=c.ramp(t, ch.at(6, "メスワ") - 0.2, 0.35), bold=True)
    im.alpha_composite(L)
    return im


def scene_female(t):
    im = reindeer(t, ch.at(7), ch.end(7), (0.4, 0.75), zoom=(1.2, 1.0))
    dim(im)
    L, d = layer()
    t1 = ch.at(7, "メスナ")
    a = c.ramp(t, ch.at(7, "ツノオ") - 0.2, 0.4)
    label_card(d, W / 2, 150, "サンタのそりを引く、角のあるトナカイは", 60, a, w=1560, h=120, outline=c.WHITE)
    a2 = c.ramp(t, t1 - 0.2, 0.35)
    label_card(d, W / 2, 300, "雌かもしれない", int(100 * c.pop(t, t1 - 0.2, 0.35)), a2, w=780, h=150, outline=c.WHITE)
    im.alpha_composite(L)
    return im


SCENES = [  # (start, end, fn, credit parts)
    (0.0, ch.at(1) - 0.02, scene_question, [c.CREDIT_IRASUTOYA]),
    (ch.at(1) - 0.02, ch.at(2) - 0.02, scene_sanmon, [c.CREDIT_IRASUTOYA]),
    (ch.at(2) - 0.02, ch.at(3) - 0.02, scene_tono, [c.CREDIT_IRASUTOYA, "1874年の逸話: 現代ビジネス (堀井憲一郎) の記事による伝聞"]),
    (ch.at(3) - 0.02, ch.at(4) - 0.02, scene_three, [c.CREDIT_IRASUTOYA]),
    (ch.at(4) - 0.02, ch.at(5) - 0.02, scene_photo_a, [CREDIT_PHOTO]),
    (ch.at(5) - 0.02, ch.at(6) - 0.02, scene_eye, ["目の色: Royal Society (UCL とトロムソ大学、2013年)"]),
    (ch.at(6) - 0.02, ch.at(7) - 0.02, scene_cards, [CREDIT_PHOTO, "トナカイの角: Wikipedia「Reindeer」"]),
    (ch.at(7) - 0.02, 1e9, scene_female, [CREDIT_PHOTO]),
]


def frame(t: float):
    for a, b, fn, cr in SCENES:
        if a <= t < b:
            im = fn(t)
            credit = cr
            # cross-fade at a cut into the photo scenes is not needed: cuts follow the narration
            break
    L, d = layer()
    c.subtitles(d, t, ch)
    c.credit_bar(d, c.credits(*credit))
    im = im.convert("RGBA")
    im.alpha_composite(L)
    return im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", type=float)
    a = ap.parse_args()
    if a.stills:
        print(c.contact_sheet(frame, ch, HERE / "out" / "stills.jpg", a.stills))
    else:
        print(c.render(frame, ch, HERE / "candidates" / "ch07.mp4"))


if __name__ == "__main__":
    main()
