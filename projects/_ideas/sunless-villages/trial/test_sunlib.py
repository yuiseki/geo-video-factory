"""sunlib の太陽位置を国立天文台 暦計算室の値と比べる (東京 35.6581N 139.7414E、2026-12-22)。
NAOJ: 日の出 6:47 (方位 118.6)、南中 11:39 (高度 30.9)、日の入 16:32 (方位 241.4)。
出典: https://eco.mtk.nao.ac.jp/koyomi/dni/2026/s1312.html
使い方: uv run --no-project --with numpy --with numba --with pillow python -I test_sunlib.py
"""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from sunlib import julian_day, solar_position
lat, lon = 35.6581, 139.7414
jd0 = julian_day(2026, 12, 22, 0.0) - 9 / 24  # 00:00 JST
rise = sets = None; best = (-99, 0, 0)
for s in range(0, 86400, 10):
    az, alt = solar_position(jd0 + s / 86400, lat, lon)
    up = alt > -0.8333 - 0.019  # upper limb with NAOJ-like refraction 35'08"
    if up and rise is None: rise = (s, az)
    if not up and rise is not None and sets is None: sets = (s, az)
    if alt > best[0]: best = (alt, s, az)
f = lambda s: f'{s//3600}:{s%3600/60:04.1f}'
print('rise', f(rise[0]), round(rise[1], 1), 'transit', f(best[1]), round(best[0], 1), 'set', f(sets[0]), round(sets[1], 1))
assert abs(rise[0] - (6*3600+47*60+30)) < 90 and abs(sets[0] - (16*3600+32*60+30)) < 90
assert abs(rise[1] - 118.6) < 0.2 and abs(best[0] - 30.9) < 0.1
print('OK')
