"""12月30日 除夜の鐘を、寺と音の範囲の対比・関東の夜・鐘の写真から問う。

地図は本編と同じ計算済みデータ (trial/09_export_render_cache.py の出力) を正距円筒で描く。
鐘が届く所は、屋外、鐘が 5 m で 80 dB の場合の計算の値で、実測ではない。
"""

from functools import lru_cache
from math import ceil, cos, radians

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter
from thumbnail_v5 import (
    ROOT,
    SIZE,
    INK,
    RED,
    SANS,
    LANCZOS,
    stamp,
    text,
    paper,
    fade,
    bright,
    save_set,
)

EPISODE = ROOT / "projects/2026/12/15/joya-no-kane"
CACHE = ROOT / "tmp/.cache/joya-no-kane"
PHOTO = EPISODE / "body/assets/chionin_monks.jpg"
PHOTO_TOP = 1212  # 写真を幅 1280 にしたときの、切り抜きの上の端
SCALE = 2  # 地図は 2 倍で描いて縮める


@lru_cache(maxsize=None)
def data(name):
    with np.load(CACHE / name) as z:
        return {k: z[k] for k in z.files}


class View:
    """中心の緯度経度と、横幅の経度で決まる正距円筒の地図。"""

    def __init__(self, size, lon, lat, span):
        self.size = (size[0] * SCALE, size[1] * SCALE)
        self.lon, self.lat = lon, lat
        self.kx = self.size[0] / span
        self.ky = self.kx / cos(radians(lat))

    def xy(self, lon, lat):
        return (
            self.size[0] / 2 + (np.asarray(lon) - self.lon) * self.kx,
            self.size[1] / 2 - (np.asarray(lat) - self.lat) * self.ky,
        )

    def reach(self):
        """0: 人が住んでいない (海や川も)、1: 計算で鐘が届かない、2: 届く。250 m のマスで塗る。"""
        m = data("joya_gsi_mesh.npz")
        w, h = ceil(self.kx / 320), ceil(self.ky / 480)
        x, y = self.xy(m["lon"], m["lat"])
        ix = np.floor(x - w / 2 + 0.5).astype(int)
        iy = np.floor(y - h / 2 + 0.5).astype(int)
        grid = np.zeros(self.size[::-1], np.uint8)
        code = np.where(m["ok_out"], 2, 1).astype(np.uint8)
        for dy in range(h):
            for dx in range(w):
                a, b = ix + dx, iy + dy
                ok = (a >= 0) & (a < self.size[0]) & (b >= 0) & (b < self.size[1])
                np.maximum.at(grid, (b[ok], a[ok]), code[ok])
        return grid

    def share(self, grid, km):
        """住んでいる所のうち鐘が届く所の割合を、まわり km でならす (0〜1)。"""
        radius = km / 111.32 * self.ky

        def spread(on):
            im = Image.fromarray((on * 255).astype("uint8"))
            return np.asarray(im.filter(ImageFilter.GaussianBlur(radius)), np.float32)

        return spread(grid == 2) / np.maximum(spread(grid > 0), 1)

    def shrink(self, im):
        return im.resize((self.size[0] // SCALE, self.size[1] // SCALE), LANCZOS)


def fill(im, where, color):
    im.paste(color, (0, 0), Image.fromarray((where * 255).astype("uint8")))


def archive():
    """東京の同じ範囲で、寺の場所と、計算で鐘が届かない所 (朱) を上下に比べる。"""
    im = paper("除夜の鐘が", "届かぬ街")
    d = ImageDraw.Draw(im)
    view = View((774, 306), 139.66, 35.69, 0.60)
    grid = view.reach()
    temples = Image.new("RGB", view.size, "#b4bcb6")
    fill(temples, grid > 0, "#f6f0df")
    bell = temples.copy()
    fill(bell, grid == 1, RED)
    t = data("joya_gsi_temples.npz")
    dot = ImageDraw.Draw(temples)
    for x, y in zip(*view.xy(t["lon"], t["lat"])):
        dot.ellipse((x - 7, y - 7, x + 7, y + 7), fill=INK)
    for y, panel, label, width in (
        (46, temples, "東京周辺の寺", 236),
        (367, bell, "鐘が届かぬ所　計算", 332),
    ):
        im.paste(view.shrink(panel), (458, y))
        d.rectangle((458, y, 1231, y + 305), outline=INK, width=2)
        d.rectangle((458, y, 458 + width, y + 54), fill=INK)
        text(im, 474, y + 10, label, 32, "white", SANS)
    return im


def observation():
    """関東の夜を、計算で鐘が届く所の割合が高いほど明るく灯す。"""
    view = View(SIZE, 139.42, 35.66, 1.75)
    grid = view.reach()
    share = np.clip((view.share(grid, 1.6) - 0.25) / 0.6, 0, 1)[..., None]
    dark, warm, white = (np.array(c) for c in ([80, 70, 88], [226, 96, 70], [255, 240, 228]))
    lit = np.where(
        share < 0.5,
        dark + (warm - dark) * share * 2,
        warm + (white - warm) * (share * 2 - 1),
    )
    night = Image.fromarray(np.where((grid > 0)[..., None], lit, 17).astype("uint8"))
    im = fade(view.shrink(night))
    text(im, 51, 49, "地理異変探索室　／　関東の大みそか", 30, "white", SANS)
    text(im, 43, 149, "除夜の鐘", 122, "white")
    text(im, 43, 297, "あなたの街に", 92, "white")
    text(im, 39, 420, "届く？", 145, "#ff6452")
    stamp(im, centre=(101, 633), size=95, color=(243, 63, 47))
    return im


def mystery():
    """大みそかの鐘の写真で、日本人の何割に聞こえるかを問う。"""
    with Image.open(PHOTO) as source:
        photo = source.convert("RGB")
    # 縦長の写真から、鐘の胴と縁、下の綱までを横長に切り抜く。綱の下に並ぶ人の顔は入れない。
    photo = photo.resize((1280, round(photo.height * 1280 / photo.width)), LANCZOS)
    photo = photo.crop((0, PHOTO_TOP, 1280, PHOTO_TOP + 545))
    photo = ImageEnhance.Brightness(photo).enhance(1.35)
    # 電球の照明の黄色かぶりを抜き、青銅の灰緑に戻す。
    balance = np.asarray(photo, np.float32) * [0.96, 0.97, 1.32]
    photo = Image.fromarray(np.clip(balance, 0, 255).astype("uint8"))
    photo = ImageEnhance.Color(photo).enhance(0.7)
    # 見出しの下から写真が始まるように、鐘の上の梁だけを白へ溶かす。
    alpha = np.broadcast_to(np.clip((np.arange(545)[:, None] - 30) * 3, 0, 255), (545, 1280))
    mask = Image.fromarray(alpha.astype("uint8"))
    base = Image.new("RGB", SIZE, "#fbfaf4")
    base.paste(photo, (0, 175), mask)
    im = bright(base, "大みそかの除夜の鐘")
    text(im, 57, 118, "日本人の", 88, INK, SANS)
    text(im, 412, 98, "何割", 130, RED, SANS)
    text(im, 684, 118, "に聞こえる？", 88, INK, SANS)
    return im


def render(root):
    save_set(
        root / "2026-12-30-joya-no-kane/thumbnails/v5",
        (archive(), observation(), mystery()),
    )


if __name__ == "__main__":
    render(ROOT / "projects/_release/2026-12")
