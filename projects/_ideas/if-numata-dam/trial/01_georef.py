"""勧告の付図「沼田ダムと貯水池」(1959 年 8 月、10 万分の 1) から、堤の位置を読み取る。

手順 (リポジトリの根で実行):
1. 電力中央研究所の公開 PDF https://criepi.denken.or.jp/intro/recom/recom_08.pdf を tmp/.cache/if-numata-dam/recom_08.pdf に置く。
2. pdftoppm -r 110 -png recom_08.pdf pages/p で画像にする。付図は 15 枚目 (pages/p-15.png)。
3. python3 projects/_ideas/if-numata-dam/trial/01_georef.py
付図の青い湖と、標高 375 m の水面の計算を、拡大、回転、平行移動だけで重ねる。
重なりが最大の置き方で、付図の赤い堤の印を緯度と経度に直す。
付図は図版なので再配布しない。出力の図には、計算した岸と読み取った位置だけを描く。
"""
import json

import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.optimize import minimize

from lakelib import CACHE, dem, lake, ll, px

h, ox, oy = dem()
DAM0 = ((36.5800, 139.0400), (36.5800, 139.0600))  # 以前の仮定
m, edge = lake(h, ox, oy, DAM0, 375.0)
print("起点の湖の端", edge)

im = np.asarray(Image.open(CACHE / "pages/p-15.png").convert("RGB")).astype(int)
sm = ndimage.uniform_filter(im.astype(float), (5, 5, 0))
blue = (sm[..., 2] - sm[..., 0] > 45) & (sm[..., 1] > 120)
blue[:690] = False; blue[1300:] = False; blue[:, :600] = False
blue = ndimage.binary_closing(blue, iterations=8)
lab, n = ndimage.label(blue)
blue = lab == (np.argmax(np.bincount(lab.ravel())[1:]) + 1)
blue = ndimage.binary_fill_holes(blue)
R, G, B = im[..., 0], im[..., 1], im[..., 2]
red = (R > 170) & (G < 100) & (B < 100)
red[:1255] = False; red[1284:] = False; red[:, :880] = False; red[:, 935:] = False
ry, rx = np.nonzero(red)
print("付図の青い画素", blue.sum(), " 赤い堤の画素", len(rx), "x", rx.min(), rx.max(), "y", ry.min(), ry.max())

by, bx = np.nonzero(blue)
s0 = 5000 / 215  # 縮尺棒から、1 画素が約 23 m
mpp = 156543.03392 * np.cos(np.radians(36.63)) / 2 ** 14
my, mx = np.nonzero(m)
c_map = np.array([bx.mean(), by.mean()]); c_dem = np.array([mx.mean(), my.mean()])
g = ndimage.gaussian_filter(m.astype(float), 3)


def tf(p, x, y):
    k, th, dx, dy = (s0 / mpp) * np.exp(p[0]), p[1], p[2] * 10, p[3] * 10
    u, v = x - c_map[0], y - c_map[1]
    return (c_dem[0] + dx + k * (u * np.cos(th) - v * np.sin(th)),
            c_dem[1] + dy + k * (u * np.sin(th) + v * np.cos(th)))


def score(p, arr=g):
    X, Y = tf(p, bx, by)
    v = ndimage.map_coordinates(arr, [Y, X], order=1)
    k = (s0 / mpp) * np.exp(p[0])
    inter = v.sum() * k * k
    return -inter / (len(bx) * k * k + m.sum() - inter)


best = min((minimize(score, [a, t, 0, 0], method="Nelder-Mead", options=dict(maxiter=2000, xatol=1e-4, fatol=1e-6))
            for a in (-.05, 0, .05) for t in (-.03, 0, .03)), key=lambda r: r.fun)
print("重なりの割合 (IoU)", round(-best.fun, 3), " 1 画素", round(s0 * np.exp(best.x[0]), 2), "m  回転", round(np.degrees(best.x[1]), 2), "度")
out = {}
for name, x, y in (("西の端", rx.min(), ry[rx < rx.min() + 3].mean()), ("中央", rx.mean(), ry.mean()), ("東の端", rx.max(), ry[rx > rx.max() - 3].mean())):
    X, Y = tf(best.x, np.array([x]), np.array([y]))
    out[name] = [round(v, 5) for v in ll(X[0] + ox, Y[0] + oy)]
    print("赤い印", name, out[name])
out["map_area_km2"] = float(blue.sum() * (s0 * np.exp(best.x[0]) / 1000) ** 2)
print("付図の湖の面積 km2", round(out["map_area_km2"], 1))
out["iou"] = -best.fun
json.dump(out, open(CACHE / "georef.json", "w"), ensure_ascii=False)
