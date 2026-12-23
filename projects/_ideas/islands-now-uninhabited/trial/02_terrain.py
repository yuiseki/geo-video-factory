"""島ごとに、標高タイルから最高点、傾斜 10 度未満の土地の割合と広さを測る。

標高: 国土地理院の標高タイル dem_png (10 m メッシュ、ズーム 14)。1 枚ずつ順に、間を空けて取る。
傾斜: 画素 (緯度 33 度で約 8 m) を 3 画素ごとの平均にし、隣との差で測る。島の面の内側だけを数える。
使い方 (リポジトリの根で):
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
    uv run --no-project --with pillow --with shapely --with 'numpy<2' --with pandas --with pyarrow --with rasterio \
    python -I projects/_ideas/islands-now-uninhabited/trial/02_terrain.py <bridged_cache> <cache_dir> <無人になった島の表 CSV>
入力: <bridged_cache>/{islands,natural}.parquet、<cache_dir>/named.parquet
出力: <cache_dir>/terrain.parquet (何度でも足せる。測った島は飛ばす)
"""
import io
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd
import rasterio.features
import shapely
from affine import Affine
from PIL import Image

BR, CACHE, CSV = map(Path, sys.argv[1:4])
Z, R = 14, 20037508.342789244
RES = 2 * R / 2 ** Z / 256
d = pd.read_parquet(BR / "islands.parquet", columns=["wkb", "lat", "area_km2"])
n = pd.read_parquet(BR / "natural.parquet")
ids = set(n[n.area_km2.between(.05, 15)].poly)
if CSV.exists():
    ids |= set(pd.read_csv(CSV).poly.dropna().astype(int))
out = CACHE / "terrain.parquet"
old = pd.read_parquet(out) if out.exists() else pd.DataFrame(columns=["poly"])
ids -= set(old.poly)


def tile(x, y):
    p = CACHE / "tiles/dem_png" / str(x) / f"{y}.png"
    if not p.exists():
        p.parent.mkdir(parents=True, exist_ok=True)
        try:
            b = urllib.request.urlopen(f"https://cyberjapandata.gsi.go.jp/xyz/dem_png/{Z}/{x}/{y}.png", timeout=30).read()
        except urllib.error.HTTPError as e:
            if e.code != 404:
                raise
            b = b""
        p.write_bytes(b)
        time.sleep(.1)
    b = p.read_bytes()
    if not b:
        return np.zeros((256, 256))
    a = np.asarray(Image.open(io.BytesIO(b)).convert("RGB")).astype(np.int64)
    v = a[..., 0] * 65536 + a[..., 1] * 256 + a[..., 2]
    return np.where(v == 2 ** 23, 0, np.where(v > 2 ** 23, v - 2 ** 24, v)) * .01


rows = []
for i in sorted(ids):
    g = shapely.from_wkb(d.wkb[i])
    x0, y0, x1, y1 = g.bounds
    c0, c1 = int((x0 + R) // (RES * 256)), int((x1 + R) // (RES * 256))
    r0, r1 = int((R - y1) // (RES * 256)), int((R - y0) // (RES * 256))
    dem = np.block([[tile(x, y) for x in range(c0, c1 + 1)] for y in range(r0, r1 + 1)])
    tf = Affine(RES, 0, c0 * RES * 256 - R, 0, -RES, R - r0 * RES * 256)
    m = rasterio.features.rasterize([(g, 1)], out_shape=dem.shape, transform=tf).astype(bool)
    h, w = (s // 3 * 3 for s in dem.shape)
    b3 = dem[:h, :w].reshape(h // 3, 3, w // 3, 3).mean((1, 3))
    m3 = m[:h, :w].reshape(h // 3, 3, w // 3, 3).mean((1, 3)) > .5
    px = 3 * RES * np.cos(np.radians(d.lat[i]))
    gy, gx = np.gradient(b3, px)
    s = np.degrees(np.arctan(np.hypot(gx, gy)))[m3]
    f = float((s < 10).mean()) if s.size else np.nan
    rows.append(dict(poly=i, top_m=float(dem[m].max()) if m.any() else np.nan, flat_share=f, flat_km2=f * d.area_km2[i], slope_mean=float(s.mean()) if s.size else np.nan))
r = pd.concat([old, pd.DataFrame(rows)]) if len(old) else pd.DataFrame(rows)
r.to_parquet(out)
print(len(rows), "島を測った。合計", len(r))
