"""順位の確かめ直し。密度、海ぞいの決め方 (左右の幅 1 km と 2 km、割合 1/3 と 1/2)、幅の測り方を替える。
使い方は 01 と同じ囲みで python3 03_robust.py
出力: trial/out/robust.csv"""
import importlib.util, pickle, csv
from pathlib import Path
import numpy as np
H = Path(__file__).resolve().parent
s = importlib.util.spec_from_file_location('t', H/'01_towns.py'); T = importlib.util.module_from_spec(s); s.loader.exec_module(T)

def sides(t, dem, reach):
    la = np.radians(t['lat']); my = 111000.; mx = 111320*np.cos(la)
    x, y = t['path_lon']*mx, t['path_lat']*my; m = len(x); i = np.arange(0, m, 5); k = 10
    if m <= 3: return 0, 0
    tx = x[np.minimum(i+k, m-1)]-x[np.maximum(i-k, 0)]; ty = y[np.minimum(i+k, m-1)]-y[np.maximum(i-k, 0)]
    h = np.hypot(tx, ty)+1e-9; nx, ny = -ty/h, tx/h
    b = dem(x[i]/mx, y[i]/my); b = np.where(np.isnan(b), 0, b); r = []
    for sg in (1, -1):
        e = np.array([dem((x[i]+sg*nx*q)/mx, (y[i]+sg*ny*q)/my) for q in np.arange(100, reach+1, 100)])
        r.append((np.isnan(e).sum(0) >= 3, np.max(np.where(np.isnan(e), -99, e), 0) >= b+50))
    (s1, m1), (s2, m2) = r
    return float(np.mean((s1 & m2) | (s2 & m1))), float(np.mean(m1 & m2 & ~s1 & ~s2))

B = [('1千〜1万', 1e3, 1e4), ('1万〜10万', 1e4, 1e5), ('10万〜', 1e5, 1e9)]
if __name__ == '__main__':
    dem = T.Dem(); rows = []
    for f in ('towns_d300', 'towns_d1000', 'towns_d2000', 'towns_d4000', 'cities'):
        ts = pickle.load(open(T.C/f'{f}.pkl', 'rb'))
        for t in ts:
            t['s1'] = sides(t, dem, 1000)[0]; t['s2'] = sides(t, dem, 2000)[0]; t['r4'] = t['L']*1000/t['W4']
        for name, lo, hi in B:
            for rule, fn in (('1km,1/2', lambda t: t['s1'] >= .5), ('2km,1/2', lambda t: t['s2'] >= .5), ('2km,1/3', lambda t: t['s2'] >= 1/3), ('全体', lambda t: True)):
                g = [t for t in ts if lo <= t['pop'] < hi and t['L'] >= 2 and fn(t)]
                for key in ('ratio', 'r4'):
                    print(f'-- {f} {name} {rule} {key} ({len(g)})')
                    for n, t in enumerate(sorted(g, key=lambda t: -t[key])[:10], 1):
                        nm = '、'.join(a for a, _ in t['muni'][:3])
                        rows.append([f, name, rule, key, n, nm, t['pop'], round(t['L'], 2), round(t['W']), round(t['W4']), round(t['ratio'], 1), round(t['r4'], 1), round(t['s1'], 2), round(t['s2'], 2), round(t['lat'], 3), round(t['lon'], 3)])
                        if n <= (10 if f == 'towns_d1000' and rule[0] == '2' else 4): print('  ', *rows[-1][5:])
    with open(T.OUT/'robust.csv', 'w', newline='') as h:
        w = csv.writer(h); w.writerow('source,class,seaside_rule,key,rank,muni,pop,L_km,W_m,W4_m,ratio,ratio4,sea1km,sea2km,lat,lon'.split(',')); w.writerows(rows)
