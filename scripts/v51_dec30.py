"""12月30日 除夜の鐘の回の v5.1 サムネイル 3 案。地図の計算と投影は v5_dec30.py から借りる。

鐘が届く所は、屋外、鐘が 5 m で 80 dB の場合の計算の値で、実測ではない。朱は冒頭の地図と同じく「届く所」。
"""

import json

import numpy as np
import thumbnail_v51 as v51
import v5_dec30 as v5
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

SLUG = "2026-12-30-joya-no-kane"
# 見出しの 2 行、印、右下の再生時間 (左, 上, 右, 下)
KEEP_CLEAR = ((0, 0, 845, 250), (0, 250, 905, 460), (0, 550, 185, 720), (1080, 625, 1280, 720))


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


def manji(d, x, y, size, fill, weight=0.17, grow=0):
    """寺の地図記号の卍 (U+534D)。中心 (x, y)、1 辺 size。傾けず、上の腕は左へ、右の腕は上へ曲がる。

    weight は線の太さ (1 辺に対する比)。grow は縁取りのために線を太らせる画素数。
    """
    h, w = size / 2, size * weight / 2
    for x0, y0, x1, y1 in (
        (-w, -h, w, h),  # 縦の棒
        (-h, -w, h, w),  # 横の棒
        (-h, -h, w, -h + 2 * w),  # 上の腕は左へ
        (h - 2 * w, -h, h, w),  # 右の腕は上へ
        (-w, h - 2 * w, h, h),  # 下の腕は右へ
        (-h, -w, -h + 2 * w, h),  # 左の腕は下へ
    ):
        d.rectangle([round(v) for v in (x + x0 - grow, y + y0 - grow, x + x1 + grow, y + y1 + grow)], fill=fill)


def thin(view, size, cell, pad=22):
    """記号を置く寺を選び、(経度, 緯度) の配列で返す。

    画面を 1 辺 cell の格子に切り、ますの中心に最も近い寺を 1 つだけ残す。記号が隣の記号、見出し、
    印、右下の再生時間、画面の端に掛かる寺は選ばない。格子の原点は 1/6 ますずつずらして試し、
    最も多く置ける所にする。寺の位置は動かさない。
    """
    t = v5.data("joya_gsi_temples.npz")
    x, y = (a / v5.SCALE for a in view.xy(t["lon"], t["lat"]))
    h = size / 2 + pad
    free = (x > 330) & (x < 1280 - h) & (y > h) & (y < 720 - h)
    for x0, y0, x1, y1 in KEEP_CLEAR:
        free &= ~((x > x0 - h) & (x < x1 + h) & (y > y0 - h) & (y < y1 + h))
    lon, lat, x, y = t["lon"][free], t["lat"][free], x[free], y[free]

    def pick(ox, oy):
        col, row = np.floor((x - ox) / cell), np.floor((y - oy) / cell)
        off = np.hypot(x - ox - (col + 0.5) * cell, y - oy - (row + 0.5) * cell)
        used, kept = set(), []
        for i in np.argsort(off, kind="stable"):
            near = any(max(abs(x[i] - x[j]), abs(y[i] - y[j])) < size + pad for j in kept)
            if (col[i], row[i]) not in used and not near:
                used.add((col[i], row[i]))
                kept.append(i)
        return kept

    steps = np.arange(6) * cell / 6
    kept = max((pick(ox, oy) for ox in steps for oy in steps), key=len)
    return np.c_[lon[kept], lat[kept]]


# B の地図の中心と横幅 (度)、記号の 1 辺と格子の 1 辺 (px)
TOKYO = v5.View(v51.SIZE, 139.53, 35.66, 0.80)
MARK, CELL = 86, 108


def observation():
    """東京とその周りの地図に、寺の地図記号を実在の寺の位置に置く。"""
    ground = Image.new("RGB", TOKYO.size, "#2b4a3d")
    v5.fill(ground, TOKYO.reach() > 0, "#4d7461")  # 人の住むマス。川、大きな公園、空港は暗く残る
    night = Image.new("RGB", TOKYO.size, "#17608f")
    night.paste(ground, (0, 0), land(TOKYO))
    im = v51.observe(TOKYO.shrink(night), "寺は近い", "鐘は遠い？")
    d = ImageDraw.Draw(im)
    temples = thin(TOKYO, MARK, CELL)
    for x, y in zip(*TOKYO.xy(temples[:, 0], temples[:, 1])):
        x, y = float(x) / v5.SCALE, float(y) / v5.SCALE
        manji(d, x, y, MARK, v51.DARK, grow=7)
        manji(d, x, y, MARK, "#fff3dd")
    return im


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
