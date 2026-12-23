"""料金所の跡を、昔と今の空中写真で並べる。使い方 (リポジトリの根から): python3 projects/_ideas/toll-roads-now-free/trial/04_tollgates.py
出典: 国土地理院「地理院タイル」(国土画像情報、年度別写真、全国最新写真) を加工。位置は OSM の名前と目視。"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import gsi
O = Path(__file__).resolve().parent / "out"; F = lambda s: ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", s)
A = [("近江大橋 (滋賀)", 34.9969, 135.9107, "74-78", "1974〜78年", 330), ("埼玉大橋 (埼玉)", 36.1190, 139.7513, "84-86", "1984〜86年", 330),
     ("姫路バイパス (兵庫)", 34.7999, 134.7444, "79-83", "1979〜83年", 330), ("磐梯吾妻レークライン (福島)", 37.6664, 140.0957, "74-78", "1974〜78年", 250),
     ("山口宇部道路 (山口)", 34.0163, 131.3299, "2009", "2009年度", 330)]
W = 480; im = Image.new("RGB", (W * 4, 3 * (W + 60)), "#10131a"); d = ImageDraw.Draw(im)
for i, (n, la, lo, l, t, m) in enumerate(A):
    x = i % 2 * W * 2; y = i // 2 * (W + 60)
    d.text((x + 12, y + 8), n, font=F(32), fill="white")
    for k, (lay, s) in enumerate(((l, t), ("now", "いま"))):
        c = gsi.crop(lay, la, lo, m, W - 6)
        if c: im.paste(c, (x + k * W + 3, y + 60))
        d.text((x + k * W + 14, y + 66), s, font=F(30), fill="#ffff00", stroke_width=4, stroke_fill="black")
d.text((W * 2 + 20, 2 * (W + 60) + 420), "国土地理院の空中写真を加工\n(国土画像情報、年度別写真、全国最新写真)", font=F(30), fill="#aaa")
im.save(O / "tollgates.png")
