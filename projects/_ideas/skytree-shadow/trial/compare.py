"""冬至 (2026-12-22) の南中のときの、ほかの高い建物と富士山の影の長さ (平らな地面)、と本影の届く距離の目安。

データ: 位置と高さは各施設の公表値 (research/trivia.md で照合)。太陽は sun.py。
方法: 南中の見かけの高度で L = H / tan(alt)。本影の長さの目安は 幅 / (2 tan 0.2665 度) = 約 107.5 x 幅。
使い方: python -I compare.py
"""
import datetime as dt, math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from sun import sun_series, events, hm
import numpy as np
D = dt.date(2026, 12, 22)
items = [('東京スカイツリー', 35.710063, 139.8107, 634), ('東京タワー', 35.65858, 139.74543, 333),
         ('麻布台ヒルズ森JPタワー', 35.6606, 139.7403, 325.2), ('あべのハルカス', 34.6459, 135.5135, 300),
         ('ブルジュ・ハリファ (UTC+4)', 25.1972, 55.2744, 828), ('富士山 (剣ヶ峰)', 35.3606, 138.7274, 3776)]
for n, la, lo, H in items:
    m, az, alt, app = sun_series(D, la, lo, step_min=0.5)
    k = np.argmax(alt)
    print(f'{n}: 南中の見かけ高度 {app[k]:.2f} 度、影 {H / math.tan(math.radians(app[k])):.0f} m')
print('本影の目安 (幅 m -> 本影の長さ m):', [(w, round(w / (2 * math.tan(math.radians(0.2665))))) for w in (3, 10, 40, 60, 2700)])
# 地平線までの距離
for H in (634, 3776):
    print(H, 'm の地平線距離 (屈折 k=0.13):', round(math.sqrt(2 * 6371e3 * H / (1 - 0.13)) / 1000, 1), 'km')
