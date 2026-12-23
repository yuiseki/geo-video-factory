"""語りに使う小さな計算。4,000 人の密度での由比と蒲原、日立の高い所の住民、由比と蒲原の街を通る鉄道と高速道路の長さ、宿場の長さとの比べ。
使い方 (01 と同じ囲みと HF_DATA で): python3 09_extras.py"""
import importlib.util, math, os, pickle
from pathlib import Path
import duckdb, numpy as np, shapely
H = Path(__file__).resolve().parent
def mod(n):
    s = importlib.util.spec_from_file_location(n, H/f'{n}.py'); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
T = mod('01_towns'); S5 = mod('05_sections'); C = T.C
for t in pickle.load(open(C/'towns_d4000.pkl', 'rb')):
    if 138.53 < t['lon'] < 138.64 and 35.08 < t['lat'] < 35.17: print('d4000', t['pop'], round(t['L'], 2), round(t['W']), round(t['ratio'], 1), round(t['lat'], 3), round(t['lon'], 3))
dem = T.Dem(); ts = pickle.load(open(C/'towns_d1000.pkl', 'rb'))
near = lambda la, lo: min(ts, key=lambda t: (t['lat']-la)**2+(t['lon']-lo)**2)
for n, la, lo in (('日立', 36.566, 140.638), ('由比蒲原', 35.123, 138.596), ('熱海', 35.098, 139.069)):
    t = near(la, lo); h = dem((t['c']+.5)/320+122, (t['r']+.5)/480+20); p = t['p']
    print(n, '標高 50/80/100 m 以上に住む割合', [round(float(p[h >= q].sum()/p.sum()), 3) for q in (50, 80, 100)])
t = near(35.123, 138.596); bb = [138.52, 35.07, 138.65, 35.18]; x0, y0 = S5.merc(bb[0], bb[1]); x1, y1 = S5.merc(bb[2], bb[3])
q = duckdb.connect().execute(f"""select coalesce(name,''),coalesce(highway,railway),coalesce(ref,''),coalesce(tunnel,''),way,coalesce(cast(tags as varchar),'') from '{S5.OSM}' where bbox.xmax>{x0} and bbox.xmin<{x1} and bbox.ymax>{y0} and bbox.ymin<{y1}
  and (highway in ('motorway','trunk') or railway='rail')""").fetchall()
mx, my = 111320*math.cos(math.radians(35.12)), 110950
cells = shapely.union_all([shapely.box((c/320+122)*mx, (r/480+20)*my, ((c+1)/320+122)*mx, ((r+1)/480+20)*my) for r, c in zip(t['r'], t['c'])])
path = shapely.LineString(np.c_[t['path_lon']*mx, t['path_lat']*my]); g = {}
for nm, k, ref, tn, w, tg in q:
    l = shapely.transform(shapely.from_wkb(bytes(w)), lambda p: S5.inv(p)*[mx, my]); g.setdefault((nm, k, ref, tn), []).append(l)
for k, v in g.items():
    u = shapely.union_all(v); L = u.length/1000
    if L > 1: print(k, 'km(上下線の合計)', round(L, 1), '街のマスの中', round(u.intersection(cells).length/1000, 1), '街の中心の線からの距離の中央', round(np.median([shapely.distance(shapely.Point(p), path) for p in shapely.get_coordinates(u)])))
