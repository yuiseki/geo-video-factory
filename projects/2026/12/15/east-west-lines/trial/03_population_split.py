"""境目の線ごとに、東と西の人口を出す。人口をちょうど半分に分ける経線と斜めの線も出す。

データ:
  REPO/tmp/.cache/east-west-lines/mesh_muni.parquet (01_mesh_assign.py の出力、2020 年国勢調査 1 km メッシュ)
  trial/out/kakei_beef_pork.json (02_kakei_beef_pork.py の出力)
  /sata_hdd_24tb/hf_data/__published/jp-admin-2026-09/data/prefectures.parquet (県の公表人口、突き合わせ用)
方法:
  lines.py の線の関数を 1 km メッシュの中心に当て、東 (E)、西 (W)、混在 (M)、定義なし の人口を足す。
  人口の経度の加重中央値 = 人口を東西に半分に分ける経線。
  斜めの線: 人口のあるメッシュ (面積の重み) の主軸を列島の向きとし、その向きへの射影の加重中央値で切る。
  メッシュごとに「東と言う線の数」(混在は 0.5) を数え、あいまいな帯を出す。
出力: trial/out/split_by_line.json、trial/out/mesh_eastcount.parquet、標準出力
使い方:
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    uv run --no-project --python-preference only-managed --with 'duckdb>=1.5.5' --with numpy --with pandas --with pyarrow python -I trial/03_population_split.py
"""
import json, math, pathlib, sys
import duckdb, numpy as np
REPO = pathlib.Path('/home/yuiseki/Workspaces/repos/__yuiseki/geo-video-factory')
HERE = REPO / 'projects/2026/12/15/east-west-lines/trial'
sys.path.insert(0, str(HERE))
import lines as L

c = duckdb.connect()
df = c.execute(f"select * from '{REPO}/tmp/.cache/east-west-lines/mesh_muni.parquet'").df()
pref_pop = dict(c.execute("select pref, population from '/sata_hdd_24tb/hf_data/__published/jp-admin-2026-09/data/prefectures.parquet'").fetchall())
kakei = json.loads((HERE / 'out/kakei_beef_pork.json').read_text())['by_pref']
ratio = {k: v['ratio'] for k, v in kakei.items()}
TOTAL = int(df['pop'].sum())
print('total', TOTAL)

# 既知の値との突き合わせ: 県別人口
mp = df.groupby('pref')['pop'].sum()
diffs = sorted(((mp[p] - pref_pop[p]) / pref_pop[p] * 100, p) for p in pref_pop)
print('県別人口 メッシュ - 公表値 (%) 最小', diffs[0], '最大', diffs[-1])

lon = df['lon'].to_numpy(); lat = df['lat'].to_numpy(); pop = df['pop'].to_numpy(); c5 = df['code5'].to_numpy()
res = {}
lines = []
for lid, name, fn, prec in L.LINES:
    if lid == 'beef':
        fn = L.make_beef(ratio)
    lab = np.array([fn(a, b, k) for a, b, k in zip(lon, lat, c5)], dtype=object)
    lines.append((lid, lab))
    e = int(pop[lab == 'E'].sum()); w = int(pop[lab == 'W'].sum()); m = int(pop[lab == 'M'].sum()); n = int(pop[pd_isna(lab)].sum()) if False else int(pop[np.array([x is None for x in lab])].sum())
    res[lid] = {'name': name, 'precision': prec, 'east': e, 'west': w, 'mixed': m, 'undefined': n,
                'east_share_pct': round(e / (e + w + m) * 100, 1)}
    print(f"{lid:10s} 東 {e/1e6:6.2f}M 西 {w/1e6:6.2f}M 混在 {m/1e6:5.2f}M 定義なし {n/1e6:4.2f}M 東の割合 {res[lid]['east_share_pct']}%  {name}")

# 牛肉の閾値の感度
for th in [0.619, 0.65, 2/3, 0.75, 1.0]:
    e = sum(pop[i] for i in range(len(pop)) if ratio[c5[i][:2]] < th)
    print('beef th', round(th, 3), '東 (豚の国)', round(e / 1e6, 2), 'M', [k for k, v in sorted(ratio.items()) if v >= th])

# 人口を半分に分ける経線
o = np.argsort(lon); cs = np.cumsum(pop[o])
half_lon = lon[o][np.searchsorted(cs, TOTAL / 2)]
print('人口の半分の経線', half_lon)
near = df[(abs(df.lon - half_lon) < 0.007)].groupby(['pref', 'city'])['pop'].sum().sort_values(ascending=False)
print('経線上の市町村 (人口の多い順)', near.head(15).to_dict())
res['half_meridian'] = {'lon': float(half_lon), 'cities_on_line': {f'{a} {b}': int(v) for (a, b), v in near.head(30).items()}}

# 斜めの線: 人のいるメッシュ (重みなし) の主軸
X = np.c_[(lon - lon.mean()) * math.cos(math.radians(36)), lat - lat.mean()]
w_, v_ = np.linalg.eigh(np.cov(X.T))
ax = v_[:, np.argmax(w_)]
if ax[0] < 0: ax = -ax
bearing = math.degrees(math.atan2(ax[0], ax[1]))  # 北から時計回り
proj = X @ ax
o = np.argsort(proj); cs = np.cumsum(pop[o]); pm = proj[o][np.searchsorted(cs, TOTAL / 2)]
print('列島の主軸の向き (北から時計回り度)', round(bearing, 1))
sel = abs(proj - pm) < 0.006
near2 = df[sel].groupby(['pref', 'city'])['pop'].sum().sort_values(ascending=False)
print('斜めの線上の市町村', near2.head(15).to_dict())
pts = df[sel].sort_values('lat')
res['diagonal'] = {'axis_bearing_deg': round(bearing, 1), 'cities_on_line': {f'{a} {b}': int(v) for (a, b), v in near2.head(30).items()},
                   'line_ends': [[float(pts.lon.iloc[0]), float(pts.lat.iloc[0])], [float(pts.lon.iloc[-1]), float(pts.lat.iloc[-1])]]}
diag_lab = np.where(proj > pm, 'E', 'W')

# 経線と斜め線を線の一覧に足す
merid_lab = np.where(lon > half_lon, 'E', 'W')
res['half_meridian']['east'] = int(pop[merid_lab == 'E'].sum())

# あいまいな帯: メッシュごとに東と言う線の数
score = np.zeros(len(pop)); nlines = np.zeros(len(pop))
for lid, lab in lines:
    score += np.array([1.0 if x == 'E' else 0.5 if x == 'M' else 0.0 for x in lab])
    nlines += np.array([0.0 if x is None else 1.0 for x in lab])
df['east_count'] = score; df['n_lines'] = nlines
df['frac'] = score / nlines
always_e = pop[df.frac.to_numpy() == 1].sum(); always_w = pop[df.frac.to_numpy() == 0].sum()
amb = TOTAL - always_e - always_w
print('どの線でも東', always_e, 'どの線でも西', always_w, 'あいまい', amb)
res['band'] = {'always_east': int(always_e), 'always_west': int(always_w), 'ambiguous': int(amb), 'n_lines': len(lines)}
hist = df.groupby('east_count')['pop'].sum()
res['band']['pop_by_east_count'] = {str(k): int(v) for k, v in hist.items()}
print(hist)
mun = df.groupby(['pref', 'city']).apply(lambda g: (np.average(g.east_count, weights=g['pop']), g['pop'].sum()), include_groups=False)
amb_m = [(k, round(v[0], 2), int(v[1])) for k, v in mun.items() if 0 < v[0] < len(lines) - 0.001 and not (v[0] == len(lines))]
amb_m = [x for x in amb_m if 0.001 < x[1] < len(lines) - 0.001]
pf = df.groupby('pref').apply(lambda g: round(float(np.average(g.east_count, weights=g['pop'])), 2), include_groups=False).sort_values()
print('県ごとの東と言う線の数 (人口加重)', pf.to_dict())
res['band']['pref_mean_east_count'] = pf.to_dict()
res['band']['ambiguous_munis'] = len(amb_m)
# 文化の 2 本 (エスカレーター、牛肉) を除いた 9 本でのあいまいな帯
core = [lb for lid, lb in lines if lid not in ('escalator', 'beef')]
sc9 = sum(np.array([1.0 if x == 'E' else 0.5 if x == 'M' else 0.0 for x in lb]) for lb in core)
n9 = sum(np.array([0.0 if x is None else 1.0 for x in lb]) for lb in core)
f9 = sc9 / n9
df['east_count9'] = sc9
res['band9'] = {'always_east': int(pop[f9 == 1].sum()), 'always_west': int(pop[f9 == 0].sum()),
                'ambiguous': int(pop[(f9 > 0) & (f9 < 1)].sum())}
print('9 本: どの線でも東', res['band9'])
pf9 = df.groupby('pref').apply(lambda g: round(float(np.average(g.east_count9, weights=g['pop'])), 2), include_groups=False).sort_values()
res['band9']['pref_mean_east_count'] = pf9.to_dict()
print('9 本 県ごと', {k: v for k, v in pf9.to_dict().items() if 0 < v < 9})
amb9 = df[(f9 > 0) & (f9 < 1)].groupby(['pref']).agg(pop=('pop', 'sum'), cities=('city', 'nunique'))
print(amb9.sort_values('pop', ascending=False))
res['band9']['ambiguous_by_pref'] = {k: {'pop': int(r['pop']), 'cities': int(r['cities'])} for k, r in amb9.iterrows()}
# 線ごとのラベルをまとめた県の表
tab = {}
for lid, lab in lines:
    s = df.assign(l=lab).groupby('pref')['l'].agg(lambda x: ''.join(sorted(set(str(v) for v in x))))
    tab[lid] = s.to_dict()
res['pref_labels'] = tab
(HERE / 'out').mkdir(exist_ok=True)
(HERE / 'out/split_by_line.json').write_text(json.dumps(res, ensure_ascii=False, indent=1, default=float))
df[['key', 'lon', 'lat', 'pop', 'pref', 'city', 'code5', 'east_count', 'n_lines', 'east_count9']].assign(diag=diag_lab, merid=merid_lab).to_parquet(REPO / 'tmp/.cache/east-west-lines/mesh_eastcount.parquet')
