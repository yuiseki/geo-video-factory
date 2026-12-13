"""Aerial close-ups of battle spots: GSI seamless photo (z18), circles of 100 m and 150 m, the five chains' stores.

    python spot_photo.py <tile cache dir> <out dir> <label> <lat> <lon> [<label> <lat> <lon> ...]
    # in the directory holding chocho.duckdb (table atpw5)
Writes <out dir>/<label>.jpg, 500 m square. Aerial photos: 地理院タイル (シームレス空中写真), 国土地理院.
"""
import io, math, os, sys, time, urllib.request
import duckdb
from PIL import Image, ImageDraw

CACHE, OUT = sys.argv[1:3]
spots = sys.argv[3:]
Z, HALF = 18, 250
os.makedirs(CACHE, exist_ok=True); os.makedirs(OUT, exist_ok=True)
c = duckdb.connect('chocho.duckdb', read_only=True); c.sql("load spatial; set geometry_always_xy=true")
CHAIN = {'seven_eleven_jp': (240, 102, 42), 'familymart_jp': (19, 154, 72), 'lawson_jp': (42, 111, 214),
         'ministop_jp': (230, 200, 0), 'daily_yamazaki_jp': (200, 40, 40)}


def wpx(lon, lat):
    n = 2 ** Z * 256
    return (lon + 180) / 360 * n, (1 - math.log(math.tan(math.radians(lat)) + 1 / math.cos(math.radians(lat))) / math.pi) / 2 * n


def tile(x, y):
    p = f'{CACHE}/{Z}_{x}_{y}.jpg'
    if not os.path.exists(p):
        req = urllib.request.Request(f'https://cyberjapandata.gsi.go.jp/xyz/seamlessphoto/{Z}/{x}/{y}.jpg', headers={'User-Agent': 'geo-video-factory konbini check'})
        try:
            data = urllib.request.urlopen(req, timeout=30).read()
        except Exception:
            data = b''
        open(p, 'wb').write(data); time.sleep(0.2)
    data = open(p, 'rb').read()
    return Image.open(io.BytesIO(data)).convert('RGB') if data else Image.new('RGB', (256, 256), (40, 40, 40))


for i in range(0, len(spots), 3):
    label, lat, lon = spots[i], float(spots[i + 1]), float(spots[i + 2])
    dlat, dlon = HALF / 111320, HALF / (111320 * math.cos(math.radians(lat)))
    x0, y0 = wpx(lon - dlon, lat + dlat); x1, y1 = wpx(lon + dlon, lat - dlat)
    tx0, ty0, tx1, ty1 = int(x0 // 256), int(y0 // 256), int(x1 // 256), int(y1 // 256)
    img = Image.new('RGB', ((tx1 - tx0 + 1) * 256, (ty1 - ty0 + 1) * 256))
    for tx in range(tx0, tx1 + 1):
        for ty in range(ty0, ty1 + 1):
            img.paste(tile(tx, ty), ((tx - tx0) * 256, (ty - ty0) * 256))
    d = ImageDraw.Draw(img); ox, oy = tx0 * 256, ty0 * 256
    cx, cy = wpx(lon, lat); cx -= ox; cy -= oy
    mpp = (x1 - x0) / (2 * HALF)
    for r in (100, 150):
        d.ellipse([cx - r * mpp, cy - r * mpp, cx + r * mpp, cy + r * mpp], outline='white', width=3)
    for sp, a, b in c.sql(f"select sp, ST_X(g), ST_Y(g) from atpw5 where ST_Distance_Sphere(g, ST_Point({lon},{lat})) < {HALF * 1.4}").fetchall():
        X, Y = wpx(a, b); X -= ox; Y -= oy
        d.ellipse([X - 13, Y - 13, X + 13, Y + 13], fill=CHAIN[sp], outline='white', width=3)
    img = img.crop((int(x0 - ox), int(y0 - oy), int(x1 - ox), int(y1 - oy))).resize((1000, 1000))
    img.save(f'{OUT}/{label}.jpg', quality=88)
    print(label)
