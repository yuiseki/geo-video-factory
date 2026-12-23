"""記録を持った団地とみさと団地を、同じ縮尺の空中写真で並べる (1 辺 1.8 km)。

再現: python3 projects/_ideas/largest-in-the-orient-danchi/trial/04_same_scale.py
写真: 地理院タイル gazo1 (1974 から 1978 年)。写真ごとに色が違うので、白黒に直して明るさをそろえる。
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps
from sites import SITES
from tiles import crop

F = lambda s: ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", s)
W, M = 470, 1800
N = ["香里団地", "常盤平団地", "草加松原団地", "武里団地", "花見川団地", "高島平団地", "みさと団地", "ひばりが丘団地"]
D = {s[0]: s for s in SITES}
im = Image.new("RGB", (1920, 1080), "#f4f1ea"); d = ImageDraw.Draw(im)
d.text((12, 4), "同じ縮尺で並べた「東洋一」の団地  1974 から 1978 年の空中写真", font=F(34), fill="#222")
for i, n in enumerate(N):
    s = D[n]; c, r = crop("gazo1", s[2], s[3], M, W, 16); print(n, round(r, 3))
    x, y = 8 + (i % 4) * (W + 8), 60 + (i // 4) * (W + 32)
    im.paste(ImageOps.autocontrast(ImageOps.equalize(c.convert("L")).point(lambda v: 40 + v * .8), 1).convert("RGB"), (x, y))
    d.rectangle((x, y, x + W, y + 48), fill="#c8321e" if i < 6 else "#2c4f73")
    d.text((x + 8, y + 3), f"{n}  {s[5]:,}戸", font=F(30), fill="white")
p = W * 500 / M
d.line((20, 1064, 20 + p, 1064), fill="#222", width=6); d.text((30 + p, 1046), "500 m", font=F(22), fill="#222")
d.text((1912, 1046), "赤: 戸数で日本一になった団地 (香里と常盤平は数え方しだい)  青: 日本一だった証拠が無い団地  写真: 国土地理院 (地理院タイルを加工)", font=F(18), fill="#444", anchor="ra")
im.save(Path(__file__).parent / "out/same-scale.png")
