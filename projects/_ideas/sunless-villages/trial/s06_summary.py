"""s03 (250 m マスの中心、z12) と s05 (建物、細かい標高) の結果をまとめる。

出力: 標準出力の要約と trial/out/summary.json
- 250 m マス中心: 冬至の日照 0 分・2 時間未満・4 時間未満のマス数と人口、いちばん長いマス、都道府県ごとにいちばん短いマス
- 建物: 冬至 0 分の建物数、マス数、人口の目安 (マスの人口 x 0 分の建物の割合)、0 分が続く日数の最大、都道府県ごとの最短
使い方: ... uv run --no-project --with 'duckdb>=1.5.5' --with numpy python -I s06_summary.py <s03.npz> <s05.npz>
"""
import sys, json
import numpy as np, duckdb
J = '/sata_hdd_24tb/hf_data/__published/jp-admin-2026-09/data/municipalities.parquet'
A = '/sata_hdd_24tb/hf_data/__published/abr-src-2026-09/data/parquet'
OUT = '/home/yuiseki/Workspaces/repos/__yuiseki/geo-video-factory/projects/_ideas/sunless-villages/trial/out/summary.json'
d = np.load(sys.argv[1]); r = np.load(sys.argv[2]) if len(sys.argv) > 2 else None
con = duckdb.connect(); con.execute('install spatial; load spatial')
def where(lat, lon):
    x = con.execute(f"select pref, coalesce(city,'') || coalesce(' ' || ward,'') from '{J}' where st_contains(geometry, st_point({lon},{lat})) limit 1").fetchall()
    return ' '.join(x[0]) if x else '?'
res = {}
s, p = d['sun_min'], d['pop']
for th in (0, 60, 119, 239):
    m = s <= th
    res[f'cells_sun_le_{th}'] = [int(m.sum()), int(p[m].sum())]
res['total'] = [len(s), int(p.sum())]
i = int(np.argmax(s)); res['longest_cell'] = [int(d['code'][i]), float(d['lat'][i]), float(d['lon'][i]), int(s[i]), int(d['day_min'][i]), int(p[i]), where(d['lat'][i], d['lon'][i])]
# population-weighted distribution
o = np.argsort(s); cp = np.cumsum(p[o]) / p.sum()
res['pop_median_sun_min'] = int(s[o][np.searchsorted(cp, 0.5)])
print(json.dumps(res, ensure_ascii=False, indent=1))
if r is not None:
    dates = list(r['dates']); sol = dates.index('2026-12-22'); S = r['sun']
    zero = S[:, sol] == 0
    runs = np.zeros(len(S), int)
    for k in np.where(zero)[0]:
        a = b = sol
        while a > 0 and S[k, a - 1] == 0: a -= 1
        while b < S.shape[1] - 1 and S[k, b + 1] == 0: b += 1
        runs[k] = b - a + 1
    cells = r['cell']; ucell = np.unique(cells)
    est = 0.0; zc = []
    for c in ucell:
        m = cells == c; f = zero[m].mean()
        if f > 0:
            est += f * r['pop'][m][0]; zc.append((int(c), int(r['pop'][m][0]), int(zero[m].sum()), int(m.sum()), int(runs[m].max())))
    out = {'buildings': int(len(S)), 'buildings_zero': int(zero.sum()), 'cells_with_zero_building': len(zc), 'pop_est_zero': round(est),
           'buildings_lt120': int((S[:, sol] < 120).sum()), 'max_zero_run_days': int(runs.max())}
    print(json.dumps(out, ensure_ascii=False))
    res['buildings'] = out
    # top cells by zero-run length, with place
    zc.sort(key=lambda x: -x[4])
    top = []
    for c, pp, nz, nb, run in zc[:40]:
        m = np.where((cells == c) & zero)[0]; k = m[np.argmax(runs[m])]
        a = b = sol
        while a > 0 and S[k, a - 1] == 0: a -= 1
        while b < S.shape[1] - 1 and S[k, b + 1] == 0: b += 1
        row = dict(cell=c, pop=pp, zero_buildings=nz, buildings=nb, run_days=run, first=dates[a], last=dates[b], lat=round(float(r['lat'][k]), 5), lon=round(float(r['lon'][k]), 5), ground=round(float(r['ground'][k])), place=where(r['lat'][k], r['lon'][k]))
        top.append(row); print(row)
    res['top_zero_cells'] = top
json.dump(res, open(OUT, 'w'), ensure_ascii=False, indent=1)
