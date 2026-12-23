"""地理院タイルの空中写真を集めて 1 枚にする。1 枚ずつ間をあけて取り、cache/tiles に置く。

層: seamlessphoto (いま)、gazo4 (1988〜1990)、gazo3 (1984〜1986)、gazo2 (1979〜1983)、gazo1 (1974〜1978)、ort_old10 (1961〜1969)、ort_USA10 (1945〜1950)
出典の書き方: 国土地理院「地理院タイル (年度別空中写真)」を加工
"""
import io, math, time, urllib.request, urllib.error
from pathlib import Path
from PIL import Image
REPO = Path(__file__).resolve().parents[4]; D = REPO / 'tmp/.cache/vanished-ski-resorts/tiles'
EXT = dict(ort_old10='png', ort_USA10='png', std='png', ort_riku10='png')


def tile(layer, z, x, y):
    p = D / f'{layer}/{z}/{x}/{y}'
    if not p.exists():
        try: b = urllib.request.urlopen(urllib.request.Request(f'https://cyberjapandata.gsi.go.jp/xyz/{layer}/{z}/{x}/{y}.{EXT.get(layer, "jpg")}', headers={'User-Agent': 'geo-video-factory/1.0'}), timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code != 404: raise
            b = b''
        p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(b); time.sleep(.08)
    b = p.read_bytes()
    return Image.open(io.BytesIO(b)).convert('RGBA') if b else None


def mosaic(layer, lat, lon, half_m, size, z=16):
    """中心から東西南北に half_m の正方形を size 画素で返す。(画像, 写っている割合)"""
    while z > 13:
        n = 256 * 2 ** z; m = 40075016.686 * math.cos(math.radians(lat)) / n; k = half_m / m
        cx = (lon + 180) / 360 * n; cy = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n
        x0, y0, x1, y1 = cx - k, cy - k, cx + k, cy + k
        if 2 * k > size * 1.8: z -= 1; continue
        break
    o = Image.new('RGBA', (int(x1 // 256 - x0 // 256 + 1) * 256, int(y1 // 256 - y0 // 256 + 1) * 256))
    for tx in range(int(x0 // 256), int(x1 // 256) + 1):
        for ty in range(int(y0 // 256), int(y1 // 256) + 1):
            t = tile(layer, z, tx, ty)
            if t: o.paste(t, (int(tx - x0 // 256) * 256, int(ty - y0 // 256) * 256))
    o = o.crop((int(x0 % 256), int(y0 % 256), int(x0 % 256 + 2 * k), int(y0 % 256 + 2 * k)))
    a = o.split()[3]; cov = sum(a.histogram()[128:]) / (o.width * o.height)
    b = Image.new('RGB', o.size, (40, 40, 40)); b.paste(o, mask=a)
    return b.resize((size, size), Image.LANCZOS), cov
