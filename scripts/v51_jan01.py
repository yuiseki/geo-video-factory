"""1月1日 初日の出の回の v5.1 サムネイル 3 案。負ける東の岬、1 分間の人数、見えている太陽を問う。"""

import numpy as np
import thumbnail_v51 as v51
from PIL import Image, ImageDraw, ImageFilter
from v5_jan01 import NOSAPPU, minute_mask, sun

SLUG = "2027-01-01-first-sunrise"
LINE = "#e0301e"  # 日の出の線と、日の出を迎えた区画。見出しの色ではない
APPROACH = 6 * 60 + 36  # 日の出の線がまだ本土のどこにも届いていない時刻
PHOTO_SUN = (1020, 915)  # 掛川市の写真の中の太陽


def archive():
    """1 本の太い日の出の線が、斜めに日本へ近づく。印は東の岬だけ。"""
    m = sun.SunMap(39.7, 140.6, 96, 740, 560)
    size = (1294, sun.H)  # 図版 800x668 と同じ縦横比
    im = Image.new("RGB", size, "#5f8f86")
    edge = m.line(APPROACH, np.linspace(24, 54, 25))
    d = ImageDraw.Draw(im)
    d.polygon([*edge, (4000, edge[-1][1]), (4000, edge[0][1])], fill="#f8f0e4")
    im.paste("#23483c", (0, 0), m.land.crop((0, 0, *size)))
    d.line(edge, fill=LINE, width=36, joint="curve")
    x, y = (float(v) for v in m.xy(*NOSAPPU))
    d.ellipse((x - 58, y - 58, x + 58, y + 58), fill="white", outline=v51.INK, width=13)
    d.ellipse((x - 27, y - 27, x + 27, y + 27), fill=v51.INK)
    return v51.paper("東の岬が", "負ける？", im, seal=(533, 104))


def observation():
    """ある 1 分間に日の出を迎える 1 km の区画だけが、赤い帯になる首都圏。"""
    people, hit = sun.mesh(), minute_mask()
    k = 1050
    m = sun.SunMap(35.72, 139.72, k, 1470, 590)
    im = Image.new("RGB", (sun.W, sun.H), "#10232b")
    im.paste("#23483c", (0, 0), m.land)
    x, y = m.xy(people["lat"], people["lon"])
    light = np.clip(np.log10(1 + people["pop"]) / 4.2, 0, 1) ** 1.6
    low, high = np.array([44, 86, 70]), np.array([214, 226, 200])
    half = k / 240 + 1  # 1 km の区画の半分と、すき間を埋める 1 px
    band = Image.new("L", im.size, 0)
    d, b = ImageDraw.Draw(im), ImageDraw.Draw(band)
    seen = (x > -9) & (x < sun.W + 9) & (y > -9) & (y < sun.H + 9)
    for px, py, v, h in zip(x[seen], y[seen], light[seen], hit[seen]):
        box = (px - half, py - half, px + half, py + half)
        if h:
            b.rectangle(box, fill=255)
        else:
            d.rectangle(box, fill=tuple((low + (high - low) * v).astype(int).tolist()))
    im.paste("#ff3b24", (0, 0), band.filter(ImageFilter.MaxFilter(5)))
    return v51.observe(im, "初日の出", "1分で何人？")


def mystery(scale=0.68):
    """元日の海の太陽。見えている太陽は、空気が浮き上がらせた像。"""
    photo = Image.open(sun.CACHE / "photos/hatsuhi.jpg").convert("RGB")
    x0 = min(max(PHOTO_SUN[0] - 700 / scale, 0), photo.width - 1280 / scale)
    y0 = PHOTO_SUN[1] - 590 / scale
    photo = photo.transform(
        v51.SIZE, Image.Transform.AFFINE, (1 / scale, 0, x0, 0, 1 / scale, y0), Image.Resampling.BICUBIC
    )
    # 朝焼けの黄土色を、本編の太陽の色 (朱) に寄せる。
    a = np.asarray(photo, "f4")
    warm = np.clip(a[..., 0] - a[..., 2], 0, None)
    a = a + warm[..., None] * np.array([0.05, -0.30, 0.04], "f4")
    photo = Image.fromarray(np.clip(a * 1.15, 0, 255).astype("uint8"))
    return v51.ask(photo, ("初日の出は", v51.INK), ("本物？", v51.RED))


def render(root):
    v51.save_set(root / SLUG / "thumbnails/v5.1", (archive(), observation(), mystery()))


if __name__ == "__main__":
    render(v51.ROOT / "projects/_release/2027-01")
