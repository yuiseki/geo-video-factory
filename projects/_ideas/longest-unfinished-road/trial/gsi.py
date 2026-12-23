"""国土地理院タイル (空中写真) を 1 枚ずつ取り、中心の周りを切り出す部品。
取得した物は tmp/.cache/longest-unfinished-road/gsi に残し、同じ物は 2 度取らない。
出典の表示: 国土地理院「地理院タイル (全国最新写真、年度別写真、国土画像情報)」を加工。
"""
import io, math, time, urllib.request
from pathlib import Path
from PIL import Image
C = Path(__file__).resolve().parents[4] / "tmp/.cache/longest-unfinished-road/gsi"
LAYERS = {"now": "seamlessphoto", "74-78": "gazo1", "79-83": "gazo2", "84-86": "gazo3", "88-90": "gazo4",
          "61-69": "ort_old10", "45-50": "ort_USA10", "ort": "ort", "04-": "airphoto", "2007": "nendophoto2007", "2008": "nendophoto2008",
          "2009": "nendophoto2009", "2010": "nendophoto2010", "2011": "nendophoto2011", "2012": "nendophoto2012",
          "2013": "nendophoto2013", "2014": "nendophoto2014"}
def tile(layer, z, x, y):
    lid = LAYERS.get(layer, layer)
    ext = "png" if lid.startswith(("nendo", "airphoto", "ort_USA", "ort_old")) else "jpg"
    p = C / lid / f"{z}/{x}/{y}.{ext}"; miss = p.with_suffix(".404")
    if miss.exists(): return None
    if not p.exists():
        p.parent.mkdir(parents=True, exist_ok=True)
        try:
            b = urllib.request.urlopen(f"https://cyberjapandata.gsi.go.jp/xyz/{lid}/{z}/{x}/{y}.{ext}", timeout=30).read()
        except urllib.error.HTTPError as e:
            if e.code == 404: miss.touch(); return None
            raise
        p.write_bytes(b); time.sleep(0.1)
    return Image.open(p).convert("RGBA")
def crop(layer, lat, lon, metres=400, size=480, z=17):
    """lat, lon を中心に、一辺 metres の正方形を size px で返す。写真が無い所は灰色、全部無ければ None"""
    n = 2 ** z * 256
    px = (lon + 180) / 360 * n
    py = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n
    h = metres / (156543.03 * math.cos(math.radians(lat)) / 2 ** z) / 2
    x0, y0, x1, y1 = [int(v // 256) for v in (px - h, py - h, px + h, py + h)]
    im = Image.new("RGBA", ((x1 - x0 + 1) * 256, (y1 - y0 + 1) * 256), (120, 120, 120, 255)); got = 0
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            t = tile(layer, z, x, y)
            if t: im.alpha_composite(t, ((x - x0) * 256, (y - y0) * 256)); got += 1
    if not got: return None
    a, b = px - x0 * 256, py - y0 * 256
    return im.convert("RGB").crop((int(a - h), int(b - h), int(a + h), int(b + h))).resize((size, size), Image.LANCZOS)
