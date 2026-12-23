"""地理院タイルを 1 枚ずつ静かに取り、城のまわりの画像につなぐ。01 以降のスクリプトから使う。

保存先: tmp/.cache/castle-moats-today/gsi/<layer>/<z>/<x>/<y>.<ext>
利用条件: 国土地理院コンテンツ利用規約 (出典の表示)。今昔マップのタイルは、画像の保存を断っているので使わない。
"""
import io
import math
import time
import urllib.request
from pathlib import Path

from PIL import Image

REPO = Path(__file__).resolve().parents[4]
CACHE = REPO / 'tmp/.cache/castle-moats-today'
EXT = {'ort_old10': 'png', 'seamlessphoto': 'jpg', 'ort_USA10': 'png'}


def to_px(lat, lon, z):
    n = 256 * 2 ** z
    return ((lon + 180) / 360 * n,
            (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n)


def to_ll(px, py, z):
    n = 256 * 2 ** z
    return (math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * py / n)))), px / n * 360 - 180)


def tile(layer, z, x, y):
    ext = EXT.get(layer, 'png')
    p = CACHE / 'gsi' / layer / str(z) / str(x) / f'{y}.{ext}'
    if not p.exists():
        p.parent.mkdir(parents=True, exist_ok=True)
        try:
            data = urllib.request.urlopen(
                f'https://cyberjapandata.gsi.go.jp/xyz/{layer}/{z}/{x}/{y}.{ext}', timeout=30).read()
        except urllib.error.HTTPError as e:
            if e.code != 404:
                raise
            data = b''
        p.write_bytes(data)
        time.sleep(0.08)
    b = p.read_bytes()
    return Image.open(io.BytesIO(b)).convert('RGBA') if b else None


def mosaic(layer, lat, lon, half_m, z):
    """中心と半分の幅 (m) から、画像と、左上の世界ピクセルを返す。"""
    cx, cy = to_px(lat, lon, z)
    mpp = 156543.03392 * math.cos(math.radians(lat)) / 2 ** z
    h = half_m / mpp
    x0, y0, x1, y1 = int(cx - h), int(cy - h), int(cx + h), int(cy + h)
    im = Image.new('RGBA', (x1 - x0, y1 - y0), (255, 255, 255, 255))
    for tx in range(x0 // 256, x1 // 256 + 1):
        for ty in range(y0 // 256, y1 // 256 + 1):
            t = tile(layer, z, tx, ty)
            if t:
                im.paste(t, (tx * 256 - x0, ty * 256 - y0), t)
    return im, (x0, y0), mpp
