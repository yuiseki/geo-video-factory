"""代表の島を、国土地理院の年代別の空中写真 3 枚 (1961〜1969 年、1974〜1978 年、最新) で並べる。

タイル: ort_old10 (1961〜1969 年)、gazo1 (1974〜1978 年)、seamlessphoto (最新)。
出典: 地理院タイル (国土地理院)。1 枚ずつ順に、間を空けて取り、<cache_dir>/tiles に置く。無いタイルは灰色にする。
使い方 (リポジトリの根で):
  uv run --no-project --with pillow --with 'numpy<2' python -I projects/_ideas/islands-now-uninhabited/trial/04_photos.py \
    <cache_dir> <出力 PNG> <1 枚の幅 m> "名前,経度,緯度[,幅 m]" ...
"""
import io
import math
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

CACHE, OUT, W0 = Path(sys.argv[1]) / "tiles", Path(sys.argv[2]), float(sys.argv[3])
L = [("ort_old10", "png", "1961〜1969年"), ("gazo1", "jpg", "1974〜1978年"), ("seamlessphoto", "jpg", "最新")]
S, PAD, HEAD = 560, 10, 60
FONT = next(p for p in map(Path, ["/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", "/usr/share/fonts/noto-cjk/NotoSansCJK-Bold.ttc"]) if p.exists())
F = ImageFont.truetype(str(FONT), 34)


def tile(layer, ext, z, x, y):
    p = CACHE / layer / str(z) / str(x) / f"{y}.{ext}"
    if not p.exists():
        p.parent.mkdir(parents=True, exist_ok=True)
        try:
            b = urllib.request.urlopen(f"https://cyberjapandata.gsi.go.jp/xyz/{layer}/{z}/{x}/{y}.{ext}", timeout=30).read()
        except urllib.error.HTTPError as e:
            if e.code != 404:
                raise
            b = b""
        p.write_bytes(b)
        time.sleep(.15)
    b = p.read_bytes()
    return Image.open(io.BytesIO(b)).convert("RGBA") if b else None


def crop(layer, ext, lo, la, width):
    z = min(17, int(math.log2(40075017 * math.cos(math.radians(la)) / 256 / (width / S))) + 1)
    n = 2 ** z * 256
    px = (lo + 180) / 360 * n
    py = (1 - math.asinh(math.tan(math.radians(la))) / math.pi) / 2 * n
    h = width / (40075017 * math.cos(math.radians(la)) / n) / 2
    im = Image.new("RGB", (math.ceil(2 * h), math.ceil(2 * h)), (120, 120, 120))
    for x in range(int((px - h) // 256), int((px + h) // 256) + 1):
        for y in range(int((py - h) // 256), int((py + h) // 256) + 1):
            t = tile(layer, ext, z, x, y)
            if t:
                im.paste(t, (round(x * 256 - px + h), round(y * 256 - py + h)), t)
    return im.resize((S, S), Image.LANCZOS)


isl = [a.split(",") for a in sys.argv[4:]]
sheet = Image.new("RGB", (len(L) * (S + PAD) + PAD, len(isl) * (S + HEAD) + PAD + 44), (16, 24, 32))
d = ImageDraw.Draw(sheet)
for r, a in enumerate(isl):
    w = float(a[3]) if len(a) > 3 else W0
    for c, (layer, ext, yr) in enumerate(L):
        x, y = PAD + c * (S + PAD), r * (S + HEAD)
        d.text((x + 4, y + 8), f"{a[0]}  {yr}", font=F, fill="white")
        sheet.paste(crop(layer, ext, float(a[1]), float(a[2]), w), (x, y + HEAD))
        d.line((x + 20, y + HEAD + S - 20, x + 20 + 200 / w * S, y + HEAD + S - 20), fill="white", width=6)
        d.text((x + 24, y + HEAD + S - 66), "200 m", font=F, fill="white", stroke_width=3, stroke_fill="black")
d.text((PAD, sheet.height - 44), "出典: 地理院タイル (国土地理院) 年代別の写真、全国最新写真", font=ImageFont.truetype(str(FONT), 26), fill="white")
sheet.save(OUT)
print(OUT, sheet.size)
