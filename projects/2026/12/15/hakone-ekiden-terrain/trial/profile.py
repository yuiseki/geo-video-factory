"""Elevation profile of the Hakone Ekiden outbound course (legs 1-5) from GSI DEM tiles.

データ: course.parquet (route.py が OSM 2026-08-31 の道路から組んだ往路の線)、
      国土地理院 標高タイル DEM5A (z15, 航空レーザー 5 m) と DEM10B (z14, 10 m) (地理院タイル利用規約、出典の明記が要る)
方法:
  1. 線を 20 m ごとに打ち直し、各点で DEM5A を双一次補間、無い所は DEM10B で埋める。タイルは線にかかる分だけ取る
     (キャッシュ REPO/tmp/.cache/gsi を共有)。
  2. DEM は地表面なので、橋とトンネル (OSM bridge/tunnel) の上の点は、前後の地上の点から直線で補間する。
  3. 100 m の移動平均で平らにしてから、累積の登りと下り、200 m と 1 km の窓の最大勾配を出す。
  4. 区間の境目は、route.py の通過点の累計 (鶴見市場駅南 21.74 km、平塚 66.36 km、風祭 87.35 km、ゴール 108.03 km) と、
     戸塚は鶴見 + 公式 23.1 km。1 区だけ線が公式より 0.44 km 長い (他の区は公式と ±0.12 km)。
  6 区は 5 区の逆向き、7〜9 区はおおむね 4〜2 区の逆向き (同じ道) とみなす。
出力: REPO/tmp/.cache/hakone-ekiden-terrain/profile.parquet (cum_m, leg, z_raw, z) と、標準出力の区間ごとの数字
使い方: systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
        uv run --no-project --with numpy --with pillow --with pyarrow python -I profile.py
"""
import math, sys, time
from pathlib import Path
import numpy as np, pyarrow as pa, pyarrow.parquet as pq

HERE = Path(__file__).resolve().parent
REPO = next(p for p in HERE.parents if (p / 'AGENTS.md').exists())
CACHE = REPO / 'tmp/.cache/hakone-ekiden-terrain'
sys.path.insert(0, str(REPO / 'packages/pipeline'))
from plateau_pp.gsi_footprints import _cached, default_fetch  # noqa: E402
from plateau_pp.gsi_dem_grid import _decode_dem_png_nan  # noqa: E402

GSI = REPO / 'tmp/.cache/gsi'
URL = 'https://cyberjapandata.gsi.go.jp/xyz/{layer}/{z}/{x}/{y}.png'
BOUNDS_KM = [0, 21.74, 21.74 + 23.1, 66.36, 87.35, 108.03]
OFFICIAL = [21.3, 23.1, 21.4, 20.9, 20.8]


def slow_fetch(url):
    time.sleep(0.05)
    return default_fetch(url)


class Layer:
    def __init__(self, layer, z):
        self.layer, self.z, self.tiles = layer, z, {}

    def px(self, lon, lat):
        n = 2 ** self.z * 256
        x = (lon + 180) / 360 * n
        y = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n
        return x - 0.5, y - 0.5  # pixel centres

    def grid(self, tx, ty):
        k = (tx, ty)
        if k not in self.tiles:
            data = _cached(GSI, f'{self.layer}/{self.z}/{tx}/{ty}.png', URL.format(layer=self.layer, z=self.z, x=tx, y=ty), slow_fetch)
            self.tiles[k] = _decode_dem_png_nan(data)
        return self.tiles[k]

    def value(self, X, Y):
        tx, ty = X // 256, Y // 256
        return self.grid(tx, ty)[Y % 256, X % 256]

    def sample(self, lon, lat):
        x, y = self.px(lon, lat)
        x0, y0 = int(math.floor(x)), int(math.floor(y))
        fx, fy = x - x0, y - y0
        v = [[self.value(x0 + i, y0 + j) for i in (0, 1)] for j in (0, 1)]
        return (v[0][0] * (1 - fx) * (1 - fy) + v[0][1] * fx * (1 - fy) + v[1][0] * (1 - fx) * fy + v[1][1] * fx * fy)


def resample(rows, step=20.0):
    cum = np.array([r['cum_m'] for r in rows]); lon = np.array([r['lon'] for r in rows]); lat = np.array([r['lat'] for r in rows])
    br = np.array([r['bridge'] for r in rows])
    s = np.arange(0, cum[-1], step)
    idx = np.clip(np.searchsorted(cum, s, side='right'), 1, len(cum) - 1)
    t = (s - cum[idx - 1]) / np.maximum(cum[idx] - cum[idx - 1], 1e-9)
    return s, lon[idx - 1] + t * (lon[idx] - lon[idx - 1]), lat[idx - 1] + t * (lat[idx] - lat[idx - 1]), br[idx]


def stats(s, z, label):
    d = np.diff(z)
    gain, loss = d[d > 0].sum(), -d[d < 0].sum()
    def maxgrad(win):
        k = int(win / 20)
        g = (z[k:] - z[:-k]) / win * 100
        i = int(np.nanargmax(g)); j = int(np.nanargmin(g))
        return g[i], s[i] / 1000, g[j], s[j] / 1000
    g2 = maxgrad(200); g1 = maxgrad(1000)
    imax = int(np.nanargmax(z))
    print(f'{label}: {(s[-1]-s[0])/1000:5.2f} km  start {z[0]:6.1f} m  end {z[-1]:6.1f} m  max {z[imax]:6.1f} m at {(s[imax]-s[0])/1000:5.2f} km  '
          f'gain {gain:6.0f} m  loss {loss:6.0f} m  max200 {g2[0]:+5.1f}% @{g2[1]-s[0]/1000:5.2f}  min200 {g2[2]:+5.1f}% @{g2[3]-s[0]/1000:5.2f}  '
          f'max1k {g1[0]:+5.1f}%  min1k {g1[2]:+5.1f}%')
    return dict(gain=gain, loss=loss, zmax=z[imax], at=(s[imax] - s[0]) / 1000)


def main():
    rows = pq.read_table(CACHE / 'course.parquet').to_pylist()
    s, lon, lat, br = resample(rows)
    l5, l10 = Layer('dem5a_png', 15), Layer('dem_png', 14)
    zr = np.empty(len(s))
    for i, (a, b) in enumerate(zip(lon, lat)):
        v = l5.sample(a, b)
        zr[i] = v if np.isfinite(v) else l10.sample(a, b)
    print(f'points {len(s)}, dem5a tiles {len(l5.tiles)}, dem10b tiles {len(l10.tiles)}, nan {np.isnan(zr).sum()}, on bridge/tunnel {br.sum()*20/1000:.1f} km')
    z = zr.copy()
    bad = br | ~np.isfinite(z)
    z[bad] = np.interp(s[bad], s[~bad], z[~bad])
    k = 5  # 5 x 20 m = 100 m moving mean
    zs = np.convolve(np.pad(z, (k // 2, k // 2), mode='edge'), np.ones(k) / k, mode='valid')
    leg = np.searchsorted(np.array(BOUNDS_KM[1:-1]) * 1000, s, side='right') + 1
    pq.write_table(pa.table({'cum_m': s, 'leg': leg, 'lon': lon, 'lat': lat, 'bridge': br, 'z_raw': zr, 'z': zs}), CACHE / 'profile.parquet')
    for L in range(1, 6):
        m = leg == L
        stats(s[m], zs[m], f'leg {L} (official {OFFICIAL[L-1]})')
    m = leg == 5
    stats(s[m][::-1].max() - s[m][::-1], zs[m][::-1], 'leg 6 (= leg 5 reversed)')
    stats(s, zs, 'outbound total')


if __name__ == '__main__':
    main()
