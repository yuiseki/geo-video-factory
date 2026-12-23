"""地理院 dem_png のタイルを読んで、緯度と経度から標高 (m) を返す小さな道具。海と値の無い所は 0。"""
import io, math
from pathlib import Path
import numpy as np
from PIL import Image
CACHE = Path(__file__).resolve().parents[4] / 'tmp/.cache/gsi/dem_png'
class Dem:
    def __init__(s, z): s.z = z; s.t = {}; s.missing = set()
    def tile(s, x, y):
        if (x, y) not in s.t:
            p = CACHE / str(s.z) / str(x) / f'{y}.png'; h = np.zeros((256, 256), np.float32)
            if not p.exists(): s.missing.add((x, y))
            elif p.stat().st_size:
                a = np.asarray(Image.open(io.BytesIO(p.read_bytes())).convert('RGB')).astype(np.int64)
                raw = (a[..., 0] << 16) | (a[..., 1] << 8) | a[..., 2]
                h = np.where(raw < 2 ** 23, raw, raw - 2 ** 24) * 0.01; h[raw == 2 ** 23] = 0; h = np.maximum(h, 0).astype(np.float32)
            s.t[x, y] = h
        return s.t[x, y]
    def h(s, lon, lat):
        n = 2 ** s.z; X = (lon + 180) / 360 * n * 256; Y = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n * 256
        return float(s.tile(int(X) // 256, int(Y) // 256)[int(Y) % 256, int(X) % 256])
