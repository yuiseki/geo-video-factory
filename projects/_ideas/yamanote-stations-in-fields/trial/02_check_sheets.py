"""確認用の並べ図。原図の画像と点データの突き合わせ、1909 年ごろの地図 (今昔マップ、確認だけに使用) の読み取りに使う。

01_landuse.py の手順のあと、次を置いて実行する。出力は tmp/.cache の中だけに置き、リポジトリには入れない。
- maps/rapid.tif: boiledorange73.sakura.ne.jp の cog-kanto_rapid-3857.tif を gdal_translate -projwin で切ったもの (CC BY)
- kj/2man、kj/00: 今昔マップ on the web のタイル z15 ({x}_{y}.png、y は北から)
"""
import importlib, math, sys
from pathlib import Path
import numpy as np, rasterio
from PIL import Image, ImageDraw, ImageFont
import subprocess
sys.dont_write_bytecode = True
FONT = subprocess.run(["fc-match", "-f", "%{file}", "Noto Sans CJK JP:weight=210"], capture_output=True, text=True).stdout
sys.path.insert(0, str(Path(__file__).parent))
L = importlib.import_module("01_landuse")
F = ImageFont.truetype(FONT, 22)
f = ImageFont.truetype(FONT, 11)
R = 6378137
merc = lambda lo, la: (math.radians(lo) * R, math.log(math.tan(math.pi / 4 + math.radians(la) / 2)) * R)
KS = 1 / math.cos(math.radians(35.68))
COL = {"田": "#1f6fd6", "畑": "#c06000", "林": "#008a30", "草": "#90a000", "町": "#d00020", "水": "#00a0c0", "崖": "#555555"}


def rapid(cx, cy, h, px):
    with rasterio.open(L.CACHE / "maps/rapid.tif") as d:
        w = d.window(cx - h, cy - h, cx + h, cy + h)
        return Image.fromarray(np.moveaxis(d.read(window=w, boundless=True), 0, 2)).resize((px, px), 3)


def kj(period, cx, cy, h, px):
    n = 2 ** 15; W = 2 * math.pi * R
    tx = lambda x: (x + W / 2) / W * n * 256
    ty = lambda y: (W / 2 - y) / W * n * 256
    x0, x1, y0, y1 = tx(cx - h), tx(cx + h), ty(cy + h), ty(cy - h)
    a, b, c, e = int(x0 // 256), int(x1 // 256), int(y0 // 256), int(y1 // 256)
    im = Image.new("RGB", ((b - a + 1) * 256, (e - c + 1) * 256), "white")
    for x in range(a, b + 1):
        for y in range(c, e + 1):
            p = L.CACHE / f"kj/{period}/{x}_{y}.png"
            if p.exists():
                im.paste(Image.open(p).convert("RGB"), ((x - a) * 256, (y - c) * 256))
    return im.crop((int(x0 - a * 256), int(y0 - c * 256), int(x1 - a * 256), int(y1 - c * 256))).resize((px, px), 3)


def main(names, out, period="2man", px=620, step=200):
    pts, pos = L.load_points(), L.load_stations()
    sheet = Image.new("RGB", (px * 2, px * len(names)), "white")
    for i, n in enumerate(names):
        cx, cy = merc(*pos[n]); h = 560 * KS
        for j, im in enumerate((rapid(cx, cy, h, px), kj(period, cx, cy, h, px))):
            d = ImageDraw.Draw(im); q = lambda x, y: ((x - cx + h) / 2 / h * px, (cy + h - y) / 2 / h * px)
            r = 500 * KS / 2 / h * px
            d.ellipse((px / 2 - r, px / 2 - r, px / 2 + r, px / 2 + r), outline="magenta", width=3)
            if j == 0:
                for x, y, c in pts:
                    if math.hypot((x - pos[n][0]) * L.KX, (y - pos[n][1]) * L.KY) <= 500:
                        a, b = q(*merc(x, y)); d.ellipse((a - 5, b - 5, a + 5, b + 5), fill=COL[L.GROUP[c]], outline="white")
            else:
                k = 0
                for gy in range(400, -401, -step):
                    for gx in range(-400, 401, step):
                        if math.hypot(gx, gy) <= 500:
                            a, b = q(cx + gx * KS, cy + gy * KS); k += 1
                            d.ellipse((a - 4, b - 4, a + 4, b + 4), outline="red", width=2); d.text((a + 4, b - 14), str(k), fill="red", font=f)
            d.rectangle((0, 0, 190, 30), fill="white"); d.text((4, 0), n + (" 1880頃" if j == 0 else " " + period), fill="black", font=F)
            sheet.paste(im, (j * px, i * px))
    sheet.save(out)


if __name__ == "__main__":
    o = L.CACHE / "check"; o.mkdir(exist_ok=True)
    g = [["日暮里", "田端"], ["駒込", "巣鴨"], ["大塚", "池袋"], ["高田馬場", "新大久保"], ["代々木", "原宿"], ["恵比寿", "五反田"], ["大崎", "目白"], ["新宿", "渋谷"], ["目黒", "品川"], ["東京", "上野"], ["鶯谷", "有楽町"]]
    for i, a in enumerate(g):
        main(a, o / f"{i:02d}_2man.png")
    main(["駒込", "高田馬場"], o / "20_00.png", "00"); main(["新大久保", "五反田"], o / "21_00.png", "00")
