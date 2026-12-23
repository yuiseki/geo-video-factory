"""局の数と人口、世帯の関係。

使い方: python3 -I trial/02_compare.py <国勢調査 時系列 都道府県別人口の csv (e-Stat 000031524010)> <jp-admin-2026-09/data/prefectures.parquet>
比べる条件 (計算の前に決めた):
  単位は放送対象地域。東名阪の 3 つの広域圏 (16 都府県) は、県ごとに局の数を決めていないので除く。
  岡山と香川、鳥取と島根は足して 1 つにする。残りは 29 の地域。
  人口は、国が「最低 4 チャンネル」の目標を掲げた 1986 年に近い 1985 年の国勢調査を主にし、2015 年を副にする。
  世帯は 2020 年の国勢調査 (手元の行政界データに入っている値)。
  見る物は 3 つ。順位の相関 (スピアマン)。人口だけで局の数を当てる一番よい境目と、外れた地域。人口の順位と局の数の順位の差。
"""
import csv, sys
from pathlib import Path
import duckdb, numpy as np
from scipy.stats import spearmanr
HERE = Path(__file__).parent
P = list(csv.DictReader(open(HERE / 'out/prefs.csv')))
n = {r['pref']: int(r['taisho']) for r in P}
strip = lambda s: s if s == '北海道' else s[:-1]
raw = open(sys.argv[1], 'rb').read()
txt = raw.decode('utf-8') if raw[:3] == b'\xef\xbb\xbf' else raw.decode('cp932')
pop = {}
for r in csv.reader(txt.splitlines()):
    if len(r) > 6 and r[0].isdigit() and r[0] != '00' and r[4] in ('1970', '1985', '2015'):
        pop[(strip(r[1]), int(r[4]))] = int(r[6])
hh = {strip(a): b for a, b in duckdb.sql(f"select pref, households from '{sys.argv[2]}'").fetchall()}
WIDE = '東京 神奈川 埼玉 千葉 茨城 栃木 群馬 愛知 岐阜 三重 大阪 京都 兵庫 滋賀 奈良 和歌山'.split()
G = [('岡山+香川', ['岡山', '香川']), ('鳥取+島根', ['鳥取', '島根'])]
G += [(p, [p]) for p in n if p not in WIDE + ['岡山', '香川', '鳥取', '島根']]
assert len(G) == 29
T = [dict(a=a, n=n[m[0]], p70=sum(pop[(x, 1970)] for x in m), p85=sum(pop[(x, 1985)] for x in m), p15=sum(pop[(x, 2015)] for x in m), hh=sum(hh[x] for x in m)) for a, m in G]
N = np.array([t['n'] for t in T])
for k in ('p70', 'p85', 'p15', 'hh'):
    v = np.array([t[k] for t in T]); print(k, 'スピアマン', np.round(spearmanr(v, N), 4))
    # 1<2<3<4<5 の境目を動的計画で選ぶ (外れの数が最小)
    o = np.argsort(v); s = N[o]; best = {0: (0, [])}
    import itertools
    bst = None
    for cut in itertools.combinations_with_replacement(range(30), 4):
        pr = np.zeros(29, int) + 1
        for c in cut: pr[c:] += 1
        e = int((pr != s).sum())
        if bst is None or e < bst[0]: bst = (e, cut, pr.copy())
    print('  当て方の外れ', bst[0], '/ 29  外れた地域', [(T[i]['a'], int(N[i]), int(q)) for i, q in zip(o, bst[2]) if q != N[i]])
for t in sorted(T, key=lambda t: t['p85']): print(t['a'], t['n'], f"1985 {t['p85']/1e4:.1f} 万  2015 {t['p15']/1e4:.1f} 万  世帯 {t['hh']/1e4:.1f} 万  1 局あたり 1985 {t['p85']/t['n']/1e4:.1f} 万人")
with open(HERE / 'out/areas.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, T[0]); w.writeheader(); w.writerows(T)
