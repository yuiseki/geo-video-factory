"""点の一覧 (parquet: code, pop, lat, lon) について、地平線の仰角 (方位 90〜270 度、1 度刻み) と冬至 2026-12-22 の日照分数を出す。

データ: 地理院 dem_png ズーム 12 (約 30 m、共有キャッシュ REPO/tmp/.cache/gsi/dem_png/12、s02 で揃える)。
方法: 1 次メッシュ (緯度 40 分 x 経度 1 度) ごとに、周り (南 0.25 度、東西 0.3/cos 度、北 0.05 度) の DEM を貼り合わせ、
      sunlib.horizon_profile で 25 km 先までの光線を読み、sunlib.sunshine_minutes で 1 分ごとに太陽と比べる。
出力: <out>.npz (code, pop, lat, lon, ground, sun_min, day_min, hor[float16, 方位 90..270])
使い方: ... uv run --no-project --with 'duckdb>=1.5.5' --with numpy --with numba --with pillow python -I s03_horizon_sun.py <in.parquet> <out_prefix> [block...]
"""
import sys, time, math
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import numpy as np, duckdb
from sunlib import load_mosaic, horizon_profile, sunshine_minutes, julian_day, DISTS, AZ0, AZ1, EYE

src, out = sys.argv[1], sys.argv[2]
only = set(sys.argv[3:])
con = duckdb.connect()
df = con.execute(f"select code, pop, lat, lon from '{src}' order by code").fetchall()
code = np.array([r[0] for r in df], dtype=np.int64); pop = np.array([r[1] for r in df], dtype=np.int64)
lat = np.array([r[2] for r in df]); lon = np.array([r[3] for r in df])
digits = len(str(code[0]))
block = code // 10 ** (digits - 4)
jd0 = julian_day(2026, 12, 22, 0.0) - 9 / 24
ground = np.zeros(len(code), np.float32); hor = np.zeros((len(code), AZ1 - AZ0 + 1), np.float16)
sun = np.zeros(len(code), np.int32); day = np.zeros(len(code), np.int32)
t0 = time.time()
for b in np.unique(block):
    if only and str(b) not in only: continue
    idx = np.where(block == b)[0]
    la, lo = lat[idx], lon[idx]
    m = 0.3 / math.cos(math.radians(la.max()))
    grid, x0, y0, z = load_mosaic((lo.min() - m, la.min() - 0.25, lo.max() + m, la.max() + 0.05))
    g, h = horizon_profile(grid, x0, y0, z, la, lo, DISTS, AZ0, AZ1, EYE)
    s, d = sunshine_minutes(la, lo, h, AZ0, jd0, 1440)
    ground[idx] = g; hor[idx] = h; sun[idx] = s; day[idx] = d
    print(b, len(idx), grid.shape, f'{time.time()-t0:.0f}s', int((s == 0).sum()), flush=True)
sel = np.isin(block, [int(x) for x in only]) if only else np.ones(len(code), bool)
np.savez(out + '.npz', code=code[sel], pop=pop[sel], lat=lat[sel], lon=lon[sel], ground=ground[sel], sun_min=sun[sel], day_min=day[sel], hor=hor[sel])
print('== done ==', f'{time.time()-t0:.0f}s')
