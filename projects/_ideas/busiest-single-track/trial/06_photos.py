"""2 本目の場所が見える所の空中写真 (地理院タイル 全国最新写真) を並べる。

手順: リポジトリの根で (systemd-run で囲む) python3 06_photos.py。タイルは 1 枚ずつ取り、手元に残す。
"""
import io, math, os, time, urllib.request
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
C = Path("tmp/.cache/busiest-single-track/gsi"); C.mkdir(exist_ok=True); O = Path(__file__).resolve().parent / "out"; Z = 18
P = [("京成千原線 学園前駅 (千葉市)", 35.55982, 140.15828), ("京急久里浜線 三崎口駅の手前 (三浦市)", 35.1797, 139.6352), ("愛知環状鉄道 大門駅 (岡崎市)", 34.98229, 137.15494), ("西武新宿線 本川越駅の手前 (川越市)", 35.9113, 139.4801)]
F = lambda s: ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", s)
def tile(x, y):
    p = C / f"{Z}_{x}_{y}.jpg"
    if not p.exists():
        r = urllib.request.Request(f"https://cyberjapandata.gsi.go.jp/xyz/seamlessphoto/{Z}/{x}/{y}.jpg", headers={"User-Agent": "Mozilla/5.0"}); p.write_bytes(urllib.request.urlopen(r, timeout=30).read()); time.sleep(.3)
    return Image.open(p).convert("RGB")
W, H = 954, 500; out = Image.new("RGB", (1920, 1080), "#f7f5ef")
for i, (n, la, lo) in enumerate(P):
    k = 2 ** Z * 256; cx = (lo + 180) / 360 * k; cy = (1 - math.asinh(math.tan(math.radians(la))) / math.pi) / 2 * k; x0, y0 = int(cx - W / 2), int(cy - H / 2); im = Image.new("RGB", (W, H))
    for tx in range(x0 // 256, (x0 + W) // 256 + 1):
        for ty in range(y0 // 256, (y0 + H) // 256 + 1): im.paste(tile(tx, ty), (tx * 256 - x0, ty * 256 - y0))
    d = ImageDraw.Draw(im); d.rectangle([0, 0, d.textlength(n, F(30)) + 28, 50], fill="#22262b"); d.text((14, 5), n, font=F(30), fill="white"); s = 50 / (156543.03392 * math.cos(math.radians(la)) / 2 ** Z)
    d.rectangle([W - 24 - s, H - 24, W - 24, H - 16], fill="white"); d.text((W - 24 - s, H - 58), "50 m", font=F(24), fill="white"); out.paste(im, ((i % 2) * 966, (i // 2) * 512))
ImageDraw.Draw(out).text((16, 1030), "出典: 国土地理院ウェブサイト 地理院タイル (全国最新写真 シームレス) を加工して作成", font=F(26), fill="#22262b")
out.resize((1600, 900), Image.LANCZOS).quantize(128).save(O / "spare_space_photos.png", optimize=True); print(os.path.getsize(O / "spare_space_photos.png") // 1024, "KB")
