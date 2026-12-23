"""地理院タイルを 1 枚ずつ順に取り、中心と幅 (m) を指定して切り出す。

ほかのスクリプトから読み込んで使う。取った物は tmp/.cache/giant-factory-sites-today/tiles/ に残る。
並列では取らない。前の取得から 0.05 秒あける。
"""
import math
import time
import urllib.error
import urllib.request
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[4]
CACHE = ROOT / "tmp/.cache/giant-factory-sites-today/tiles"
URL = "https://cyberjapandata.gsi.go.jp/xyz/{layer}/{z}/{x}/{y}.{ext}"
EXT = {"ort_USA10": "png", "ort_old10": "png", "ort_riku10": "png", "ort_1928": "png",
       "std": "png", "pale": "png"}


def to_px(lon, lat, z):
    n = 256 * 2 ** z
    s = math.sin(math.radians(lat))
    return (lon + 180) / 360 * n, (0.5 - math.log((1 + s) / (1 - s)) / (4 * math.pi)) * n


def to_lonlat(px, py, z):
    n = 256 * 2 ** z
    return px / n * 360 - 180, math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * py / n))))


def tile(layer, z, x, y):
    ext = EXT.get(layer, "jpg")
    path = CACHE / layer / str(z) / f"{x}_{y}.{ext}"
    none = path.with_suffix(".none")
    if none.exists():
        return None
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        time.sleep(0.05)
        req = urllib.request.Request(URL.format(layer=layer, z=z, x=x, y=y, ext=ext),
                                     headers={"User-Agent": "geo-research/1.0"})
        for i in range(6):
            try:
                path.write_bytes(urllib.request.urlopen(req, timeout=30).read())
                break
            except urllib.error.HTTPError as e:
                if e.code != 404:
                    raise
                none.touch()
                return None
            except urllib.error.URLError:
                time.sleep(10 * (i + 1))
        else:
            raise SystemExit(f"取れない {layer} {z} {x} {y}")
    return Image.open(path).convert("RGBA")


def crop(layer, lon, lat, width_m, size=800, z=16):
    """中心 (lon, lat)、横幅 width_m の正方形を size px で返す。無い所は灰色。"""
    m_px = 40075016.686 * math.cos(math.radians(lat)) / (256 * 2 ** z)
    w = width_m / m_px
    cx, cy = to_px(lon, lat, z)
    x0, y0 = cx - w / 2, cy - w / 2
    tx0, ty0 = int(x0 // 256), int(y0 // 256)
    tx1, ty1 = int((x0 + w) // 256), int((y0 + w) // 256)
    big = Image.new("RGBA", ((tx1 - tx0 + 1) * 256, (ty1 - ty0 + 1) * 256), (120, 120, 120, 255))
    got = 0
    for x in range(tx0, tx1 + 1):
        for y in range(ty0, ty1 + 1):
            t = tile(layer, z, x, y)
            if t:
                got += 1
                big.alpha_composite(t, ((x - tx0) * 256, (y - ty0) * 256))
    ox, oy = x0 - tx0 * 256, y0 - ty0 * 256
    out = big.crop((round(ox), round(oy), round(ox + w), round(oy + w)))
    return out.convert("RGB").resize((size, size), Image.LANCZOS), got
