"""道の先の地平線の高さ (見かけの高度、度) を、地理院の標高と OSM の建物から引く。

データ:
  地理院タイル dem_png (z14 は 10 m メッシュ、z12 は遠方用) https://cyberjapandata.gsi.go.jp/xyz/dem_png/{z}/{x}/{y}.png
    取得したタイルは REPO/tmp/.cache/street-sunrise-day/dem_png/ に置き、2 回目からは取らない。
  OSM 日本 2026-08-31 の planet_osm_polygon (building のあるもの)。高さは height タグ、無ければ
    building:levels x 3.2 m、どちらも無ければ 10 m と仮定 (PLATEAU++ と同じ考え方の推定。測量ではない)。
方法:
  観測者 (道の上、目の高さ 1.5 m) から道の方位へ光線を伸ばし、各点の仰角
    atan((h(d) - h_obs - d^2 (1 - k) / 2R) / d)  (k = 0.13 は地上の光の屈折の係数、R = 6371 km)
  の最大を地平線とする。標高は 0.03〜10 km を z14 で 30 m おき、10〜150 km を z12 で 150 m おき。
  建物は、光線が外形を最初に横切る点の距離と、建物の高さ + その点の標高で仰角を出す (道の上の観測者から
  START_M より近い建物は、道の線の描き方の誤差で道端の建物に当たるので数えない)。
  返す値は幾何学の仰角で、天体の高度と同じ「見かけ」の高度として扱う (地上の物体への大気差は k で補正済み)。
"""
from __future__ import annotations

import io
import json
import math
import pathlib
import time
import urllib.request

import numpy as np
from PIL import Image
from pyproj import Geod

REPO = pathlib.Path(__file__).resolve().parents[4]
CACHE = REPO / "tmp/.cache/street-sunrise-day"
POLY = "/sata_hdd_24tb/hf_data/__published/osm-japan-src-2026-08/data/parquet/planet_osm_polygon.parquet"
GEOD = Geod(ellps="GRS80")
R_EARTH, K_REFR, EYE = 6371000.0, 0.13, 1.5
_tiles: dict = {}


def _tile(z, x, y):
    key = (z, x, y)
    if key in _tiles:
        return _tiles[key]
    p = CACHE / f"dem_png/{z}/{x}/{y}.png"
    if not p.exists():
        p.parent.mkdir(parents=True, exist_ok=True)
        try:
            with urllib.request.urlopen(f"https://cyberjapandata.gsi.go.jp/xyz/dem_png/{z}/{x}/{y}.png", timeout=30) as r:
                p.write_bytes(r.read())
            time.sleep(0.05)
        except Exception:  # 海の上などタイルが無い
            p.write_bytes(b"")
    b = p.read_bytes()
    if not b:
        arr = np.zeros((256, 256))
    else:
        a = np.asarray(Image.open(io.BytesIO(b)).convert("RGB")).astype(np.int64)
        v = a[..., 0] * 65536 + a[..., 1] * 256 + a[..., 2]
        arr = np.where(v < 2**23, v * 0.01, np.where(v == 2**23, 0.0, (v - 2**24) * 0.01))
    _tiles[key] = arr
    return arr


def elev(lat, lon, z=14):
    lat, lon = np.atleast_1d(lat), np.atleast_1d(lon)
    n = 2**z
    fx = (lon + 180) / 360 * n
    fy = (1 - np.log(np.tan(np.radians(lat)) + 1 / np.cos(np.radians(lat))) / math.pi) / 2 * n
    out = np.empty(len(lat))
    for i, (a, b) in enumerate(zip(fx, fy)):
        x, y = int(a), int(b)
        px, py = min(255, int((a - x) * 256)), min(255, int((b - y) * 256))
        out[i] = _tile(z, x, y)[py, px]
    return out


def terrain_horizon(lat, lon, az, h_obs=None):
    """地形だけの地平線。(仰角, 距離 m, その点の標高) と観測者の標高を返す。"""
    if h_obs is None:
        h_obs = float(elev(lat, lon, 14)[0])
    best = (-90.0, 0.0, 0.0)
    for z, d in ((14, np.arange(30, 10000, 30.0)), (12, np.arange(10000, 150000, 150.0))):
        lo, la, _ = GEOD.fwd(np.full(len(d), lon), np.full(len(d), lat), np.full(len(d), az), d)
        h = elev(la, lo, z)
        ang = np.degrees(np.arctan((h - h_obs - EYE - d**2 * (1 - K_REFR) / (2 * R_EARTH)) / d))
        k = int(np.argmax(ang))
        if ang[k] > best[0]:
            best = (float(ang[k]), float(d[k]), float(h[k]))
    return best, h_obs


def building_horizon(bldgs, lat, lon, az, h_obs, start_m=300.0, max_m=8000.0):
    """光線が横切る建物のうち、最初に当たるものと、仰角が最大のもの。
    bldgs: [(shapely の外形 (経度, 緯度), 高さ m, 高さの出どころ, 名前)] (03 が OSM から切り出したもの)"""
    from shapely.geometry import LineString, Point
    lo1, la1, _ = GEOD.fwd(lon, lat, az, start_m)
    lo2, la2, _ = GEOD.fwd(lon, lat, az, max_m)
    ray = LineString([(lo1, la1), (lo2, la2)])
    hits = []
    for poly, H, src, name in bldgs:
        if not poly.intersects(ray):
            continue
        ix = poly.intersection(ray)
        pts = []
        for gpart in getattr(ix, "geoms", [ix]):
            pts += list(gpart.coords)
        best = None
        for pn, pl in pts:
            _, _, dd = GEOD.inv(lon, lat, pn, pl)
            if best is None or dd < best[0]:
                best = (dd, pl, pn)
        dd, pl, pn = best
        g = float(elev(pl, pn, 14)[0])
        ang = math.degrees(math.atan((g + H - h_obs - EYE - dd**2 * (1 - K_REFR) / (2 * R_EARTH)) / dd))
        hits.append(dict(d=dd, H=H, src=src, ground=g, ang=ang, name=name))
    hits.sort(key=lambda r: r["d"])
    top = max(hits, key=lambda r: r["ang"]) if hits else None
    return (hits[0] if hits else None), top, len(hits)
