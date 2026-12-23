"""長野市誌の「菅平・四阿山をかすめてくる電波を湯谷方面でかろうじて受信」を、断面の計算で確かめる。

再現の手順: 01 のあと、リポジトリの根から
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
    python3 -I projects/_ideas/tokyo-tower-reach/trial/04_nagano.py --osm <OSM の parquet のフォルダ>
湯谷小学校と四阿山の位置は OSM の抽出 (2026-08-31、ODbL) から引く。
送信は、市誌の時期 (1957 年より前) に近い千代田の塔 (仮に海抜 200 m) と、東京タワー (地上 300 m) の 2 通り。
"""
import argparse
import importlib.util
import math
from pathlib import Path

import duckdb
import numpy as np

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('reach01', HERE / '01_reach.py')
m1 = importlib.util.module_from_spec(spec); spec.loader.exec_module(m1)

ap = argparse.ArgumentParser(); ap.add_argument('--osm', required=True); a = ap.parse_args()
c = duckdb.connect(); c.execute("set threads=2; set memory_limit='3GB'")
inv = lambda x, y: (x / 20037508.34 * 180, math.degrees(2 * math.atan(math.exp(y / 6378137.0)) - math.pi / 2))
P = {}
for t in ('point', 'polygon'):
    for n, x, y in c.execute(f"""select name, (bbox.xmin+bbox.xmax)/2, (bbox.ymin+bbox.ymax)/2 from '{a.osm}/planet_osm_{t}.parquet'
        where (name like '%湯谷小学校%' or name in ('四阿山','根子岳','菅平高原')) and bbox.xmin between 15370000 and 15420000 and bbox.ymin between 4360000 and 4400000""").fetchall():
        P.setdefault(n, inv(x, y)); print(t, n, inv(x, y))
yu = next(v for k, v in P.items() if '湯谷' in k); az = P['四阿山']
g, x0, y0 = m1.mosaic()
df = c.sql(f"select lon, lat, pop from '{m1.OUT}/mesh_reach.parquet' where city='長野市'").df()
lo = np.concatenate([[yu[0]], df.lon]); la = np.concatenate([[yu[1]], df.lat]); p = np.concatenate([[0], df['pop']])
for tn, tx, ty, hh, erp in [('千代田の塔 (仮)', 139.734, 35.684, 200.0, 240), ('東京タワー', *m1.TT, 318.0, 240)]:
    d, m, L, gr, ob = m1.reach(g, x0, y0, tx, ty, hh, 100.0, lo, la, 10.0)
    e = 106.9 + 10 * math.log10(erp) - 20 * np.log10(d / 1000) - L
    t = ob / d; ox = tx + (lo - tx) * t; oy = ty + (la - ty) * t
    r = np.hypot((ox - az[0]) * 89.5, (oy - az[1]) * 111)
    near = r < 5
    print(tn, '湯谷小:', f'{d[0]/1000:.1f} km, 地面 {gr[0]:.0f} m, 山の頂点まで {ob[0]/1000:.1f} km, 四阿山の山頂から {r[0]:.1f} km, 損失 {L[0]:.1f} dB, 電界 {e[0]:.1f}')
    print('  市内の順位 (電界が湯谷小より強い所に住む人の割合)', round(100 * p[e > e[0]].sum() / p.sum(), 1), '%')
    print('  四阿山の 5 km 以内が見通しの限界になる住民', int(p[near].sum()), ' 40 dBuV/m 以上の住民', int(p[e >= 40].sum()), '/', int(p.sum()))
print('== done ==')
