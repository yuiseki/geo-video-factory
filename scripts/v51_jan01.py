"""1月1日 初日の出の回の v5.1 サムネイル 3 案。負ける東の岬、1 分間の人数、本物の太陽の位置を問う。"""

import numpy as np
import thumbnail_v51 as v51
from PIL import Image, ImageDraw, ImageFilter
from v5_jan01 import NOSAPPU, minute_mask, sun

SLUG = "2027-01-01-first-sunrise"
LINE = "#e0301e"  # 日の出の線と、日の出を迎えた区画。見出しの色ではない
APPROACH = 6 * 60 + 36  # 日の出の線がまだ本土のどこにも届いていない時刻
APPARENT_LIFT = 35 / 16  # 地平線での浮き上がり (約 35 分角) を、太陽の半径 (約 16 分角) で割った値
HORIZON, RADIUS, EARTH = 386, 98, 1700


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


def mystery():
    """地球の断面。地平線の上に見えている太陽と、同じ瞬間に地平線の下にある本当の太陽。

    太陽の大きさと 2 つのずれの比は実際のとおり。地球の丸みと鳥居の大きさは模式図。
    """
    w, h = v51.SIZE
    x, low = 780, round(HORIZON + RADIUS * APPARENT_LIFT)
    yy, xx = np.mgrid[0:h, 0:w].astype("f4")

    def blend(a, b, t):
        return np.array(a, "f4") + (np.array(b, "f4") - np.array(a, "f4")) * np.clip(t, 0, 1)[..., None]

    near = np.exp(-np.hypot((xx - x) / 2.4, yy - HORIZON) / 170)
    im = Image.fromarray(blend((255, 214, 196), (255, 128, 92), near * 1.2).astype("uint8"))
    # 縁をなめらかにするため、4 倍で描いて縮める。
    big = im.resize((w * 4, h * 4))
    d = ImageDraw.Draw(big)

    def disc(cx, cy, r, fill):
        d.ellipse([4 * v for v in (cx - r, cy - r, cx + r, cy + r)], fill=fill)

    disc(x, HORIZON, RADIUS + 9, "white")
    disc(x, HORIZON, RADIUS, LINE)
    disc(x, HORIZON + EARTH, EARTH + 9, "white")
    disc(x, HORIZON + EARTH, EARTH, "#123c35")
    disc(x, low, RADIUS + 9, "white")
    disc(x, low, RADIUS, LINE)
    ground = HORIZON + (x - 330) ** 2 / (2 * EARTH)  # 鳥居の足もと
    for left, top, right, bottom in (
        (248, -138, 412, -118), (266, -96, 394, -82), (284, -120, 300, 12), (360, -120, 376, 12)
    ):
        d.rectangle([4 * v for v in (left, ground + top, right, ground + bottom)], fill=v51.INK)
    return v51.ask(big.resize((w, h), v51.LANCZOS), ("本物の太陽は", v51.INK), ("下？", v51.RED), seal=(92, 378))


def render(root):
    v51.save_set(root / SLUG / "thumbnails/v5.1", (archive(), observation(), mystery()))


if __name__ == "__main__":
    render(v51.ROOT / "projects/_release/2027-01")
