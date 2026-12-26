"""1月3日の長編 (ぐるっと1周できる鉄道は、日本にいくつある？) の v5.1 サムネイル。

本編の計算済みのデータ (tmp/.cache/loop-railways-render/) から描く。数える答えと、輪にならなかった街の名前は書かない。
使い方: python3 scripts/v51_jan03.py
"""
import importlib.util
import sys

import thumbnail_v51 as v51
from PIL import Image, ImageEnhance, ImageFilter
from v51_dec26_29 import SEA, green, plate

INK, RED = v51.INK, v51.RED
LINE = (226, 32, 20)
SLUG = "2026-12/2026-12-30-loop-railways"
COMMON = v51.ROOT / "projects/2026/12/26/loop-railways/body/common.py"


def common():
    spec = importlib.util.spec_from_file_location("loop_common", COMMON)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


C = common()


def tokyo(cam, midpoint=60):
    im = C.shot("tokyo", cam, edge=False)
    sea = im.convert("L").filter(ImageFilter.MedianFilter(5)).point(lambda v: 255 if v < 30 else 0)  # 下絵の海は、陸より暗い一色
    return Image.composite(Image.new("RGB", im.size, SEA), green(im, midpoint), sea)


def rail(im, pts, col=LINE, w=34):
    C.Pen().line(pts, w + 14).put(im, (255, 255, 255))
    C.Pen().line(pts, w).put(im, col)


def archive():
    """山手線の輪。"""
    cam = C.fit_ring("山手線", (250, 110, 1040, 1020))
    im = tokyo(cam)
    rail(im, C.on(cam, C.ring_pts("山手線")))
    return v51.paper("輪の鉄道", "いくつ？", plate(im))


def observation():
    """2本の線路があるのに、東の端がつながっていない所の空中写真。街の名前は書かない。"""
    K = C.DATA()["plans"]["神戸 市営地下鉄"]
    cam = C.fit(135.140, 34.646, 135.200, 34.703, (1290, 130, 1890, 990))
    im = ImageEnhance.Brightness(C.shot("kobe", cam, edge=False)).enhance(1.25)
    a, b = C.on(cam, K["ring"][: K["split"]]), C.on(cam, K["ring"][K["split"] :])
    for q in (a, b):
        rail(im, q, (255, 60, 42), 28)
    return v51.observe(im, "なぜ輪が", "少ない？")


def mystery():
    """大江戸線の線路。"""
    cam = C.fit(139.625, 35.648, 139.803, 35.766, (330, 400, 1700, 1050))
    im = tokyo(cam)
    rail(im, C.on(cam, C.DATA()["oedo_path"]))
    return v51.ask(im, ("大江戸線", RED), ("は輪？", INK))


def render(root):
    v51.save_set(root / SLUG / "thumbnails/v5.1", (archive(), observation(), mystery()))


if __name__ == "__main__":
    render(v51.ROOT / "projects/_release" if len(sys.argv) < 2 else v51.ROOT / sys.argv[1])
