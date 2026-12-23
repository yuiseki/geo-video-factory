"""昔と今の空中写真を並べる。使い方 (リポジトリの根から): python3 projects/_ideas/longest-unfinished-road/trial/06_aerial.py
出典: 国土地理院「地理院タイル」(国土画像情報、年度別写真、全国最新写真) を加工。位置は OSM の道路名と目視。"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import gsi
O = Path(__file__).resolve().parent / "out"; F = lambda s: ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", s)
A = [("西広島バイパス 国道2号 高架の東の端 (広島市)", 34.3875, 132.4365, "74-78", "1974〜78年", 800),
     ("鹿児島北バイパス 国道10号 (鹿児島市)", 31.6060, 130.5685, "74-78", "1974〜78年", 1100),
     ("名豊道路 国道23号 2025年開通の区間 (蒲郡市)", 34.8405, 137.2580, "74-78", "1974〜78年", 1100),
     ("坂城更埴バイパス 国道18号 稲荷山トンネル (千曲市)", 36.5395, 138.1009, "74-78", "1974〜78年", 800)]
W = 400
if __name__ == "__main__":
    im = Image.new("RGB", (W * 4, 2 * (W + 60) + 50), "#10131a"); d = ImageDraw.Draw(im)
    for i, (n, la, lo, l, t, m) in enumerate(A):
        x = i % 2 * W * 2; y = i // 2 * (W + 60)
        d.text((x + 12, y + 12), n, font=F(25), fill="white")
        for k, (lay, s) in enumerate(((l, t), ("now", "いま"))):
            c = gsi.crop(lay, la, lo, m, W - 6, 16 if m > 700 else 17)
            if c: im.paste(c, (x + k * W + 3, y + 60))
            d.text((x + k * W + 14, y + 66), s, font=F(30), fill="#ffff00", stroke_width=4, stroke_fill="black")
    d.text((14, 2 * (W + 60) + 8), "国土地理院の空中写真 (国土画像情報、全国最新写真) を加工。いま は撮影の年が場所ごとに違い、名豊道路は開通前の工事中", font=F(22), fill="#aaa")
    im.quantize(128, dither=0).save(O / "aerial.png", optimize=True)
