"""6 か所の跡地で、年代別の空中写真を同じ中心、同じ縮尺 (横 600 m) で 3 枚並べる。

黄色の線は、いちばん古い写真で読み取った塀か街区の外側。同じ緯度経度で 3 枚に描く。
いま使われている施設が写る所は選ばない。
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from tiles import crop

OUT = Path(__file__).resolve().parent / "out"
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc"
USA, OLD, G1, NOW = ("ort_USA10", "1945-50年"), ("ort_old10", "1961-69年"), ("gazo1", "1974-78年"), ("seamlessphoto", "最近")
# 緯度、経度、写真、見出し、外側の角 (横 600 m を 800 px とした読み取り)
PICK = {
    "nagoya": (35.1586, 136.9308, (USA, OLD, NOW), "名古屋: 扇の形の刑務所が、吹上公園と100m道路に", [(270, 150), (640, 310), (470, 690), (110, 510)]),
    "kobe": (34.6866, 135.1628, (OLD, G1, NOW), "神戸: 刑務所が去って約80年、四角い敷地が街に残る", [(262, 312), (522, 305), (535, 555), (278, 572)]),
    "kanazawa": (36.5555, 136.6770, (OLD, G1, NOW), "金沢: 塀の中が、美術の大学になった", [(335, 235), (565, 245), (560, 590), (300, 560)]),
    "miyazaki": (31.9133, 131.4345, (OLD, G1, NOW), "宮崎: 駅の隣の刑務所が、公園と科学館に", [(245, 275), (545, 275), (545, 500), (245, 500)]),
    "okayama": (34.6449, 133.9290, (OLD, G1, NOW), "岡山: 川のそばの刑務所が、図書館と公園に", [(265, 297), (535, 297), (560, 400), (530, 495), (245, 497)]),
    "kagoshima": (31.6017, 130.5358, (OLD, G1, NOW), "鹿児島: 石の刑務所が、丸い体育館に", [(200, 390), (470, 285), (600, 510), (300, 635)]),
}
S = 624


def main():
    OUT.mkdir(exist_ok=True)
    f = lambda n: ImageFont.truetype(FONT, n)
    for name, (la, lo, layers, title, quad) in PICK.items():
        im = Image.new("RGB", (1920, 800), (16, 20, 28))
        d = ImageDraw.Draw(im)
        d.text((20, 18), title, font=f(46), fill="white")
        for i, (layer, era) in enumerate(layers):
            p, got = crop(layer, lo, la, 600, S, 17)
            assert got, (name, layer)
            q = [(x * S / 800, y * S / 800) for x, y in quad]
            ImageDraw.Draw(p).line(q + q[:1], fill=(255, 225, 60), width=4)
            x0 = 12 + i * 636
            im.paste(p, (x0, 100))
            d.rectangle((x0, 100, x0 + 200, 150), fill=(16, 20, 28))
            d.text((x0 + 10, 102), era, font=f(32), fill="white")
            d.line((x0 + 20, 700, x0 + 20 + S / 6, 700), fill="white", width=7)
            d.text((x0 + 20, 656), "100 m", font=f(26), fill="white", stroke_width=3, stroke_fill="black")
        d.text((20, 744), "黄色: 昔の塀や敷地の外側 (空中写真からの読み取り)    写真: 国土地理院 地理院タイル (空中写真) を加工", font=f(24), fill=(190, 195, 205))
        im.save(OUT / f"pair-{name}.png")


if __name__ == "__main__":
    main()
