"""OSM の線が描き方でまっすぐに見えているだけでないかを、地理院の空中写真 (seamlessphoto、ズーム 18) で確かめる。

データ: 地理院タイル seamlessphoto z18 (https://cyberjapandata.gsi.go.jp/xyz/seamlessphoto/{z}/{x}/{y}.jpg)
方法: 06_refine_rank.py の幅 ±5 m の弦 (始点と終点) を大円上で 10%, 30%, 50%, 70%, 90% の点に分け、
      各点を中心に 3x3 タイルを並べ、弦の点に赤い十字と、弦の向きに沿った赤い線 (前後 80 m) を描く。
      写真の道の中央に十字と線が乗っていれば、その地点で道は弦の上にある (1 画素は約 0.44 m)。
使い方:
  uv run --no-project --with pillow --with pyproj python -I 08_photo_check.py
出力: REPO/tmp/.cache/straightest-road/gsi_photo/check_<name>.png (5 地点を横に並べた画像)
"""
import math, pathlib, time, urllib.request
from PIL import Image, ImageDraw
from pyproj import Geod
REPO = pathlib.Path(__file__).resolve().parents[6]
D = REPO / "tmp/.cache/straightest-road/gsi_photo"; D.mkdir(parents=True, exist_ok=True)
Z = 18
LINES = {
    "higashi5sen_w5": (43.05531, 143.26898, 43.29487, 143.32299),
    "r12_w10": (43.29956, 141.85083, 43.55384, 141.92563),
}
geod = Geod(ellps="GRS80")
def px(lat, lon):
    n = 2 ** Z
    return (lon + 180) / 360 * n * 256, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n * 256
for name, (la1, lo1, la2, lo2) in LINES.items():
    az, _, dist = geod.inv(lo1, la1, lo2, la2)
    panels = []
    for f in (0.1, 0.3, 0.5, 0.7, 0.9):
        lo, la, _ = geod.fwd(lo1, la1, az, dist * f)
        X, Y = px(la, lo); tx, ty = int(X // 256), int(Y // 256)
        im = Image.new("RGB", (768, 768))
        for i in range(3):
            for j in range(3):
                p = D / f"z{Z}_{tx+i-1}_{ty+j-1}.jpg"
                if not p.exists():
                    urllib.request.urlretrieve(f"https://cyberjapandata.gsi.go.jp/xyz/seamlessphoto/{Z}/{tx+i-1}/{ty+j-1}.jpg", p); time.sleep(0.4)
                im.paste(Image.open(p), (i * 256, j * 256))
        ox, oy = (tx - 1) * 256, (ty - 1) * 256
        dr = ImageDraw.Draw(im)
        a = geod.fwd(lo, la, az, -80); b = geod.fwd(lo, la, az, 80)
        (ax_, ay_), (bx_, by_) = px(a[1], a[0]), px(b[1], b[0])
        dr.line([(ax_ - ox, ay_ - oy), (bx_ - ox, by_ - oy)], fill=(255, 0, 0), width=1)
        cx, cy = X - ox, Y - oy
        dr.line([(cx - 8, cy), (cx + 8, cy)], fill=(255, 0, 0), width=2); dr.line([(cx, cy - 8), (cx, cy + 8)], fill=(255, 0, 0), width=2)
        panels.append(im.crop((int(cx) - 150, int(cy) - 150, int(cx) + 150, int(cy) + 150)))
    out = Image.new("RGB", (300 * 5, 300))
    for k, pnl in enumerate(panels):
        out.paste(pnl, (k * 300, 0))
    out.save(D / f"check_{name}.png"); print(name, "ok")
