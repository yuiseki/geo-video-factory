"""団地ができる前、できた後、今の空中写真を並べる。再現: python3 projects/_ideas/largest-in-the-orient-danchi/trial/05_before_after.py

写真: 地理院タイル。ort_USA10 (1945 から 1950 年)、ort_old10 (1961 から 1969 年)、gazo1 (1974 から 1978 年)、seamlessphoto (近年。撮った年は場所で違い、草加松原は建替えの途中)。
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from sites import SITES
from tiles import crop

F = lambda s: ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", s)
D = {s[0]: s for s in SITES}
Y = {"ort_USA10": "1945から50年", "ort_old10": "1961から69年", "gazo1": "1974から78年", "seamlessphoto": "近年"}
J = [("草加松原団地", ["ort_old10", "gazo1", "seamlessphoto"], "水田"), ("高島平団地", ["ort_USA10", "gazo1", "seamlessphoto"], "水田"),
     ("花見川団地", ["ort_old10", "gazo1", "seamlessphoto"], "畑と林"), ("桐ケ丘と赤羽台の団地", ["ort_USA10", "gazo1", "seamlessphoto"], "軍の施設")]
W = 636
for k, (n, ls, was) in enumerate(J):
    im = Image.new("RGB", (1920, 720), "#f4f1ea"); d = ImageDraw.Draw(im)
    d.text((8, 4), f"{n}  建つ前は{was}", font=F(36), fill="#222")
    for i, l in enumerate(ls):
        s = D[n]; c, r = crop(l, s[2], s[3], 1700, W, 16); print(n, l, round(r, 3))
        x = 2 + i * (W + 4); im.paste(c.convert("RGB"), (x, 56)); d.rectangle((x, 56, x + 250, 100), fill="#222")
        d.text((x + 8, 58), Y[l], font=F(28), fill="white")
    d.text((1912, 694), "1 辺 1.7 km  写真: 国土地理院 (地理院タイル)", font=F(18), fill="#444", anchor="ra")
    im.save(Path(__file__).parent / f"out/before-after-{['soka', 'takashimadaira', 'hanamigawa', 'akabane'][k]}.png")
