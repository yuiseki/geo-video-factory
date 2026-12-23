"""島の空中写真を同じ縮尺で並べる。1 枚の PNG は 1 MB 以下に減色する。

写真: 国土地理院 地理院タイル。seamlessphoto (最新)、ort_old10 (1961〜1969 年)、gazo1 (1974〜1978 年)。1 枚ずつ順に取り、<cache_dir>/tiles に置く。
使い方 (リポジトリの根で):
  uv run --no-project --with pillow --with 'numpy<2' python -I projects/_ideas/most-crowded-islands/trial/05_photos.py <cache_dir>
出力: out/six_islands.png (6 つの島、いま)、out/then_now.png (3 つの島の 1960 年代といま)
"""
import io, math, sys, time, urllib.error, urllib.request
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

CACHE = Path(sys.argv[1]) / "tiles"; OUT = Path(__file__).resolve().parent / "out"; OUT.mkdir(exist_ok=True)
FONT = next(p for p in ["/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", "/usr/share/fonts/noto-cjk/NotoSansCJK-Bold.ttc"] if Path(p).exists())
F = lambda n: ImageFont.truetype(FONT, n)
S = 520
CR = "出典: 地理院タイル (国土地理院) を加工して作成"


def tile(l, e, z, x, y):
    p = CACHE / l / str(z) / str(x) / f"{y}.{e}"
    if not p.exists():
        p.parent.mkdir(parents=True, exist_ok=True)
        try:
            b = urllib.request.urlopen(f"https://cyberjapandata.gsi.go.jp/xyz/{l}/{z}/{x}/{y}.{e}", timeout=30).read()
        except urllib.error.HTTPError as ex:
            if ex.code != 404:
                raise
            b = b""
        p.write_bytes(b); time.sleep(.15)
    b = p.read_bytes()
    return Image.open(io.BytesIO(b)).convert("RGBA") if b else None


def crop(l, e, lo, la, w):
    z = min(17, int(math.log2(40075017 * math.cos(math.radians(la)) / 256 / (w / S))) + 1); n = 2 ** z * 256
    px, py = (lo + 180) / 360 * n, (1 - math.asinh(math.tan(math.radians(la))) / math.pi) / 2 * n
    h = w / (40075017 * math.cos(math.radians(la)) / n) / 2
    im = Image.new("RGB", (math.ceil(2 * h),) * 2, (120, 120, 120))
    for x in range(int((px - h) // 256), int((px + h) // 256) + 1):
        for y in range(int((py - h) // 256), int((py + h) // 256) + 1):
            t = tile(l, e, z, x, y)
            if t:
                im.paste(t, (round(x * 256 - px + h), round(y * 256 - py + h)), t)
    return im.resize((S, S), Image.LANCZOS)


def sheet(cells, cols, title, name, w):
    rows = math.ceil(len(cells) / cols); P, H = 10, 78
    im = Image.new("RGB", (cols * (S + P) + P, rows * (S + H) + 110), (16, 24, 32)); d = ImageDraw.Draw(im)
    d.text((P, 12), title, font=F(34), fill="white")
    for i, (l, e, lo, la, t1, t2) in enumerate(cells):
        x, y = P + i % cols * (S + P), 66 + i // cols * (S + H)
        im.paste(crop(l, e, lo, la, w), (x, y))
        d.text((x + 4, y + S + 2), t1, font=F(28), fill="white"); d.text((x + 4, y + S + 38), t2, font=F(22), fill=(190, 205, 220))
        k = 500 / w * S; d.rectangle((x + 12, y + S - 20, x + 12 + k, y + S - 14), fill="white"); d.text((x + 14, y + S - 48), "500 m", font=F(20), fill="white", stroke_width=2, stroke_fill="black")
    d.text((P, im.height - 36), CR, font=F(22), fill=(190, 205, 220))
    for q in (160, 112, 80, 56):
        im.quantize(q, dither=Image.Dither.NONE).save(OUT / name, optimize=True)
        if (OUT / name).stat().st_size < 1_000_000:
            break
    print(name, im.size, (OUT / name).stat().st_size)


N = ("seamlessphoto", "jpg"); O = ("ort_old10", "png")
sheet([(*N, 137.0045, 34.7050, "日間賀島 (愛知県)", "2020 年 1,716 人"), (*N, 137.0050, 34.6770, "篠島 (愛知県)", "2020 年 1,518 人"),
       (*N, 134.5110, 34.6475, "坊勢島 (兵庫県)", "2020 年 1,910 人"), (*N, 132.0090, 33.1055, "保戸島 (大分県)", "2020 年 536 人"),
       (*N, 133.5330, 34.1310, "伊吹島 (香川県)", "2020 年 323 人"), (*N, 129.7385, 32.6278, "端島 (長崎県)", "1960 年 約 5,300 人、いまは無人")],
      3, "同じ縮尺で並べた 6 つの島 (最新の空中写真、1 辺 2.2 km)", "six_islands.png", 2200)
c = []
G = ("gazo1", "jpg")
for lo, la, n, l, y, a, b in ((137.0050, 34.6770, "篠島", G, "1974〜1978 年", "1975 年 2,634 人", "2020 年 1,518 人"), (134.5110, 34.6475, "坊勢島", O, "1961〜1969 年", "1970 年 2,525 人", "2020 年 1,910 人")):
    c += [(*l, lo, la, f"{n} {y}", a), (*N, lo, la, n + " 最新", b)]
sheet(c, 2, "昔といまの 2 つの島 (1 辺 2.2 km)", "then_now.png", 2200)
