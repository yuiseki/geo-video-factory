"""12月30日 除夜の鐘の回の v5.1 サムネイル 3 案。地図の計算と投影は v5_dec30.py から借りる。

鐘が届く所は、屋外、鐘が 5 m で 80 dB の場合の計算の値で、実測ではない。朱は冒頭の地図と同じく「届く所」。
"""

import json

import numpy as np
import thumbnail_v51 as v51
import v5_dec30 as v5
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

SLUG = "2026-12-30-joya-no-kane"


def land(view):
    """陸の形。水面調査区を除いた都道府県の輪郭 (trial/09_export_render_cache.py) から作る。"""
    mask = Image.new("L", view.size)
    d = ImageDraw.Draw(mask)
    for pref in json.loads((v5.CACHE / "joya_jp_hi.json").read_text(encoding="utf-8")):
        for poly in pref["geom"]["coordinates"]:
            ring = np.asarray(poly[0])
            d.polygon(list(zip(*(a.tolist() for a in view.xy(ring[:, 0], ring[:, 1])))), fill=255)
    return mask


def archive():
    """関東で、計算で鐘が届く所の割合が高いほど朱を濃くする。見せたい物は、東京のまわりの色の抜けた所。"""
    view = v5.View((800, 668), 139.72, 35.74, 1.5)
    grid = view.reach()
    share = np.clip((view.share(grid, 2.2) - 0.25) / 0.6, 0, 1)[..., None]
    pale, red = np.array([252, 249, 238]), np.array([214, 62, 38])
    shade = Image.fromarray((pale + (red - pale) * share).astype("uint8"))
    # 人の住むマスがまわりの 4 割より少ない山や林は、届く、届かないのどちらの色も塗らない。
    settled = Image.fromarray(((grid > 0) * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(22))
    ground = Image.new("RGB", view.size, "#a9bda0")
    ground.paste(shade, (0, 0), settled.point(lambda v: min(255, max(0, (v - 90) * 8))))
    figure = Image.new("RGB", view.size, "#8fb3ba")
    figure.paste(ground, (0, 0), land(view))
    im = v51.paper("除夜の鐘", "届く街は", view.shrink(figure), seal=(532, 512))
    x, y = view.xy(139.767, 35.681)
    v51.label(im, 454 + float(x) / v5.SCALE - 40, 26 + float(y) / v5.SCALE - 20, "東京", 92)
    return im


def night_temple():
    """夜の街なかに立つ寺の模式図。特定の寺や街を写した物ではない。2 倍で描いて縮める。"""
    k = 2
    ramp = np.linspace(0, 1, 720 * k)[:, None, None] ** 1.4
    top, low = np.array([20, 24, 34]), np.array([92, 74, 92])
    sky = np.broadcast_to(top + (low - top) * ramp, (720 * k, 1280 * k, 3))
    im = Image.fromarray(sky.astype("uint8"))
    d = ImageDraw.Draw(im)

    def poly(points, fill):
        d.polygon([(x * k, y * k) for x, y in points], fill=fill)

    def rect(x0, y0, x1, y1, fill):
        d.rectangle((x0 * k, y0 * k, x1 * k, y1 * k), fill=fill)

    for x0, y0, x1 in ((470, 560, 560), (565, 520, 640), (645, 575, 740), (1225, 500, 1310)):
        rect(x0, y0, x1, 720, "#4a4a5e")
        for x in range(x0 + 14, x1 - 20, 30):
            for y in range(y0 + 16, 690, 42):
                rect(x, y, x + 15, y + 20, "#f3e3cf" if (x * 7 + y) % 3 else "#6a6a7c")
    cx, wood = 1000, "#5b3428"
    rect(cx - 162, 525, cx + 162, 690, "#fff0df")
    for i in range(-3, 4):
        rect(cx + i * 50 - 8, 525, cx + i * 50 + 8, 690, wood)
    rect(cx - 162, 525, cx + 162, 545, wood)
    rect(cx - 195, 670, cx + 195, 702, "#b9b4b0")
    eave = [(cx - 250 + 145 * u, 525 - 165 * u**1.8) for u in np.linspace(0, 1, 40)]
    roof = eave + [(2 * cx - x, y) for x, y in reversed(eave)]
    poly(roof + [(cx + 238, 549), (cx - 238, 549)], "#8fa3ad")
    for i in range(-9, 10):
        tile = ((cx + i * 11, 364), (cx + i * 16, 435), (cx + i * 25.5, 537))
        d.line([(x * k, y * k) for x, y in tile], fill="#70848f", width=4 * k)
    poly([(cx - 120, 342), (cx + 120, 342), (cx + 106, 370), (cx - 106, 370)], "#c9d5da")
    rect(0, 700, 1280, 720, "#20232b")
    return im.resize(v51.SIZE, v51.LANCZOS)


def observation():
    """街なかに寺はあるのに、鐘は遠いのか。"""
    return v51.observe(night_temple(), "寺は近い", "鐘は遠い？")


def mystery():
    """知恩院の大鐘の胴、縁、綱。下に並ぶ人の顔は入れない。"""
    with Image.open(v5.PHOTO) as source:
        photo = source.convert("RGB")
    photo = photo.resize((1280, round(photo.height * 1280 / photo.width)), v51.LANCZOS)
    photo = photo.crop((0, v5.PHOTO_TOP - 175, 1280, v5.PHOTO_TOP + 545))
    photo = ImageEnhance.Brightness(photo).enhance(1.35)
    # 電球の照明の黄色かぶりを抜き、青銅の灰緑に戻す。
    balance = np.asarray(photo, np.float32) * [0.96, 0.97, 1.32]
    photo = Image.fromarray(np.clip(balance, 0, 255).astype("uint8"))
    photo = ImageEnhance.Color(photo).enhance(0.7)
    # 左下の植え込みを暗くし、印を B と同じ明るい朱で重ねて押して読めるようにする。
    x, y = np.meshgrid(np.arange(1280), np.arange(720))
    shadow = 1 - 0.8 * np.clip(1.6 - np.hypot(x - 95, y - 630) / 110, 0, 1)
    photo = Image.fromarray((np.asarray(photo) * shadow[..., None]).astype("uint8"))
    im = v51.ask(photo, ("鐘は", v51.INK), ("何割", v51.RED), ("に届く？", v51.INK))
    v51.stamp(im, centre=(95, 630), size=125, color=(243, 63, 47))
    return im


def render(root):
    v51.save_set(root / SLUG / "thumbnails/v5.1", (archive(), observation(), mystery()))


if __name__ == "__main__":
    render(v51.ROOT / "projects/_release/2026-12")
