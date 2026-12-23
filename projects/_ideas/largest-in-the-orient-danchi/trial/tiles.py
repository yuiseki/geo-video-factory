"""地理院タイルを 1 枚ずつ、0.4 秒あけて取り、手元に残す。出典: 国土地理院 (地理院タイル)。"""
import io, math, os, sys, time, urllib.request
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[4]
CACHE = ROOT / "tmp/.cache/largest-in-the-orient-danchi/tiles"
EXT = {"seamlessphoto": "jpg", "gazo1": "jpg", "ort_old10": "png", "ort_USA10": "png"}


def tile(layer, z, x, y):
    p = CACHE / layer / str(z) / str(x) / f"{y}.{EXT[layer]}"
    if not p.exists():
        p.parent.mkdir(parents=True, exist_ok=True)
        url = f"https://cyberjapandata.gsi.go.jp/xyz/{layer}/{z}/{x}/{y}.{EXT[layer]}"
        try:
            b = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=30).read()
        except urllib.error.HTTPError as e:
            if e.code != 404:
                raise
            b = b""
        p.write_bytes(b)
        time.sleep(0.4)
    b = p.read_bytes()
    return Image.open(io.BytesIO(b)).convert("RGBA") if b else None


def crop(layer, lon, lat, metres, px, z=16):
    """中心から一辺 metres の正方形を px 四方で返す。2 つ目の値は、写真が埋まった割合。"""
    n = 2 ** z * 256
    cx = (lon + 180) / 360 * n
    cy = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n
    h = metres / (40075016.686 * math.cos(math.radians(lat)) / n) / 2
    x0, y0, x1, y1 = (int(v // 256) for v in (cx - h, cy - h, cx + h, cy + h))
    im = Image.new("RGBA", ((x1 - x0 + 1) * 256, (y1 - y0 + 1) * 256), (0, 0, 0, 0))
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            t = tile(layer, z, x, y)
            if t:
                im.paste(t, ((x - x0) * 256, (y - y0) * 256))
    box = (cx - h - x0 * 256, cy - h - y0 * 256, cx + h - x0 * 256, cy + h - y0 * 256)
    im = im.crop(tuple(round(v) for v in box)).resize((px, px), Image.LANCZOS)
    a = im.getchannel("A").histogram()
    return im, sum(a[128:]) / (px * px)
