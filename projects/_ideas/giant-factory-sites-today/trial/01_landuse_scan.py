"""資料 2: 昔の公的な土地利用の図で「工業地」だった広い土地のうち、いまは工業の土地でない所を拾う。

再現の手順 (リポジトリの根で):
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
    python3 projects/_ideas/giant-factory-sites-today/trial/01_landuse_scan.py
  全国の 20 万分 1 だけを動かす時は、最後に 200k を付ける。
材料:
- 国土地理院 地理院タイル「20万分1土地利用図 (1982〜1983年)」lum200k、ズーム 11 (画素は約 60 m)。
  空の青に近い色が「工業地」。文字と線が重なるので、3 画素の閉じる処理で埋める。
- 国土地理院 地理院タイル「宅地利用動向調査」の 1974年 (首都圏、近畿圏)、1977年 (中部圏)、ズーム 13 (約 15 m)。青が「工業用地」。
- OpenStreetMap (2026-08-31 の抽出) の landuse=industrial の形 (手元の控え)。
出る物: tmp/.cache/giant-factory-sites-today/scan_*.csv (候補)、件数の表
決まり: つながった工業地が 40 ha 以上 (46.8 ha の線の少し下まで拾う) で、いまの OSM の工業の形が 6 割より少ない塊を候補にする。
弱い所: 同じ工業のままで会社が替わった跡地は、この方法では見えない。
"""
import csv
import math
from pathlib import Path

import geopandas as gpd
import numpy as np
from PIL import Image
from rasterio.features import rasterize
from rasterio.transform import Affine
from scipy import ndimage as nd

ROOT = Path(__file__).resolve().parents[4]
CACHE = ROOT / "tmp/.cache/giant-factory-sites-today"
IND = ROOT / "tmp/.cache/company-towns/osm/ind.gpkg"
R = 6378137.0


def lonlat(gx, gy, z):
    n = 256 * 2 ** z
    return gx / n * 360 - 180, math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * gy / n))))


def scan(layer, z, isblue, close, ind, max_now=0.6):
    d = CACHE / f"tiles/{layer}/{z}"
    tiles = {tuple(map(int, p.stem.split("_"))): p for p in d.glob("*.png")}
    # 大きすぎる 1 枚にしないよう、32 枚四方の区画 (のりしろ 4 枚) で処理する
    S, M = 32, 4
    out = {}
    for bx, by in sorted({(x // S, y // S) for x, y in tiles}):
        x0, y0, w = bx * S - M, by * S - M, S + 2 * M
        a = np.zeros((w * 256, w * 256), bool)
        got = np.zeros_like(a)
        for (x, y), p in tiles.items():
            if x0 <= x < x0 + w and y0 <= y < y0 + w:
                im = np.asarray(Image.open(p).convert("RGB")).astype(int)
                i, j = (y - y0) * 256, (x - x0) * 256
                a[i:i + 256, j:j + 256] = isblue(im)
                got[i:i + 256, j:j + 256] = True
        a = nd.binary_closing(a, iterations=close) & got
        a = nd.binary_opening(a, iterations=close)
        lab, n = nd.label(a)
        if not n:
            continue
        lon0, lat0 = lonlat(x0 * 256, y0 * 256, z)
        lon1, lat1 = lonlat((x0 + w) * 256, (y0 + w) * 256, z)
        sub = ind.cx[lon0:lon1, lat1:lat0].to_crs(3857)
        res = 2 * math.pi * R / (256 * 2 ** z)
        tf = Affine(res, 0, x0 * 256 * res - math.pi * R, 0, -res, math.pi * R - y0 * 256 * res)
        now = rasterize(sub.geometry, a.shape, transform=tf).astype(bool) if len(sub) else np.zeros_like(a)
        cnt = np.bincount(lab.ravel())
        both = np.bincount(lab.ravel(), weights=now.ravel())
        cm = nd.center_of_mass(a, lab, range(1, n + 1))
        for k in range(1, n + 1):
            cy, cx = cm[k - 1]
            if not (M * 256 <= cx < (M + S) * 256 and M * 256 <= cy < (M + S) * 256):
                continue
            lon, lat = lonlat(x0 * 256 + cx, y0 * 256 + cy, z)
            ha = cnt[k] * (res * math.cos(math.radians(lat))) ** 2 / 1e4
            if ha >= 40:
                out[(round(lat, 5), round(lon, 5))] = (ha, both[k] / cnt[k])
    rows = [(la, lo, round(h, 1), round(s, 2)) for (la, lo), (h, s) in out.items()]
    rows.sort(key=lambda r: -r[2] * (1 - r[3]))
    cand = [r for r in rows if r[3] < max_now]
    print(layer, "工業地の塊 40 ha 以上", len(rows), "合計 ha", round(sum(r[2] for r in rows)), "いま工業の形が 6 割より少ない", len(cand))
    with open(CACHE / f"scan_{layer}.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow("lat lon ha share_industrial_now".split())
        w.writerows(rows)
    return rows


if __name__ == "__main__":
    ind = gpd.read_file(IND, columns=[])
    print("OSM の工業の形", len(ind))
    pure = lambda im: (abs(im[..., 0]) < 40) & (abs(im[..., 1] - 112) < 30) & (im[..., 2] > 220)
    import sys
    for l in [] if "200k" in sys.argv else ("lum4bl_capital1974", "lum4bl_kinki1974", "lum4bl_chubu1977"):
        scan(l, 13, pure, 2, ind)
    soft = lambda im: (im[..., 2] - im[..., 0] > 75) & (im[..., 2] - im[..., 1] > 25) & (im[..., 2] > 185) & (im[..., 1] > 135)
    scan("lum200k", 11, soft, 1, ind)
