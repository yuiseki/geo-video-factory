"""直線道路の縦断 (高さの変化) を、国土地理院の標高タイル dem_png (ズーム 14) で測る。
「上から見るとまっすぐ、横から見ると波打つ」かを、国道 12 号と天に続く道で比べる。

データ: 地理院タイル dem_png z14 (https://cyberjapandata.gsi.go.jp/xyz/dem_png/{z}/{x}/{y}.png)
        RGB から標高: x = R*2^16 + G*2^8 + B; x < 2^23 なら h = x*0.01 m、x = 2^23 は欠測、それより大きければ (x-2^24)*0.01
方法: 06_refine_rank.py で得た始点と終点を大円上で 100 m ごとに分け、各点の標高を最近傍の画素で読む。
      累積の上り (正の高低差の和)、最高点と最低点を出す。タイルは REPO/tmp/.cache/straightest-road/dem_png/ に置く。
使い方:
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    uv run --no-project --with pillow --with pyproj --with numpy python -I 07_elevation_profile.py
"""
import math
import pathlib
import time
import urllib.request

import numpy as np
from PIL import Image
from pyproj import Geod

REPO = pathlib.Path(__file__).resolve().parents[4]
D = REPO / "tmp/.cache/straightest-road/dem_png"; D.mkdir(parents=True, exist_ok=True)
Z = 14
LINES = {
    "国道12号 (美唄〜滝川)": (43.29909, 141.85063, 43.55727, 141.92681),
    "天に続く道 (斜里〜小清水)": (43.90672, 144.79946, 43.89107, 144.44853),
}
geod = Geod(ellps="GRS80")
cache = {}


def elev(lat, lon):
    n = 2 ** Z
    fx = (lon + 180) / 360 * n
    fy = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n
    x, y = int(fx), int(fy)
    if (x, y) not in cache:
        p = D / f"{Z}_{x}_{y}.png"
        if not p.exists():
            urllib.request.urlretrieve(f"https://cyberjapandata.gsi.go.jp/xyz/dem_png/{Z}/{x}/{y}.png", p)
            time.sleep(0.5)
        cache[(x, y)] = np.array(Image.open(p).convert("RGB")).astype(np.int64)
    a = cache[(x, y)]
    r, g, b = a[int((fy - y) * 256), int((fx - x) * 256)]
    v = r * 65536 + g * 256 + b
    if v == 2 ** 23:
        return float("nan")
    return (v - 2 ** 24) * 0.01 if v > 2 ** 23 else v * 0.01


for name, (la1, lo1, la2, lo2) in LINES.items():
    az, _, dist = geod.inv(lo1, la1, lo2, la2)
    npt = int(dist // 100) + 1
    pts = geod.npts(lo1, la1, lo2, la2, npt - 2)
    pts = [(lo1, la1)] + pts + [(lo2, la2)]
    h = np.array([elev(la, lo) for lo, la in pts])
    dh = np.diff(h[~np.isnan(h)])
    print(f"== {name}: {dist/1000:.2f} km, 標高 {np.nanmin(h):.1f}〜{np.nanmax(h):.1f} m, 累積の上り {dh[dh>0].sum():.0f} m, 累積の下り {-dh[dh<0].sum():.0f} m")
    print("  1 km ごと: " + " ".join(f"{h[i]:.0f}" for i in range(0, len(h), 10)))
