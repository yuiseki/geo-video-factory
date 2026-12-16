"""測った碁盤の目の向きが、地理院の空中写真の道の向きと合うかを目で確かめる。

データ: 地理院タイル seamlessphoto z15 (https://cyberjapandata.gsi.go.jp/xyz/seamlessphoto/{z}/{x}/{y}.jpg)
方法: 地点ごとに 3x3 タイル (北緯 43.8 度で約 2.6 km 四方) を並べ、中心を通る 2 本の直交する線を
      測った頂の向き (赤) で描く。真北と真東の線 (水色) も描く。Web メルカトルは正角なので、画素の上でも角度は保たれる。
      写真の街路と赤い線が平行なら、測った向きは正しい。
使い方 (リポジトリの根から):
  uv run --no-project --with pillow python -I projects/_ideas/grid-off-north/trial/05_photo_check.py
出力: REPO/tmp/.cache/grid-off-north/gsi_photo/check_<name>.jpg と、全部を並べた trial/out/photo_check_sheet.jpg (縮小)
"""
import math
import pathlib
import time
import urllib.request
from PIL import Image, ImageDraw

REPO = pathlib.Path(__file__).resolve().parents[4]
D = REPO / "tmp/.cache/grid-off-north/gsi_photo"
D.mkdir(parents=True, exist_ok=True)
OUTD = pathlib.Path(__file__).resolve().parent / "out"
Z = 15
# name: (lat, lon, measured dom in degrees, from 03_check_known / 04 seams)
POINTS = {
    "asahikawa_suehiro": (43.8040, 142.3870, 45.0),
    "asahikawa_nagayama": (43.8100, 142.4400, 49.3),
    "asahikawa_station": (43.7680, 142.3580, 21.8),
    "asahikawa_kagura": (43.7420, 142.3640, 67.6),
    "asahikawa_toyooka_seam": (43.7747, 142.4073, 4.2),
    "sapporo_odori": (43.0605, 141.3505, 79.5),
    "kyoto_shijo": (35.0037, 135.7595, 89.8),
    "imabari_gorokunai": (34.0432, 132.9972, 44.0),
    "ebetsu_nopporo": (43.0880, 141.5195, 46.5),
}


def px(lat, lon):
    n = 2 ** Z
    return (lon + 180) / 360 * n * 256, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n * 256


def line(dr, cx, cy, bearing, r, fill, width):
    t = math.radians(bearing)
    dx, dy = math.sin(t) * r, -math.cos(t) * r
    dr.line([(cx - dx, cy - dy), (cx + dx, cy + dy)], fill=fill, width=width)


panels = []
for name, (lat, lon, dom) in POINTS.items():
    X, Y = px(lat, lon)
    tx, ty = int(X // 256), int(Y // 256)
    im = Image.new("RGB", (768, 768))
    for i in range(3):
        for j in range(3):
            p = D / f"z{Z}_{tx+i-1}_{ty+j-1}.jpg"
            if not p.exists():
                urllib.request.urlretrieve(
                    f"https://cyberjapandata.gsi.go.jp/xyz/seamlessphoto/{Z}/{tx+i-1}/{ty+j-1}.jpg", p)
                time.sleep(0.4)
            im.paste(Image.open(p), (i * 256, j * 256))
    cx, cy = X - (tx - 1) * 256, Y - (ty - 1) * 256
    dr = ImageDraw.Draw(im)
    line(dr, cx, cy, 0, 300, (0, 220, 255), 2)
    line(dr, cx, cy, 90, 300, (0, 220, 255), 2)
    line(dr, cx, cy, dom, 380, (255, 40, 40), 3)
    line(dr, cx, cy, dom + 90, 380, (255, 40, 40), 3)
    dr.text((10, 10), f"{name}  measured {dom:.1f} deg (red), true N/E (cyan)", fill=(255, 255, 0))
    im.save(D / f"check_{name}.jpg", quality=88)
    panels.append(im)
    print(name, "ok")

cols = 4
rows = (len(panels) + cols - 1) // cols
sheet = Image.new("RGB", (cols * 384, rows * 384))
for k, pnl in enumerate(panels):
    sheet.paste(pnl.resize((384, 384)), ((k % cols) * 384, (k // cols) * 384))
OUTD.mkdir(exist_ok=True)
sheet.save(OUTD / "photo_check_sheet.jpg", quality=85)
