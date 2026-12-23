"""代表の 8 か所で、昔と今の空中写真を、同じ中心、同じ縮尺で並べた PNG を作る。

昔の滑走路の帯 (幅 60 m) を黄色の線で両方に描く。写真は地理院タイル。
既定の写真のほかに、並べる幅 (m) を場所ごとに決めている。
"""
import csv
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from tiles import crop

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc"
PICK = {  # 名前: (ファイル名, 昔の写真, 昔の年代, 幅 m, 見出し)
    "大分": ("oita", "ort_old10", "1960年代", 1900, "旧大分空港: 滑走路のすぐ横を、いまは川が平行に流れる"),
    "熊本": ("kumamoto", "ort_old10", "1960年代", 1900, "旧熊本空港: 滑走路の向きの道と、病院と大学が並ぶ"),
    "高松": ("takamatsu", "gazo1", "1970年代", 1900, "旧高松空港: 滑走路の帯が、図書館と大学と研究所の街区に"),
    "鹿児島": ("kagoshima", "ort_old10", "1960年代", 2300, "旧鹿児島空港: 滑走路の向きに団地と大通りがそろう"),
    "広島": ("hiroshima", "gazo1", "1970年代", 2400, "旧広島空港: 川沿いの帯に、いまは工場と遊歩道"),
    "北九州": ("kitakyushu", "gazo1", "1970年代", 2200, "旧北九州空港: 滑走路の帯が、そのまま産業団地に"),
    "女満別": ("memanbetsu", "gazo1", "1970年代", 2100, "旧女満別空港: 滑走路の直線が、自動車の試験場に"),
    "読谷": ("yomitan", "gazo1", "1970年代", 2700, "読谷の飛行場の跡: 滑走路のそばを国道58号が通る"),
}
S = 940


def main():
    OUT.mkdir(exist_ok=True)
    rows = {r["name"]: r for r in csv.DictReader((HERE.parent / "research/runways.csv").open())}
    for name, (fn, layer, era, w, title) in PICK.items():
        r = rows[name]
        x1, y1, x2, y2 = (float(r[k]) for k in ("lon1", "lat1", "lon2", "lat2"))
        lon, lat = (x1 + x2) / 2, (y1 + y2) / 2
        kx, ky = 111320 * math.cos(math.radians(lat)), 110950
        b = math.radians(float(r["bearing"]))
        nx, ny = math.cos(b), -math.sin(b)
        quad = []
        for x, y, sgn in ((x1, y1, 1), (x2, y2, 1), (x2, y2, -1), (x1, y1, -1)):
            mx, my = (x - lon) * kx + sgn * 30 * nx, (y - lat) * ky + sgn * 30 * ny
            quad.append((S / 2 + mx / w * S, S / 2 - my / w * S))
        im = Image.new("RGB", (1920, 1080), (16, 20, 28))
        d = ImageDraw.Draw(im)
        for i, (lay, lab) in enumerate(((layer, era), ("seamlessphoto", "いま"))):
            p, got = crop(lay, lon, lat, w, S, 17)
            q = ImageDraw.Draw(p)
            q.line(quad + quad[:1], fill=(255, 225, 60), width=4)
            x0 = 13 + i * 954
            im.paste(p, (x0, 84))
            d.rectangle((x0, 84, x0 + 190, 140), fill=(16, 20, 28))
            d.text((x0 + 14, 88), lab, font=ImageFont.truetype(FONT, 36), fill="white")
            bar = 500 / w * S
            d.line((x0 + 30, 84 + S - 40, x0 + 30 + bar, 84 + S - 40), fill="white", width=8)
            d.text((x0 + 30, 84 + S - 90), "500 m", font=ImageFont.truetype(FONT, 32), fill="white", stroke_width=3, stroke_fill="black")
        d.text((20, 14), title, font=ImageFont.truetype(FONT, 44), fill="white")
        d.text((20, 1034), "黄色: 昔の滑走路の位置 (空中写真からの読み取り)    写真: 国土地理院 地理院タイル (空中写真) を加工", font=ImageFont.truetype(FONT, 26), fill=(190, 195, 205))
        im.save(OUT / f"pair-{fn}.png")
        print(fn)


if __name__ == "__main__":
    main()
