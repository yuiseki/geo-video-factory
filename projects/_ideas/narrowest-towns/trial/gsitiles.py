"""地理院タイルを 1 枚ずつ取って bbox の画像にする (tmp/.cache/gsi/<層>/ に置く)。画像を公開する時は出典を書く。"""
import io, math, time, urllib.error, urllib.request
from pathlib import Path
from PIL import Image
CACHE = Path(__file__).resolve().parents[4]/'tmp/.cache/gsi'
EXT = {'seamlessphoto': 'jpg', 'ort_USA10': 'png', 'ort_old10': 'png', 'gazo1': 'jpg', 'pale': 'png', 'hillshademap': 'png'}
def px(lon, lat, z):
    n = 256*2**z
    return (lon+180)/360*n, (1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n
def tile(layer, z, x, y):
    p = CACHE/layer/str(z)/str(x)/f'{y}.{EXT[layer]}'
    if not p.exists():
        data = b''
        for a in range(4):
            try:
                rq = urllib.request.Request(f'https://cyberjapandata.gsi.go.jp/xyz/{layer}/{z}/{x}/{y}.{EXT[layer]}', headers={'User-Agent': 'geo-video-factory/1.0'})
                data = urllib.request.urlopen(rq, timeout=60).read(); break
            except urllib.error.HTTPError as e:
                if e.code == 404: break
                time.sleep(2)
            except OSError: time.sleep(2)
        else: raise RuntimeError(p)
        p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(data); time.sleep(.1)
    b = p.read_bytes()
    return Image.open(io.BytesIO(b)).convert('RGB') if b else Image.new('RGB', (256, 256), (235, 235, 235))
def mosaic(layer, bbox, z):
    """bbox (西, 南, 東, 北) の画像と、経緯度から画素への関数を返す。"""
    x0, y0 = px(bbox[0], bbox[3], z); x1, y1 = px(bbox[2], bbox[1], z)
    im = Image.new('RGB', (int(x1-x0), int(y1-y0)))
    for x in range(int(x0//256), int(x1//256)+1):
        for y in range(int(y0//256), int(y1//256)+1): im.paste(tile(layer, z, x, y), (int(x*256-x0), int(y*256-y0)))
    return im, lambda lo, la: (px(lo, la, z)[0]-x0, px(lo, la, z)[1]-y0)
