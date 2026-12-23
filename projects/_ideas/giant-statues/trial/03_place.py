"""像の足もとの地形と、海、鉄道、国道、温泉までの距離を測り、人の住む場所 2,000 か所 (人口の重みのくじ) と比べる。
使い方 (リポジトリの一番上で、systemd-run の上限を付けて):
  python3 -I projects/_ideas/giant-statues/trial/03_place.py --mesh <T001102.parquet> --env <env.geojsonseq>
env.geojsonseq は OpenStreetMap の日本の抽出 (2026-08-31) から海岸線、鉄道、国道と高速道路、温泉を osmium tags-filter と export で出した物。
標高は地理院 dem_png のズーム 10 (像も比べる場所も同じ粗さで測る)。点と線の距離は、線を 200 m ごとの点にして測るので 100 m ほどの誤差がある。
温泉の印 = natural=hot_spring、bath:type=onsen か hot_spring、名前に「温泉」が付く公衆浴場。"""
import argparse, csv, json, math, sys
from pathlib import Path
import duckdb, numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0, str(Path(__file__).parent))
from dem import Dem
REPO = Path(__file__).resolve().parents[4]; OUT = REPO / 'tmp/.cache/giant-statues'
ap = argparse.ArgumentParser(); ap.add_argument('--mesh', required=True); ap.add_argument('--env', required=True); a = ap.parse_args()
def xyz(lo, la):
    lo, la = np.radians(np.asarray(lo, float)), np.radians(np.asarray(la, float))
    return np.c_[np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)] * 6371.0
P = {'海': [], '鉄道': [], '国道か高速': [], '温泉': []}
def lines(g):
    t = g['type']; c = g['coordinates']
    return [c] if t == 'LineString' else c if t in ('MultiLineString', 'Polygon') else [r for p in c for r in p] if t == 'MultiPolygon' else [[c, c]] if t == 'Point' else []
for l in open(a.env):
    f = json.loads(l.strip('\x1e\n')); q = f['properties']; n = q.get('name', '')
    if q.get('natural') == 'coastline': k = '海'
    elif q.get('railway') in ('rail', 'light_rail', 'subway', 'tram'):
        if q.get('usage') in ('industrial', 'military') or q.get('service'): continue
        k = '鉄道'
    elif q.get('highway') in ('motorway', 'trunk'): k = '国道か高速'
    elif q.get('natural') == 'hot_spring' or q.get('bath:type') in ('onsen', 'hot_spring') or (q.get('amenity') == 'public_bath' and '温泉' in n): k = '温泉'
    else: continue
    for L in lines(f['geometry']):
        L = np.asarray(L, float)
        if k == '温泉': P[k].append(L.mean(0)[None]); continue
        for p, r in zip(L[:-1], L[1:]):
            d = math.hypot((r[0] - p[0]) * 91, (r[1] - p[1]) * 111); m = max(1, int(d / .2))
            P[k].append(p + (r - p) * np.arange(m)[:, None] / m)
T = {}
for k in P:
    v = np.concatenate(P[k]).astype(np.float64); T[k] = cKDTree(xyz(v[:, 0], v[:, 1])); print(k, len(v), flush=True)
D = Dem(10)
def feat(lo, la):
    q = xyz([lo], [la]); r = {k: float(T[k].query(q)[0][0]) for k in T}
    g = np.arange(-2, 2.01, .1); X, Y = np.meshgrid(g, g); m = X * X + Y * Y <= 4
    h = [D.h(lo + x / (111.32 * math.cos(math.radians(la))), la + y / 110.95) for x, y in zip(X[m], Y[m])]
    z = D.h(lo, la); r.update(標高=z, 丘差=z - float(np.median(h))); return r
S = list(csv.DictReader(open(Path(__file__).parent / 'statues.csv')))
F = [dict(key=s['key'], name=s['name'], **feat(float(s['lon']), float(s['lat']))) for s in S]
con = duckdb.connect(); con.execute("set memory_limit='1500MB'; set threads=2")
M = con.execute(f"""with t as (select KEY_CODE k, sum(try_cast(T001102001 as bigint)) p from '{a.mesh}' where length(KEY_CODE)=10 and try_cast(T001102001 as bigint)>0 group by 1),
 u as (select p, cast(k[1:2] as int) a1, cast(k[3:4] as int) a2, cast(k[5:5] as int) b1, cast(k[6:6] as int) b2, cast(k[7:7] as int) c1, cast(k[8:8] as int) c2, cast(k[9:9] as int)-1 q, cast(k[10:10] as int)-1 r from t)
 select a2+100+b2/8+c2/80+(q%2)/160+(r%2)/320+1/640 lo, a1/1.5+b1/12+c1/120+(q//2)/240+(r//2)/480+1/960 la, p from u order by la, lo""").fetchnumpy()
rng = np.random.default_rng(20261224); w = M['p'] / M['p'].sum(); i = rng.choice(len(w), 2000, p=w)
C = [feat(M['lo'][j], M['la'][j]) for j in i]
J = {'海 3km以内': lambda r: r['海'] <= 3, '丘 周りより20m以上高い': lambda r: r['丘差'] >= 20, '鉄道 2km以内': lambda r: r['鉄道'] <= 2, '国道か高速 2km以内': lambda r: r['国道か高速'] <= 2, '温泉 2km以内': lambda r: r['温泉'] <= 2}
for k, f in J.items():
    print(k, f'像 {sum(map(f, F))}/{len(F)} = {100*np.mean([f(r) for r in F]):.0f}%  人の住む場所 {100*np.mean([f(r) for r in C]):.1f}%')
for r in sorted(F, key=lambda r: r['key']): print(r['key'], {k: round(v, 1) for k, v in r.items() if k not in ('key', 'name')})
json.dump(F, open(OUT / 'place.json', 'w'), ensure_ascii=False)
