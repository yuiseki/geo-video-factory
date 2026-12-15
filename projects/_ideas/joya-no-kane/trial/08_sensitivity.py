"""「適応」(人口密度で鐘の届く距離を変える) の感度: 密度の区切りを 0.5 倍、1 倍、2 倍にしたときの都道府県の順位。

データ: tmp/.cache/joya-no-kane/gsi_mesh.parquet (03 の出力)
出力: trial/out/gsi_sensitivity.csv (区切りの倍率、届く距離 L80/L86 ごとに、全国の割合と、東京、鹿児島、沖縄の割合と順位)
使い方: systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
        uv run --no-project --with 'duckdb>=1.5.5' --with numpy python -I trial/08_sensitivity.py
"""
import csv, duckdb, numpy as np
REPO = '/home/yuiseki/Workspaces/repos/__yuiseki/geo-video-factory'
d = duckdb.connect().execute(f"SELECT pref, pop, dist FROM '{REPO}/tmp/.cache/joya-no-kane/gsi_mesh.parquet'").fetchall()
pref = np.array([r[0] for r in d]); pop = np.array([r[1] for r in d], float); dist = np.array([r[2] for r in d])
dens = pop / 0.0625; prefs = sorted(set(pref)); rows = []
for mult in (0.5, 1, 2):
    for tag, reach in (('outdoor_L80', (4008, 1355, 477, 156)), ('outdoor_L86', (6210, 2413, 901, 308)), ('indoor_L80', (593, 477, 273, 156))):
        b = np.array([1000, 4000, 10000]) * mult
        rr = np.where(dens < b[0], reach[0], np.where(dens < b[1], reach[1], np.where(dens < b[2], reach[2], reach[3])))
        ok = dist <= rr
        share = {p: pop[(pref == p) & ok].sum() / pop[pref == p].sum() for p in prefs}
        rank = {p: i + 1 for i, p in enumerate(sorted(prefs, key=lambda p: -share[p]))}
        rows.append([mult, tag, round(pop[ok].sum() / pop.sum(), 4)] + sum([[round(share[p], 4), rank[p]] for p in ('13', '46', '47', '27')], []))
        print(rows[-1])
with open(f'{REPO}/projects/_ideas/joya-no-kane/trial/out/gsi_sensitivity.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['density_cut_mult', 'scenario', 'japan_share', 'tokyo', 'tokyo_rank', 'kagoshima', 'kagoshima_rank', 'okinawa', 'okinawa_rank', 'osaka', 'osaka_rank']); w.writerows(rows)
