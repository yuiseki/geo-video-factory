"""モノレールの跡 5 か所の昔と今を、同じ中心と同じ縮尺で並べる。手順は 01_count.py。

左は地理院の年代別の空中写真、右は全国最新写真。右の黄色い線は OSM に残る廃線の線 (姫路と瀬野だけ)。
"""
import json
import math

from PIL import Image, ImageDraw, ImageFont

from tiles import ROOT, crop

OUT = ROOT / "projects/_ideas/vanished-monorails/trial/out"
RAIL = ROOT / "tmp/.cache/vanished-monorails/rail.geojsonseq"
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
S = 930
# 名前: (題, lon, lat, 幅 m, 昔のレイヤ, 昔の時期)
SITES = {
    "dreamland": ("横浜 ドリームランドのまわり", 139.492, 35.386, 1100, "gazo1", "1974〜78 年ごろ"),
    "himeji": ("姫路 大将軍駅のまわり", 134.6850, 34.8280, 620, "gazo1", "1974〜78 年ごろ"),
    "inuyama": ("犬山遊園から動物園", 136.950, 35.391, 1000, "gazo1", "1974〜78 年ごろ"),
    "mukogaoka": ("向ヶ丘遊園の駅から正門", 139.569, 35.6135, 1000, "gazo1", "1974〜78 年ごろ"),
    "seno": ("広島 瀬野のみどり坂", 132.593, 34.427, 1200, "gazo1", "1974〜78 年ごろ"),
}


def rails():
    if not RAIL.exists():
        return
    for line in RAIL.open():
        f = json.loads(line)
        p, g = f["properties"], f["geometry"]
        if p.get("abandoned:railway") == "monorail" and g["type"] in ("LineString", "Polygon"):
            yield g["coordinates"] if g["type"] == "LineString" else g["coordinates"][0]


def main():
    lines = list(rails())
    big, small = ImageFont.truetype(FONT, 46), ImageFont.truetype(FONT, 24)
    for key, (title, lon, lat, w, old, when) in SITES.items():
        im = Image.new("RGB", (1920, 1080), "#10151f")
        d = ImageDraw.Draw(im)
        d.text((24, 14), title, font=big, fill="#f2f4f8")
        for i, (layer, label) in enumerate(((old, when), ("seamlessphoto", "いま"))):
            tile, got = crop(layer, lon, lat, w, S, 17)
            print(key, layer, got)
            if i:
                t = ImageDraw.Draw(tile)
                kx, ky = 111320 * math.cos(math.radians(lat)), 110950
                for c in lines:
                    xy = [((x - lon) * kx / w * S + S / 2, S / 2 - (y - lat) * ky / w * S) for x, y in c]
                    if any(0 <= x <= S and 0 <= y <= S for x, y in xy):
                        t.line(xy, fill="#ffd400", width=5)
            x = 24 + i * (S + 12)
            im.paste(tile, (x, 90))
            d.rectangle((x, 90, x + 40 + d.textlength(label, font=big), 160), fill="#10151f")
            d.text((x + 16, 92), label, font=big, fill="#ffd400")
            d.line((x + 30, 995, x + 30 + 200 / w * S, 995), fill="white", width=8)
            d.text((x + 30, 950), "200 m", font=small, fill="white", stroke_width=3, stroke_fill="black")
        note = "。黄色い線は OpenStreetMap contributors の廃線の線" if key in ("himeji", "seno") else ""
        d.text((24, 1036), "出典: 国土地理院 (地理院タイル) を加工" + note, font=small, fill="#9aa5b8")
        im.save(OUT / f"pair-{key}.png")


main()
