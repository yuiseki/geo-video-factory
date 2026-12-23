"""人口で説明できない分と、区域の外の電波の届き方に関係があるか。02 と 03 の後に動かす。
使い方: python3 trial/06_residual.py <mesh_reach.parquet>
28 の地域 (02 の 29 から沖縄を除く)。残差 = 局の数 - (1985 年の人口の対数に対する直線の当てはめ)。
"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
from scipy.stats import spearmanr
O = Path(__file__).parent / 'out'
d = pd.read_parquet(sys.argv[1]); d = d[d.p != '沖縄']
a = d.assign(o=d['pop'] * d.out).groupby('area')[['pop', 'o']].sum(); a['pct'] = 100 * a.o / a['pop']
t = pd.read_csv(O / 'areas.csv'); t['area'] = t.a.replace({'岡山+香川': '岡山香川', '鳥取+島根': '鳥取島根'}); m = t.merge(a, left_on='area', right_index=True)
x = np.log(m.p85); m['res'] = m.n - np.poly1d(np.polyfit(x, m.n, 1))(x)
print(len(m), spearmanr(m.res, m.pct)); print(m.sort_values('res')[['a', 'n', 'res', 'pct']].round(2).to_string())
q = d[d.p == '佐賀']; print((q.assign(o=q['pop'] * q.out).groupby('city')[['o', 'pop']].sum().pipe(lambda z: 100 * z.o / z['pop'])).round(1).to_dict())
