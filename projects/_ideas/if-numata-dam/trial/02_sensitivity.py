"""堤の位置と水位を変えたとき、湖の面積と水量がどう動くか。

手順: 01_georef.py のあとで python3 projects/_ideas/if-numata-dam/trial/02_sensitivity.py <T001102.parquet の場所>
人口は令和 2 年国勢調査の 250 m メッシュ。メッシュの中で水に入る割合だけ、人が水面の下に住むとみなす (いまの人口。1959 年の人口ではない)。
"""
import json
import math
import sys

import numpy as np
import pandas as pd

from lakelib import CACHE, E, N, N0, S, W, cell_area, dem, lake, px

h, ox, oy = dem()
A = cell_area(h, oy)
g = json.load(open(CACHE / "georef.json"))
lat0 = g["中央"][0]
print("付図の堤の緯度", lat0)


def width(lat, level):
    c0, r = px(lat, 139.02); c1, _ = px(lat, 139.075)
    seg = h[int(r - oy), int(c0 - ox):int(c1 - ox)]
    i = int(np.nanargmin(seg)); lo = hi = i
    while lo > 0 and seg[lo - 1] <= level: lo -= 1
    while hi < len(seg) - 1 and seg[hi + 1] <= level: hi += 1
    lon = lambda k: (c0 + k) / N0 * 360 - 180
    return seg[i], (hi - lo + 1) * math.sqrt(A[int(r - oy), 0]), lon(lo), lon(hi)


q = pd.read_parquet(sys.argv[1], columns=["KEY_CODE", "T001102001", "T001102034"], filters=[("prefecture", "==", "10")])
q["KEY_CODE"] = q.KEY_CODE.astype(str)
q = q[(q.KEY_CODE.str.len() == 10) & q.KEY_CODE.str[:4].isin(["5438", "5439", "5538", "5539"])]
Q = []
for code, p, w in q.itertuples(index=False):
    a = [int(c) for c in code]
    la = (a[0] * 10 + a[1]) / 1.5 + a[4] / 12 + a[6] / 120 + ((a[8] - 1) // 2) / 240 + ((a[9] - 1) // 2) / 480
    lo = 100 + a[2] * 10 + a[3] + a[5] / 8 + a[7] / 80 + ((a[8] - 1) % 2) / 160 + ((a[9] - 1) % 2) / 320
    if S < la < N and W < lo < E:
        x0, y1 = px(la, lo); x1, y0 = px(la + 1 / 480, lo + 1 / 320)
        v = [pd.to_numeric(z, errors="coerce") for z in (p, w)]
        Q.append((int(y0 - oy), int(y1 - oy), int(x0 - ox), int(x1 - ox), *(0 if pd.isna(z) else float(z) for z in v)))


def people(m):
    P = H = 0
    for a, b, c, d, p, w in Q:
        f = m[a:b, c:d].mean() if b > a and d > c else 0
        P += f * p; H += f * w
    return round(P), round(H)


def row(lat, level, pop=False):
    m, edge = lake(h, ox, oy, ((lat, 139.02), (lat, 139.075)), level)
    bed, wd, l0, l1 = width(lat, level)
    a = (m * A).sum() / 1e4; v = (np.where(m, level - np.nan_to_num(h, nan=level), 0) * A).sum() / 1e8
    s = f"緯度 {lat:.4f} 水位 {level:.0f} 谷底 {bed:.0f} 谷の幅 {wd:.0f} m 面積 {a:.0f} ha 水量 {v:.2f} 億m3 端 {edge}"
    if pop: s += f" 人口と世帯 {people(m)}"
    print(s)
    return m


print("水位を変える (堤は付図の位置)")
for lv in (325, 335, 350, 360, 370, 375, 380, 385):
    m = row(lat0, lv, True)
    if lv == 375: np.savez_compressed(CACHE / "lake375.npz", h=h.astype("f4"), m=m, ox=ox, oy=oy)
    if lv == 335: np.savez_compressed(CACHE / "lake335.npz", m=m)
print("堤の位置を変える (水位 375 m)")
for d in (-.012, -.008, -.004, 0, .004, .008, .012, .016, .02):
    row(lat0 + d, 375)
