"""いちばん狭い所。海岸線から山の裾までの幅を海岸に沿って測り、狭い所を横切る国道、鉄道、高速道路を数える。

標高は 04 と同じ。道と線路は OpenStreetMap (2026-08-31 の日本の抽出、ODbL) の planet_osm_line.parquet。
使い方 (01、04 のあと、01 と同じ囲みと HF_DATA で): python3 05_sections.py
出力: tmp/.cache/narrowest-towns/sections.pkl、trial/out/sections.csv
"""
import csv, importlib.util, math, os, pickle
from pathlib import Path
import numpy as np, duckdb, shapely
from scipy import ndimage
H = Path(__file__).resolve().parent
s = importlib.util.spec_from_file_location('l', H/'04_local.py'); L4 = importlib.util.module_from_spec(s); s.loader.exec_module(L4)
C = L4.C; S = L4.S; R = 6378137.
OSM = Path(os.environ['HF_DATA'])/'osm-japan-src-2026-08/data/parquet/planet_osm_line.parquet'
# 名前: [西, 南, 東, 北]
A = {'由比': [138.535, 35.078, 138.640, 35.130], '須磨': [135.070, 34.622, 135.135, 34.655], '別府大分': [131.500, 33.232, 131.585, 33.272],
     '熱海': [139.060, 35.075, 139.095, 35.115]}
merc = lambda lo, la: (np.radians(lo)*R, R*np.log(np.tan(np.pi/4+np.radians(la)/2)))
def inv(xy): return np.c_[np.degrees(xy[:, 0]/R), np.degrees(2*np.arctan(np.exp(xy[:, 1]/R))-np.pi/2)]

def main():
    cells = duckdb.connect().execute(f"select r,c,pop from '{C}/cells.parquet' where pop>=60").fetchnumpy()
    out, rows = {}, []
    for name, bb in A.items():
        c0 = math.radians((bb[1]+bb[3])/2); my = 111132.9-559.8*math.cos(2*c0); mx = 111412.8*math.cos(c0)-93.5*math.cos(3*c0)
        H_, sea, sl, mt, lon, lat = L4.terrain(bb, mx, my)
        x0, y0 = merc(bb[0], bb[1]); x1, y1 = merc(bb[2], bb[3])
        q = duckdb.connect().execute(f"""select highway,railway,ref,name,tunnel,bridge,service,operator,cast(tags as varchar),way from '{OSM}'
          where bbox.xmax>{x0} and bbox.xmin<{x1} and bbox.ymax>{y0} and bbox.ymin<{y1}
          and (highway in ('motorway','trunk','primary','secondary','tertiary') or railway in ('rail','light_rail','subway'))""").fetchall()
        W = [(r[:9], shapely.transform(shapely.from_wkb(bytes(r[9])), lambda p: (inv(p)-[bb[0], bb[1]])*[mx, my])) for r in q]
        town = np.zeros(H_.shape, bool)
        for r, c in zip(cells['r'], cells['c']):
            a, b = r/480+20, c/320+122
            if bb[0]-.004 < b < bb[2] and bb[1]-.003 < a < bb[3]:
                town[max(0, int((a-bb[1])*my/S)):max(0, int((a+1/480-bb[1])*my/S)), max(0, int((b-bb[0])*mx/S)):max(0, int((b+1/320-bb[0])*mx/S))] = True
        near = ndimage.distance_transform_edt(~town)*S <= 125
        shore = (~sea) & ndimage.binary_dilation(sea); shore[:3] = shore[-3:] = False; shore[:, :3] = shore[:, -3:] = False
        o = out[name] = dict(bbox=bb, mx=mx, my=my, spots=[])
        for deg in (15, 10, 20):
            d, idx = ndimage.distance_transform_edt(~mt[deg], return_indices=True)
            for zone, mask in (('人が住む範囲', shore & near), ('全体', shore)):
                ii, jj = np.nonzero(mask); v = d[ii, jj]*S; ordr = np.argsort(v); used = []
                if deg == 15 and zone == '全体':
                    o['profile'] = (lon[jj], lat[ii], v)
                print(name, deg, zone, 'n', len(v), 'min/p5/med', *(np.round(np.percentile(v, [0, 5, 50])) if len(v) else ['-']), flush=True)
                if deg != 15: continue
                for k in ordr:
                    a, b = ii[k], jj[k]
                    if any(math.hypot(a-u, b-w)*S < 500 for u, w in used): continue
                    used.append((a, b)); e, f = idx[:, a, b]
                    p = np.array([b, a])*S; g = np.array([f, e])*S; u = (g-p)/max(np.hypot(*(g-p)), 1)
                    seg = shapely.LineString([p-u*60, g+u*15]); cr = []
                    for t, w in W:
                        if w.intersects(seg): cr.append(dict(hw=t[0], rw=t[1], ref=t[2], name=t[3], tunnel=t[4], bridge=t[5], d=round(float(shapely.distance(shapely.Point(p), w.intersection(seg))))))
                    line = p[None]+u[None]*np.arange(-150, 700, 5)[:, None]; ji = (line/S).astype(int)
                    ok = (ji[:, 1] >= 0) & (ji[:, 1] < H_.shape[0]) & (ji[:, 0] >= 0) & (ji[:, 0] < H_.shape[1])
                    prof = np.where(ok, H_[np.clip(ji[:, 1], 0, H_.shape[0]-1), np.clip(ji[:, 0], 0, H_.shape[1]-1)], np.nan)
                    rl = sorted({(c['name'] or '') for c in cr if c['rw']}); hw = sorted({f"{c['hw']}:{c['ref'] or ''}:{c['name'] or ''}" for c in cr if c['hw']})
                    o['spots'].append(dict(zone=zone, w=float(v[k]), shore=(lon[b], lat[a]), foot=(lon[f], lat[e]), cross=cr, prof=prof))
                    rows.append([name, zone, round(float(v[k])), round(lat[a], 5), round(lon[b], 5), round(lat[e], 5), round(lon[f], 5), ' / '.join(rl), ' / '.join(hw)]); print('  ', *rows[-1][2:], flush=True)
                    if len(used) >= 5: break
    pickle.dump(out, open(C/'sections.pkl', 'wb'))
    with open(H/'out/sections.csv', 'w', newline='') as h:
        w = csv.writer(h); w.writerow('place,zone,shore_to_foot_m,shore_lat,shore_lon,foot_lat,foot_lon,railways,roads'.split(',')); w.writerows(rows)
if __name__ == '__main__': main()
