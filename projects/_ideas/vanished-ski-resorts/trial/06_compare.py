"""research/prereg.md に先に書いた 8 つの条件だけで、残った所と消えた所を比べる。出力: 標準出力、research/compare.csv、research/sites.csv"""
import json, csv, math
from pathlib import Path
import numpy as np
from scipy.stats import mannwhitneyu, rankdata
REPO = Path(__file__).resolve().parents[4]; C = REPO / 'tmp/.cache/vanished-ski-resorts'; R = Path(__file__).resolve().parents[1] / 'research'
S = json.loads((C / 'measured.json').read_text()); W = json.loads((C / 'snow.json').read_text())
REG = {}
for k, v in dict(北海道='北海道', 東北='青森県 岩手県 宮城県 秋田県 山形県 福島県', 関東甲信越='茨城県 栃木県 群馬県 埼玉県 千葉県 東京都 神奈川県 山梨県 長野県 新潟県', 東海北陸='富山県 石川県 福井県 岐阜県 静岡県 愛知県 三重県').items():
    for p in v.split(): REG[p] = k
def km(a, b, c, d): return math.hypot((a - c) * 111.2, (b - d) * 111.2 * math.cos(math.radians((a + c) / 2)))
N = []
for w in W:
    v = [w['years'][str(y)] for y in range(1991, 2021) if str(y) in w['years']]
    if len(v) >= 20: N.append((w['lat'], w['lon'], float(np.mean(v)), w['name'], w['z']))
for s in S:
    s['reg'] = REG.get(s['pref'], '西日本')
    if not s['prec']: continue
    if 'wp_top' in s: s['T'], s['B'] = s['wp_top'], s['wp_base']
    elif 'top' in s and s['top'] - s['base'] >= 15: s['T'], s['B'] = s['top'], s['base']
    if 'T' in s: s['V'] = s['T'] - s['B']
    if 'top' in s and s['top'] - s['base'] >= 15: s['V2'] = s['top'] - s['base']
    if 'asp_dem' in s: s['north'] = int(s['asp_dem'] >= 315 or s['asp_dem'] <= 45)
    n = min(N, key=lambda t: km(s['lat'], s['lon'], t[0], t[1])); d = km(s['lat'], s['lon'], n[0], n[1])
    if d <= 25: s['snow'], s['snow_st'] = round(n[2], 1), n[3]
F = [s for s in S if s['prec'] and not (s['state'] == 'closed' and s['year'] and s['year'] < 1990)]
COND = [('高低差 m', 'V', None), ('いちばん高い所 m', 'T', None), ('いちばん低い所 m', 'B', None), ('北向きの割合', 'north', None), ('三大都市まで km (北海道を除く)', 'city_km', '北海道'), ('インターチェンジまで km', 'ic_km', None), ('15 km 以内のほかのスキー場', 'near15', None), ('近くの観測所の最深積雪 cm', 'snow', None)]
rng = np.random.default_rng(20261223)


def test(F, k, ex):
    a = [(s[k], s['reg'], s['state']) for s in F if k in s and s['reg'] != ex]
    x = np.array([t[0] for t in a], float); g = np.array([t[1] for t in a]); o = np.array([t[2] == 'open' for t in a])
    if o.sum() < 8 or (~o).sum() < 8: return None
    u = mannwhitneyu(x[o], x[~o]); auc = u.statistic / o.sum() / (~o).sum()
    # 地域の中だけで並べ替える: 地域ごとの順位の和
    z = np.empty(len(x)); 
    for r in set(g): i = g == r; z[i] = (rankdata(x[i]) - .5) / i.sum()   # 同じ値は平均の順位
    obs = z[o].mean() - z[~o].mean(); c = 0
    for _ in range(4000):
        q = o.copy()
        for r in set(g): i = np.where(g == r)[0]; q[i] = rng.permutation(q[i])
        c += abs(z[q].mean() - z[~q].mean()) >= abs(obs) - 1e-12
    f = np.mean if k == 'north' else np.median
    return dict(open_n=int(o.sum()), closed_n=int((~o).sum()), open=round(float(f(x[o])), 2), closed=round(float(f(x[~o])), 2), auc=round(float(auc), 3), p=float(u.pvalue), p_region=(c + 1) / 4001, open_mean=round(float(x[o].mean()), 1), closed_mean=round(float(x[~o].mean()), 1))


out = []
for lab, G in (('主', F), ('年の分かる所だけ', [s for s in F if s['state'] == 'open' or s['year']]), ('位置が正確な所だけ', [s for s in F if s['prec'] == 'exact'])):
    rs = [(n, k, test(G, k, e)) for n, k, e in COND]; ps = sorted((r['p'], n) for n, k, r in rs if r); h = {}; m = 0
    for i, (p, n) in enumerate(ps): m = max(m, min(1, p * (len(ps) - i))); h[n] = m
    print('==', lab, sum(s['state'] == 'open' for s in G), sum(s['state'] == 'closed' for s in G))
    for n, k, r in rs:
        if r: r['p_holm'] = h[n]; out.append(dict(set=lab, cond=n, **r)); print(f"{n}: 残 {r['open']} (平均 {r['open_mean']}, n={r['open_n']}) 消 {r['closed']} (平均 {r['closed_mean']}, n={r['closed_n']}) AUC {r['auc']} p {r['p']:.2g} holm {r['p_holm']:.2g} 地域内 {r['p_region']:.2g}")
print('自分で測った値だけの高低差', test(F, 'V2', None))
w = csv.DictWriter(open(R / 'compare.csv', 'w'), list(out[0])); w.writeheader(); w.writerows(out)
K = ['id', 'name', 'pref', 'reg', 'state', 'year', 'prec', 'src', 'lat', 'lon', 'B', 'T', 'V', 'base', 'top', 'asp_dem', 'city', 'city_km', 'ic_km', 'near15', 'snow', 'snow_st']
w = csv.DictWriter(open(R / 'sites.csv', 'w'), K, extrasaction='ignore'); w.writeheader(); w.writerows(S)
print('-- 高低差の幅ごとの、消えた割合 (標高の分かる所)')
v = [s for s in F if 'V' in s]
for a, b in ((0, 100), (100, 200), (200, 300), (300, 500), (500, 800), (800, 2000)):
    q = [s for s in v if a <= s['V'] < b]; c = sum(s['state'] == 'closed' for s in q); print(a, b, len(q), c, round(c / max(1, len(q)), 2))
print('-- 三大都市からの距離ごと (北海道を除く)')
q0 = [s for s in F if s['reg'] != '北海道']
for a, b in ((0, 60), (60, 100), (100, 150), (150, 200), (200, 300), (300, 900)):
    q = [s for s in q0 if a <= s['city_km'] < b]; c = sum(s['state'] == 'closed' for s in q); print(a, b, len(q), c, round(c / max(1, len(q)), 2))
print('-- 地域ごと (位置の有無によらず、一覧の行)')
import collections
A = [s for s in S if not (s['state'] == 'closed' and s['year'] and s['year'] < 1990)]
for r in ('北海道', '東北', '関東甲信越', '東海北陸', '西日本'):
    q = [s for s in A if s['reg'] == r]; c = sum(s['state'] == 'closed' for s in q); print(r, len(q), c, round(c / len(q), 2))
c = collections.Counter(s['pref'] for s in A if s['state'] == 'closed'); print(c.most_common(12)); print('枠', len(A), sum(s['state'] == 'closed' for s in A), '年あり', sum(bool(s['year']) for s in A))
