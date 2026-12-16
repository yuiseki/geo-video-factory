"""冬至の東京スカイツリーの影の先: 平らな地面、地球の丸みと大気差、地形 (地理院の標高) を入れた場合と、本影・半影。

データ:
  - 太陽の位置は sun.py (NOAA の式)。
  - 地形は地理院の標高タイル dem_png のズーム 12 (約 30 m の画素)。REPO/tmp/.cache/gsi/dem_png/12/ に共有キャッシュ。
  - 駅は駅データ.jp (station.2026-07-31.parquet、e_status=0)、市区町村は jp-admin-2026-09。
方法:
  - 影の先 (平らな地面): L = H / tan(見かけの高度)。方位は太陽の反対。
  - 地球の丸みと屈折: 塔の先から太陽と反対へ、見かけの高度の傾きで下る光線を 30 m ごとに進め、
    光線の高さ = (H + 根元の標高) - d tan(alt) - d^2 / (2 R / (1 - k)) (R = 6371 km、屈折係数 k = 0.13)。
    地面の標高 (dem_png z12) 以下になった最初の d を影の先とする。150 km まで当たらなければ空へ抜ける。
  - 本影と半影: 太陽の視直径 0.533 度。幅 w の帯が太陽の円盤を隠す割合は、x = (w/2) / (s * tan(0.2665 度)) として
    (2/π)(asin x + x sqrt(1 - x^2)) (s は塔から地面までの光線の長さ)。隠す割合 100% が本影、50% 以上を「暗く見える影」とする。
  - 塔の幅 w(h) は LOD3 の模型 (packages/pipeline/landmarks/tokyo_skytree) を朝の太陽の方位 125 度から見た、鋼材の不透明な幅 (tower_width.py が out/tower_width.csv に書く)。
使い方: python -I shadow.py  (uv run --no-project --with numpy,pillow,duckdb,shapely)。trial/out/ に CSV と要約を書く。
"""
from __future__ import annotations

import datetime as dt
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = next(p for p in HERE.parents if (p / 'packages' / 'pipeline').is_dir())
sys.path.insert(0, str(REPO / 'packages' / 'pipeline'))
sys.path.insert(0, str(HERE))
from plateau_pp.gsi_footprints import _cached, _decode_dem_png, default_fetch  # noqa: E402
from sun import SKYTREE, sun_series  # noqa: E402

OUT = HERE / 'out'
OUT.mkdir(exist_ok=True)
GSI = REPO / 'tmp' / '.cache' / 'gsi'
R_EARTH = 6371000.0
K_REFR = 0.13
SUN_HALF = math.radians(0.2665)
LAT0, LON0 = SKYTREE

# 塔の幅 (高さ m, 鋼材の不透明な幅 m): LOD3 の模型を方位 125 度から見た値 (tower_width.py)。2026-12-16 までは仮定
# [(0, 60), (100, 52), (200, 45), (300, 40), (350, 40), (450, 34), (495, 18), (500, 8), (634, 3)] を使っていた。
_TW = np.loadtxt(OUT / 'tower_width.csv', delimiter=',', skiprows=1)
TOWER_WIDTH = list(zip(_TW[:, 0], _TW[:, 1]))


def width_at(h):
    return np.interp(h, _TW[:, 0], _TW[:, 1], left=_TW[0, 1], right=0.0)


# 遠い影では、太陽の円盤は塔の上で縦にも広がる (半径 s tan(0.2665 度) / cos(高度))。不透明な幅はリングの高さで
# とがるので、その広がりの中で円盤の重み (半円) をつけて平均した幅で、隠す割合を出す。半径 0〜120 m の表を先に作る。
def _seen_table(max_rv=120):
    w = _TW[:, 1]
    pad = np.concatenate([np.full(max_rv, w[0]), w, np.zeros(max_rv)])
    rows = [w.copy()]
    for rv in range(1, max_rv + 1):
        k = np.arange(-rv, rv + 1)
        wt = np.sqrt(np.clip(1 - (k / (rv + 0.5)) ** 2, 0, 1))
        rows.append(np.convolve(pad, wt / wt.sum(), mode='same')[max_rv:max_rv + len(w)])
    return np.array(rows)


_SEEN = _seen_table()


def width_seen(h, s, alt_deg):
    """高さ h を通って長さ s の光線が地面に届くとき、太陽の円盤の広がりでならした塔の幅。"""
    h = np.clip(np.asarray(h, dtype=float), 0, len(_TW) - 1.001)
    rv = np.asarray(s, dtype=float) * math.tan(SUN_HALF) / math.cos(math.radians(alt_deg))
    ri = np.clip(np.rint(rv), 0, len(_SEEN) - 1).astype(int)
    i0 = np.floor(h).astype(int)
    fr = h - i0
    return _SEEN[ri, i0] * (1 - fr) + _SEEN[ri, i0 + 1] * fr


def dest(lat, lon, bearing_deg, dist_m):
    """大円で bearing の方向に dist 進んだ点。"""
    la, lo, b = map(np.radians, (lat, lon, bearing_deg))
    d = np.asarray(dist_m) / R_EARTH
    la2 = np.arcsin(np.sin(la) * np.cos(d) + np.cos(la) * np.sin(d) * np.cos(b))
    lo2 = lo + np.arctan2(np.sin(b) * np.sin(d) * np.cos(la), np.cos(d) - np.sin(la) * np.sin(la2))
    return np.degrees(la2), np.degrees(lo2)


_tiles: dict = {}


def dem(lat, lon, z=12):
    lat, lon = np.asarray(lat, float), np.asarray(lon, float)
    n = 2 ** z
    xf = (lon + 180) / 360 * n
    yf = (1 - np.log(np.tan(np.radians(lat)) + 1 / np.cos(np.radians(lat))) / math.pi) / 2 * n
    out = np.empty(lat.shape, float)
    tx, ty = xf.astype(int), yf.astype(int)
    for key in set(zip(tx.ravel().tolist(), ty.ravel().tolist())):
        if key not in _tiles:
            data = _cached(GSI, f'dem_png/{z}/{key[0]}/{key[1]}.png', f'https://cyberjapandata.gsi.go.jp/xyz/dem_png/{z}/{key[0]}/{key[1]}.png', default_fetch)
            _tiles[key] = _decode_dem_png(data)
        m = (tx == key[0]) & (ty == key[1])
        px = np.clip(((xf[m] - key[0]) * 256).astype(int), 0, 255)
        py = np.clip(((yf[m] - key[1]) * 256).astype(int), 0, 255)
        out[m] = _tiles[key][py, px]
    return out


def trace(H, base_z, alt_deg, bearing, max_d=150000.0, step=30.0):
    """塔の高さ H の点から下る光線が地面に当たる水平距離 (m)。当たらなければ NaN。"""
    d = np.arange(step, max_d + step, step)
    # the ground drops below the tangent plane by d^2/2R, refraction bends the ray down by k of that (test_trace.py)
    ray = H + base_z - d * math.tan(math.radians(alt_deg)) + d * d * (1 - K_REFR) / (2 * R_EARTH)
    # 光線が地面より十分高い間は標高を見なくてよい (関東の山は 2600 m 未満)
    cand = ray < 2600
    if not cand.any():
        return float('nan'), None
    i0 = np.argmax(cand)
    la, lo = dest(LAT0, LON0, bearing, d[i0:])
    g = dem(la, lo)
    hit = np.nonzero(ray[i0:] <= g)[0]
    if len(hit) == 0:
        return float('nan'), None
    j = hit[0]
    return float(d[i0 + j]), (float(la[j]), float(lo[j]), float(g[j]))


def blocked_fraction(w, s):
    x = np.clip((w / 2) / (s * math.tan(SUN_HALF)), 0, 1)
    return (2 / math.pi) * (np.arcsin(x) + x * np.sqrt(1 - x * x))


def visible_end(alt_deg, thresh):
    """平らな地面で、太陽の円盤を thresh 以上隠す影が届く最も遠い水平距離 (m) と、その影を作る高さ。"""
    hs = np.arange(1, 635, 1.0)
    D = hs / math.tan(math.radians(alt_deg))
    s = hs / math.sin(math.radians(alt_deg))
    f = blocked_fraction(width_seen(hs, s, alt_deg), s)
    ok = f >= thresh
    if not ok.any():
        return 0.0, 0.0
    i = np.nonzero(ok)[0].max()
    return float(D[i]), float(hs[i])


def main():
    base_z = float(dem(np.array([LAT0]), np.array([LON0]))[0])
    res = {'base_ground_m': base_z}
    days = {'winter': dt.date(2026, 12, 22), 'summer': dt.date(2026, 6, 21), 'equinox': dt.date(2026, 3, 20)}
    rows = []
    for key, day in days.items():
        m, az, alt, app = sun_series(day, LAT0, LON0, step_min=1.0)
        noon = int(np.argmax(alt))
        res[key] = {'noon_app_alt': float(app[noon]), 'noon_az': float(az[noon])}
        for H in (634, 450, 350):
            res[key][f'noon_len_{H}'] = H / math.tan(math.radians(app[noon]))
        for a in (5, 2, 1, 0.5):
            res[key][f'len634_at_{a}deg'] = 634 / math.tan(math.radians(a))
        up = app > 0.2
        for i in np.nonzero(up)[0]:
            rows.append((key, m[i], az[i], alt[i], app[i]))
    # 冬至の 1 分ごとの表
    win = [r for r in rows if r[0] == 'winter']
    table = []
    for _, mm, a, al, ap in win:
        bearing = (a + 180) % 360
        rec = {'jst_min': mm, 'sun_az': a, 'true_alt': al, 'app_alt': ap, 'bearing': bearing}
        for H in (634, 450, 350):
            L = H / math.tan(math.radians(ap))
            rec[f'flat_{H}'] = L
            la, lo = dest(LAT0, LON0, bearing, L)
            rec[f'flat_{H}_lat'], rec[f'flat_{H}_lon'] = float(la), float(lo)
        if rec['flat_634'] > 3000:
            d, pt = trace(634, base_z, ap, bearing)
            rec['terrain_634'] = d
            rec['terrain_634_pt'] = pt
        else:
            rec['terrain_634'] = rec['flat_634']
        rec['umbra_end'], rec['umbra_h'] = visible_end(ap, 0.999)
        rec['half_end'], rec['half_h'] = visible_end(ap, 0.5)
        table.append(rec)
    (OUT / 'winter_minutes.json').write_text(json.dumps(table, ensure_ascii=False, default=float))
    first, last = table[0], table[-1]
    res['winter_first'] = first
    res['winter_last'] = last
    res['winter_max_terrain'] = max((r for r in table if not math.isnan(r['terrain_634'])), key=lambda r: r['terrain_634'])
    res['winter_max_umbra'] = max(table, key=lambda r: r['umbra_end'])
    res['winter_max_half'] = max(table, key=lambda r: r['half_end'])
    noon = min(table, key=lambda r: r['flat_634'])
    res['winter_noon'] = noon
    (OUT / 'summary.json').write_text(json.dumps(res, ensure_ascii=False, indent=1, default=float))
    print(json.dumps({k: v for k, v in res.items() if not k.startswith('winter_')}, ensure_ascii=False, indent=1, default=float))
    for k in ('winter_first', 'winter_last', 'winter_max_terrain', 'winter_max_umbra', 'winter_max_half', 'winter_noon'):
        r = res[k]
        print(k, {kk: (round(v, 3) if isinstance(v, float) else v) for kk, v in r.items()})


if __name__ == '__main__':
    main()
