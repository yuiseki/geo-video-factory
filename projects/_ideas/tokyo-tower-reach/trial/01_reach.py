"""東京タワーの見通しと、回折を入れた受信の強さを、250 m 人口メッシュの 1 つずつで計算する。

再現の手順 (リポジトリの根から):
  1. 標高: projects/_ideas/fuji-visible-population/trial/fetch_dem.py 11 370 で地理院 dem_png のズーム 11 を
     tmp/.cache/gsi/dem_png/11/ に置く (今回は手元にあった物を使い、取得はしていない)。
  2. 人口: estat-census-mesh-250m-2020 の T001102.parquet (2020 年国勢調査、人口総数) を --mesh に渡す。
     境界: jp-admin-2026-09 の municipalities.parquet を --muni に渡す。
  3. systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
       python3 -I projects/_ideas/tokyo-tower-reach/trial/01_reach.py --mesh <T001102.parquet> --muni <municipalities.parquet>
出力: tmp/.cache/tokyo-tower-reach/mesh_reach.parquet

方法:
- 送信点から半径 300 km 以内の人口のあるメッシュの中心まで、125 m 間隔の断面を引く。海は 0 m。
- 地球の半径を 4/3 倍にして、送信アンテナと受信アンテナ (地上 10 m) を結ぶ線を地形がさえぎるかを見る。
  margin は、受信点で見通すのに足りない高さ (m、正なら見通せて、負なら山か地平線の陰)。
- loss は ITU-R P.526 の Bullington の構成による回折損失 (dB)。平らな地球の損失の差し引き (delta-Bullington) は
  入れていないので、地平線の近くと海の上では実際より弱い損失になる (届く範囲を広めに見る向き)。
- 建物、木、反射、混信、天気は考えない。
"""
import argparse
import io
import math
from pathlib import Path

import duckdb
import numba as nb
import numpy as np
from PIL import Image

REPO = Path(__file__).resolve().parents[4]
CACHE = REPO / 'tmp' / '.cache' / 'gsi' / 'dem_png' / '11'
OUT = REPO / 'tmp' / '.cache' / 'tokyo-tower-reach'
Z = 11
RE = 6371000.0 * 4 / 3
TT = (139.74544, 35.65858)
ST = (139.81070, 35.71006)
# 名前: (経度, 緯度, アンテナの海抜 m, 周波数 MHz)
CASES = {
    'tt333': (*TT, 18 + 333.0, 100.0),   # 塔の先端。上限の見積もり
    'tt300': (*TT, 18 + 300.0, 100.0),   # VHF アンテナの高さの仮の値
    'tt300hi': (*TT, 18 + 300.0, 200.0),  # 同じ高さで VHF の高い側 (4 から 12 チャンネル)
    'tt270': (*TT, 18 + 270.0, 520.0),   # デジタル (260 から 280 m)
    'st600': (*ST, 600.0, 520.0),        # スカイツリーのデジタル
    'tt125': (*TT, 18 + 125.0, 100.0),   # 比べるため: 低い塔だったら
    'tt173': (*TT, 18 + 173.0, 100.0),   # 1950 年代の民放の塔ほどの高さだったら
}


def mosaic():
    tiles = [(int(x.name), int(y.stem)) for x in CACHE.iterdir() for y in x.glob('*.png')]
    x0 = min(t[0] for t in tiles); y0 = min(t[1] for t in tiles)
    x1 = max(t[0] for t in tiles); y1 = max(t[1] for t in tiles)
    g = np.zeros(((y1 - y0 + 1) * 256, (x1 - x0 + 1) * 256), np.float32)
    for x, y in tiles:
        b = (CACHE / str(x) / f'{y}.png').read_bytes()
        if not b:
            continue
        a = np.asarray(Image.open(io.BytesIO(b)).convert('RGB')).astype(np.int64)
        raw = (a[..., 0] << 16) | (a[..., 1] << 8) | a[..., 2]
        h = np.where(raw < 2 ** 23, raw, raw - 2 ** 24) * 0.01
        h[raw == 2 ** 23] = 0
        g[(y - y0) * 256:(y - y0 + 1) * 256, (x - x0) * 256:(x - x0 + 1) * 256] = np.maximum(h, 0)
    return g, x0, y0


@nb.njit(fastmath=True)
def height(g, x0, y0, lon, lat):
    n = 2.0 ** Z
    px = ((lon + 180) / 360 * n - x0) * 256 - 0.5
    py = ((1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n - y0) * 256 - 0.5
    ix = int(px); iy = int(py)
    if ix < 0 or iy < 0 or ix >= g.shape[1] - 1 or iy >= g.shape[0] - 1:
        return 0.0
    tx = px - ix; ty = py - iy
    return (g[iy, ix] * (1 - tx) + g[iy, ix + 1] * tx) * (1 - ty) + (g[iy + 1, ix] * (1 - tx) + g[iy + 1, ix + 1] * tx) * ty


@nb.njit(fastmath=True)
def knife(v):
    if v <= -0.78:
        return 0.0
    return 6.9 + 20 * math.log10(math.sqrt((v - 0.1) ** 2 + 1) + v - 0.1)


@nb.njit(parallel=True)
def reach(g, x0, y0, lon0, lat0, htx, f, lons, lats, hrx_over):
    N = lons.size
    dist = np.zeros(N); margin = np.zeros(N); loss = np.zeros(N); ground = np.zeros(N); obs = np.zeros(N)
    lam = 299.792 / f
    p1 = math.radians(lat0); l1 = math.radians(lon0)
    for i in nb.prange(N):
        p2 = math.radians(lats[i]); l2 = math.radians(lons[i])
        s = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin((l2 - l1) / 2) ** 2
        c = 2 * math.asin(math.sqrt(s)); D = c * 6371000.0
        hg = height(g, x0, y0, lons[i], lats[i]); hr = hg + hrx_over
        dist[i] = D; ground[i] = hg
        if D < 1000:
            margin[i] = 999; continue
        n = int(D / 125)
        S = math.sin(c)
        st = -1e9; sr = -1e9; vmax = -1e9; dobs = 0.0
        slos = (hr - htx) / D
        for k in range(4, n):   # 送信点のすぐ近くの 500 m は除く
            d = k * 125.0
            if D - d < 200:
                break
            t = d / D
            A = math.sin((1 - t) * c) / S; B = math.sin(t * c) / S
            x = A * math.cos(p1) * math.cos(l1) + B * math.cos(p2) * math.cos(l2)
            y = A * math.cos(p1) * math.sin(l1) + B * math.cos(p2) * math.sin(l2)
            z = A * math.sin(p1) + B * math.sin(p2)
            la = math.degrees(math.atan2(z, math.sqrt(x * x + y * y))); lo = math.degrees(math.atan2(y, x))
            h = height(g, x0, y0, lo, la) + d * (D - d) / (2 * RE)
            a = (h - htx) / d
            if a > st:
                st = a; dobs = d
            b = (h - hr) / (D - d)
            if b > sr:
                sr = b
            v = (h - (htx * (D - d) + hr * d) / D) * math.sqrt(2 * D / (lam * d * (D - d)))
            if v > vmax:
                vmax = v
        margin[i] = (slos - st) * D; obs[i] = dobs
        if st < slos:
            luc = knife(vmax)
        else:
            db = (hr - htx + sr * D) / (st + sr)
            vb = (htx + st * db - (htx * (D - db) + hr * db) / D) * math.sqrt(2 * D / (lam * db * (D - db)))
            luc = knife(vb)
        loss[i] = luc + (1 - math.exp(-luc / 6)) * (10 + 0.02 * D / 1000)
    return dist, margin, loss, ground, obs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--mesh', required=True); ap.add_argument('--muni', required=True)
    a = ap.parse_args()
    nb.set_num_threads(3)
    OUT.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect()
    con.execute("set memory_limit='2GB'; set threads=2; load spatial")
    # 250 m メッシュ: 8 桁の 1 km + 2 分割を 2 回 (1 南西 2 南東 3 北西 4 北東)
    con.execute(f"""
    create table m as with t as (
      select KEY_CODE k, sum(try_cast(T001102001 as bigint)) pop from '{a.mesh}'
      where length(KEY_CODE)=10 and try_cast(T001102001 as bigint) > 0 group by 1),
    u as (select k, pop, cast(k[1:2] as int) a1, cast(k[3:4] as int) a2, cast(k[5:5] as int) b1, cast(k[6:6] as int) b2,
      cast(k[7:7] as int) c1, cast(k[8:8] as int) c2, cast(k[9:9] as int)-1 q, cast(k[10:10] as int)-1 r from t)
    select k, pop, a1/1.5 + b1/12 + c1/120 + (q//2)/240 + (r//2)/480 + 1/960 as lat,
      a2 + 100 + b2/8 + c2/80 + (q%2)/160 + (r%2)/320 + 1/640 as lon from u""")
    print('mesh', con.execute('select count(*), sum(pop) from m').fetchall())
    df = con.execute(f"""select * from m where 6371*2*asin(sqrt(pow(sin(radians(lat-{TT[1]})/2),2)
      + cos(radians(lat))*cos(radians({TT[1]}))*pow(sin(radians(lon-{TT[0]})/2),2))) < 300""").df()
    print('within 300km', len(df), df['pop'].sum(), flush=True)
    g, x0, y0 = mosaic()
    print('dem', g.shape, g.max(), flush=True)
    lo = df.lon.to_numpy(np.float64); la = df.lat.to_numpy(np.float64)
    for name, (x, y, h, f) in CASES.items():
        d, m, L, gr, ob = reach(g, x0, y0, x, y, h, f, lo, la, 10.0)
        df[f'm_{name}'] = m; df[f'L_{name}'] = L; df[f'd_{name}'] = d
        if name == 'tt300':
            df['ground'] = gr; df['d_obs'] = ob
        print(name, 'LOS pop', int(df['pop'][m >= 0].sum()), flush=True)
    con.register('df', df)
    con.execute(f"""create table mu as select pref, city, ward, geometry, bbox from '{a.muni}' a
      where ward is not null or not exists (select 1 from '{a.muni}' b where b.pref_code=a.pref_code and b.city=a.city and b.ward is not null)""")
    con.execute(f"""copy (select df.*, mu.pref, mu.city, mu.ward from df left join mu on df.lon between mu.bbox.xmin and mu.bbox.xmax
      and df.lat between mu.bbox.ymin and mu.bbox.ymax and st_contains(mu.geometry, st_point(df.lon, df.lat)))
      to '{OUT}/mesh_reach.parquet' (format parquet)""")
    print(con.execute(f"select count(*), sum(pop), sum(pop) filter (pref is null) from '{OUT}/mesh_reach.parquet'").fetchall())
    print('== done ==')


if __name__ == '__main__':
    main()
