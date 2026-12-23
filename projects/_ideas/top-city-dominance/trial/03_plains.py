"""山で分かれた平らな土地の数を、県ごとに数える。

再現の手順
1. 国土数値情報 G04-d「標高・傾斜度5次メッシュ」2011 年度版 (商用可) の zip 169 個を tmp/.cache/lowland-population/g04d_zip/ に置く。
   https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-G04-d.html
2. 環境変数 HF_DATA に、公開データの置き場 (jp-admin-2026-09 があるフォルダ) を入れる。
3. リポジトリの根で実行する。
   systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
     python3 projects/_ideas/top-city-dominance/trial/03_plains.py

平らな土地: 平均の傾きが 5 度以下の 250 m マスが、上下左右でつながった所。県の中で 100 平方 km 以上の物を 1 つと数える。
確かめに、3 度と 8 度、50 平方 km でも数える。湖の上のマスも平らと数えるので、滋賀県は琵琶湖でつながる (弱い所)。
"""
import os
import struct
import zipfile
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
from rasterio.features import rasterize
from rasterio.transform import from_origin
from scipy import ndimage

ROOT = Path.cwd()
OUT = ROOT / "projects/_ideas/top-city-dominance/trial/out"
SRC = ROOT / "tmp/.cache/lowland-population/g04d_zip"
Y0, Y1, X0, X1 = 36 * 320, 69 * 320, 22 * 320, 47 * 320  # 1 次メッシュの範囲 (緯度は 1.5 倍)


def slope():
    a = np.full((Y1 - Y0, X1 - X0), 99, np.float32)
    for f in sorted(SRC.glob("*.zip")):
        z = zipfile.ZipFile(f)
        b = z.read(next(n for n in z.namelist() if n.endswith(".dbf")))
        n, h, r = struct.unpack("<xxxxIHH", b[:12])
        v = np.frombuffer(b[h:h + n * r], dtype=np.uint8).reshape(n, r)
        d = v[:, 1:11].astype(np.int64) - 48
        s = pd.to_numeric(pd.Series(v[:, r - 7:].copy().view("S7").ravel()).str.decode("ascii").str.strip(), errors="coerce").to_numpy()
        y = (d[:, 0] * 10 + d[:, 1]) * 320 + d[:, 4] * 40 + d[:, 6] * 4 + ((d[:, 8] - 1) // 2) * 2 + (d[:, 9] - 1) // 2
        x = (d[:, 2] * 10 + d[:, 3]) * 320 + d[:, 5] * 40 + d[:, 7] * 4 + ((d[:, 8] - 1) % 2) * 2 + (d[:, 9] - 1) % 2
        ok = ~np.isnan(s) & (y >= Y0) & (y < Y1) & (x >= X0) & (x < X1)
        a[y[ok] - Y0, x[ok] - X0] = s[ok]
    return a[::-1]  # 北を上に


def main():
    a = slope()
    m = gpd.read_parquet(Path(os.environ["HF_DATA"]) / "jp-admin-2026-09/data/municipalities.parquet")
    m = m[m.geometry.notna()]
    code = m.pref_code.astype(str).str[:2].astype(int)
    tr = from_origin(100 + X0 / 320, Y1 / 480, 1 / 320, 1 / 480)
    pref = rasterize(zip(m.geometry, code), out_shape=a.shape, transform=tr, dtype="uint8")
    names = m.assign(p=code).groupby("p").pref.first()
    lat = (Y1 - 0.5 - np.arange(a.shape[0])) / 480
    area = np.repeat((111.32 / 320 * np.cos(np.radians(lat)) * 110.95 / 480)[:, None], a.shape[1], 1)
    out = {}
    for p in range(1, 48):
        rec = {}
        yy, xx = np.where(pref == p)
        s = np.s_[yy.min():yy.max() + 1, xx.min():xx.max() + 1]
        for deg in (3, 5, 8):
            lab, n = ndimage.label((a[s] <= deg) & (pref[s] == p))
            size = np.sort(ndimage.sum(area[s], lab, range(1, n + 1)))[::-1]
            for km in (50, 100):
                rec[f"n{deg}_{km}"] = int((size >= km).sum())
            rec[f"flat{deg}"] = round(float(size.sum()))
            rec[f"top_share{deg}"] = round(float(size[0] / size.sum()), 3)
        out[names[p]] = rec
    d = pd.DataFrame(out).T
    d.index.name = "pref"
    d.to_csv(OUT / "plains.csv")
    print(d.to_string())


if __name__ == "__main__":
    main()
