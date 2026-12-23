"""細い街と、人口がほぼ同じ丸い街を比べる。いちばん丸い街も出す。

丸さ: かたまりの広さと、重心のまわりの散らばり (慣性モーメント) の比。真円で 1、細いほど 0 に近い。
      マスが少ないと偶然で決まるので、1 万人以上だけを順位にする。
丸い街の選び方 (比べる前に決めた): 人口の差が 2 割以内の街のうち、丸さが 1 位の街。
指標: 端から端までの道のり、住民 2 人を選んだ時の平均の直線距離、街の中心の線から 500 m 以内に住む割合、
      駅の数 (OpenStreetMap、街のマスから 500 m 以内)、駅から 800 m 以内に住む割合。歩く速さは分速 80 m。
使い方 (01 と同じ囲みと HF_DATA で): python3 06_compare.py   出力: trial/out/compare.csv、round.csv
"""
import csv, math, os, pickle
from pathlib import Path
import duckdb, numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.distance import cdist
H = Path(__file__).resolve().parent; C = H.parents[3]/'tmp/.cache/narrowest-towns'
D = {d: pickle.load(open(C/f'towns_d{d}.pkl', 'rb')) for d in (1000, 2000, 4000)}
R = 6378137.
st = duckdb.connect().execute(f"""select name, (bbox.xmin+bbox.xmax)/2 x, (bbox.ymin+bbox.ymax)/2 y from '{os.environ['HF_DATA']}/osm-japan-src-2026-08/data/parquet/planet_osm_point.parquet'
  where railway in ('station','halt') and coalesce(name,'')<>'' and not coalesce(cast(tags as varchar),'') like '%disused%'""").fetchall()
sn = [s[0] for s in st]; slo = np.degrees([s[1]/R for s in st]); sla = np.degrees(2*np.arctan(np.exp(np.array([s[2] for s in st])/R))-np.pi/2)
nm = lambda t: '、'.join(a for a, _ in t['muni'][:3])

def stats(t):
    mx, my = 111320*math.cos(math.radians(t['lat'])), 111000
    P = np.c_[((t['c']+.5)/320+122)*mx, ((t['r']+.5)/480+20)*my]; w = t['p']/t['p'].sum()
    d, _ = cKDTree(np.c_[t['path_lon']*mx, t['path_lat']*my]).query(P)
    S = np.c_[slo*mx, sla*my]; k = cKDTree(P).query(S)[0] <= 500
    names = sorted({n for n, q in zip(sn, k) if q}); ds = cKDTree(S[k]).query(P)[0] if k.any() else np.full(len(P), 9e9)
    pair = float(w@cdist(P, P)@w) if len(P) < 6000 else float('nan')
    s3 = np.c_[t['path_lon']*mx, t['path_lat']*my]
    return dict(name=nm(t), lat=round(t['lat'], 3), lon=round(t['lon'], 3), pop=t['pop'], area=round(t['area'], 2), dens=round(t['pop']/t['area']), L=round(t['L'], 1), W=round(t['W']), ratio=round(t['ratio'], 1), round=round(t['round'], 3),
                walk_min=round(t['L']*1000/80), pair_km=round(pair/1000, 2), line500=round(float(w[d <= 500].sum()), 3), nst=len(names), st800=round(float(w[ds <= 800].sum()), 3), stations=' '.join(names))
rows = []
for la, lo, lab in ((35.123, 138.596, '由比蒲原'), (34.330, 135.182, '岬阪南'), (36.566, 140.638, '日立'), (33.299, 131.488, '別府')):
    t = min(D[1000], key=lambda t: (t['lat']-la)**2+(t['lon']-lo)**2)
    q = sorted((u for u in D[1000] if abs(u['pop']/t['pop']-1) <= .2), key=lambda u: -u['round'])
    for u in [t]+q[:2]: rows.append(dict(set=lab, **stats(u))); print(rows[-1], flush=True)
    pk = [stats(u) for u in q if u is not t]
    print('  同じ人口の', len(pk), '街の中央値: L', np.median([s['L'] for s in pk]), 'pair', np.nanmedian([s['pair_km'] for s in pk]), 'line500', np.median([s['line500'] for s in pk]), 'nst', np.median([s['nst'] for s in pk]), 'st800', np.median([s['st800'] for s in pk]), 'line500の順位', 1+sum(s['line500'] > rows[-3]['line500'] for s in pk), 'st800の順位', 1+sum(s['st800'] > rows[-3]['st800'] for s in pk))
with open(H/'out/compare.csv', 'w', newline='') as h:
    w = csv.DictWriter(h, rows[0]); w.writeheader(); w.writerows(rows)
with open(H/'out/round.csv', 'w', newline='') as h:
    w = csv.writer(h); w.writerow('density,class,rank,muni,pop,area_km2,L_km,round,ratio,lat,lon'.split(','))
    for d, ts in D.items():
        for b, lo, hi in (('1万〜10万', 1e4, 1e5), ('10万〜', 1e5, 1e9)):
            for i, t in enumerate(sorted((t for t in ts if lo <= t['pop'] < hi), key=lambda t: -t['round'])[:10], 1):
                r = [d, b, i, nm(t), t['pop'], round(t['area'], 2), round(t['L'], 1), round(t['round'], 3), round(t['ratio'], 2), round(t['lat'], 3), round(t['lon'], 3)]; w.writerow(r)
                if i <= 5: print(*r)
