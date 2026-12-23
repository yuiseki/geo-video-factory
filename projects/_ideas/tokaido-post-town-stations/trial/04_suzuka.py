"""もしも東海道線が、江戸時代の道のとおりに鈴鹿峠を越えていたら。距離と勾配を標高から計算する。

再現の手順 (リポジトリの根で、02_road.py のあとに実行する)
  1. 地理院タイルの標高 (dem_png、ズーム 14、10 m メッシュ) を使う。手元に無いタイルだけを 1 枚ずつ取る
     https://cyberjapandata.gsi.go.jp/xyz/dem_png/14/{x}/{y}.png (国土地理院コンテンツ利用規約、出典を書く)
  2. systemd-run (01 と同じ上限) python3 <このファイル>
やり方:
  道の線を 20 m ごとに切り、標高を読む (双一次補間)。
  線路の高さは「地面より上へ出ない」「勾配は g 以下」の 2 つを満たす、いちばん高い線にする。
  地面より 15 m 以上深い所をトンネルと数える。谷は橋や盛り土で渡せるので、本当はもっと緩くもできる。下限の目安である。
  道の細かい曲がりは鉄道では通れない (曲線の制限は入れていない)。
出力: $CACHE/profile.parquet、research/elevation.csv、画面に集計
"""
import io
import time
import urllib.request
from pathlib import Path
import geopandas as gpd
import numpy as np
import pandas as pd
import shapely
from PIL import Image
from pyproj import Transformer

C = Path("tmp/.cache/tokaido-post-town-stations")
D = Path("tmp/.cache/gsi/dem_png/14")
D2 = C / "dem_png/14"
OUT = Path(__file__).resolve().parents[1] / "research"
TM = "+proj=tmerc +lat_0=35 +lon_0=137.5 +k=1 +x_0=0 +y_0=0 +ellps=GRS80 +units=m"
Z = 14
cache = {}


def tile(x, y):
    if (x, y) in cache:
        return cache[x, y]
    p = D / str(x) / f"{y}.png"
    q = D2 / str(x) / f"{y}.png"
    if not p.exists():
        p = q
    if not p.exists():
        q.parent.mkdir(parents=True, exist_ok=True)
        time.sleep(0.2)
        try:
            b = urllib.request.urlopen(f"https://cyberjapandata.gsi.go.jp/xyz/dem_png/{Z}/{x}/{y}.png", timeout=30).read()
        except urllib.error.HTTPError as e:
            if e.code != 404:
                raise
            b = b""
        q.write_bytes(b)
    b = p.read_bytes()
    if not b:
        a = np.full((256, 256), np.nan)
    else:
        i = np.asarray(Image.open(io.BytesIO(b)).convert("RGB")).astype(float)
        v = i[..., 0] * 65536 + i[..., 1] * 256 + i[..., 2]
        a = np.where(v == 8388608, np.nan, np.where(v > 8388608, v - 16777216, v) * 0.01)
    cache[x, y] = a
    return a


def elev(lon, lat):
    n = 256 * 2 ** Z
    px = (lon + 180) / 360 * n - .5
    py = (1 - np.arcsinh(np.tan(np.radians(lat))) / np.pi) / 2 * n - .5
    out = np.zeros(len(px)); w = np.zeros(len(px))
    for dx in (0, 1):
        for dy in (0, 1):
            ix, iy = np.floor(px).astype(int) + dx, np.floor(py).astype(int) + dy
            k = np.abs(1 - dx - (px - np.floor(px))) * np.abs(1 - dy - (py - np.floor(py)))
            v = np.array([tile(a // 256, b // 256)[b % 256, a % 256] for a, b in zip(ix, iy)])
            ok = ~np.isnan(v)
            out[ok] += (v * k)[ok]; w[ok] += k[ok]
    return np.where(w > 0, out / np.where(w > 0, w, 1), 0.0)  # 海と欠けは 0 m


def rail(s, z, g):
    r = z.copy(); ds = np.diff(s)
    for i in range(1, len(r)):
        r[i] = min(r[i], r[i - 1] + g * ds[i - 1])
    for i in range(len(r) - 2, -1, -1):
        r[i] = min(r[i], r[i + 1] + g * ds[i])
    return r


if __name__ == "__main__":
    P = gpd.read_parquet(C / "road_points.parquet")
    lon, lat = Transformer.from_crs(TM, 4326, always_xy=True).transform(P.geometry.x.values, P.geometry.y.values)
    P["z"] = elev(lon, lat)
    P["lon"], P["lat"] = lon, lat
    P.drop(columns="geometry").to_parquet(C / "profile.parquet")
    g = gpd.read_parquet(C / "posts.parquet")
    g["z"] = elev(g.lon.values, g.lat.values).round(0)
    # 前後 500 m の区間の平均の勾配 (‰)
    z = P.z.rolling(5, center=True, min_periods=1).mean().values
    k = 25  # 500 m
    gr = np.abs(z[k:] - z[:-k]) / (k * 20) * 1000
    steep = np.r_[gr, np.zeros(k)]
    P["steep"] = np.where(P.sea, 0, steep)
    q = P.groupby("sec").agg(zmax=("z", "max"), s_at=("steep", "max"), over25=("steep", lambda x: (x > 25).sum() * .02))
    q.insert(0, "section", [f"{a}-{b}" for a, b in zip(g.name[:-1], g.name[1:])])
    q["z_from"] = g.z.values[:-1]; q["z_to"] = g.z.values[1:]
    q.round(1).to_csv(OUT / "elevation.csv", index=False)
    print(q.round(1).to_string())
    a = g[g.name == "桑名"].index[0]; b = g[g.name == "草津"].index[0]
    R = P[(P.sec >= a) & (P.sec < b)]
    s, h = R.s.values, R.z.rolling(5, center=True, min_periods=1).mean().values
    i = h.argmax()
    print("桑名〜草津 km", (s[-1] - s[0]) / 1000, "最高", h.max(), "位置", R.lon.values[i], R.lat.values[i], "桑名から km", (s[i] - s[0]) / 1000)
    for g_ in (25, 20, 15, 10):
        r = rail(s, h, g_ / 1000); dep = h - r
        for cut in (10, 15, 20):
            t = dep > cut
            e = np.flatnonzero(np.diff(np.r_[0, t.astype(int), 0]))
            L = [(e[j + 1] - e[j]) * .02 for j in range(0, len(e), 2)]
            c0 = [round((s[e[j]] - s[0]) / 1000, 1) for j in range(0, len(e), 2)]
            if cut == 15 or g_ == 25:
                print(f"{g_}‰ 深さ>{cut} m: 合計 {sum(L):.1f} km、最長 {max(L):.1f} km、本数 {len(L)}、線路の最高 {r.max():.0f} m、峠で深さ {dep[i]:.0f} m、最長の始点 {c0[int(np.argmax(L))]} km")
