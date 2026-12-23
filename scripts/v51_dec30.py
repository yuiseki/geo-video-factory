"""12月30日 除夜の鐘の回の v5.1 サムネイル 3 案。地図の計算と投影は v5_dec30.py から借りる。

鐘が届く所は、屋外、鐘が 5 m で 80 dB の場合の計算の値で、実測ではない。朱は冒頭の地図と同じく「届く所」。
"""

import json

import numpy as np
import thumbnail_v51 as v51
import v5_dec30 as v5
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

SLUG = "2026-12-30-joya-no-kane"
TOWER = v5.EPISODE / "body/assets/bell_tokyo.jpg"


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


def observation():
    """住宅のすぐ横に鐘楼がある東京の寺。昼の写真を夜の画面に合わせて暗くする。"""
    with Image.open(TOWER) as source:
        photo = source.convert("RGB").resize((1040, 780), v51.LANCZOS)
    photo = ImageEnhance.Brightness(photo).enhance(0.78)
    left = np.clip(np.arange(1040) / 230, 0, 1) * 255
    mask = Image.fromarray(np.broadcast_to(left, (780, 1040)).astype("uint8"))
    im = Image.new("RGB", v51.SIZE, v51.DARK)
    im.paste(photo, (490, 0), mask)
    return v51.observe(im, "寺は近い", "鐘は遠い？")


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
