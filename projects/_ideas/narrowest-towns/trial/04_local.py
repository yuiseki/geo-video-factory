"""上位の街を、建物の外形と 5 m の標高で測り直す。

データ: 地理院 最適化ベクトルタイル BldA (建物の外形) と標高タイル DEM5A (無い所は DEM10B)。
        packages/pipeline/plateau_pp の関数で取り、tmp/.cache/gsi に置く。1 枚ずつ順に取る。
方法:
  街の建物 = 街のマスの中に中心がある建物。5 m の升に焼き、すき間 50 m 以下をつなげた広さ ÷ 街の長さ = 建物で測った幅
  山 = 25 m の広さでならした標高の傾きが 15 度以上で、10 ha 以上つながる所 (10 度、20 度でも出す)
  海から山の裾まで = 海岸線の各点から山までの最短の距離。海岸線は、街のマスから 250 m 以内だけを使う
使い方 (01 のあと、01 と同じ囲みで): python3 04_local.py [名前 ...]
出力: tmp/.cache/narrowest-towns/local_<名前>.pkl、trial/out/local.csv
"""
import csv, math, pickle, sys
from pathlib import Path
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
HERE = Path(__file__).resolve().parent; REPO = HERE.parents[3]; C = REPO/'tmp/.cache/narrowest-towns'
sys.path.insert(0, str(REPO/'packages/pipeline'))
import shapely
_sp = shapely.set_precision
def _one(g, *a, **k):                          # 丸めで 2 つに割れた建物は、大きい方を残す (大竹市で起きた)
    q = _sp(g, *a, **k)
    return max(q.geoms, key=lambda x: x.area) if getattr(q, 'geom_type', '') == 'MultiPolygon' else q
shapely.set_precision = _one
from plateau_pp.gsi_dem_grid import dem_grid_sampler
from plateau_pp.gsi_footprints import fetch_gsi_buildings
S = 5.0
# 名前: (密度、街の中心の緯度と経度の目安)
T = {'由比蒲原': (1000, 35.123, 138.596), '由比蒲原2000': (2000, 35.112, 138.578), '岬阪南': (1000, 34.330, 135.182), '松山北条': (1000, 33.956, 132.773),
     '稚内': (1000, 45.397, 141.692), '大竹和木': (1000, 34.223, 132.222), '室蘭登別': (1000, 42.360, 141.029),
     '島原': (1000, 32.783, 130.363), '糸魚川': (1000, 37.044, 137.870), '玉野': (1000, 34.492, 133.941),
     '熱海': (1000, 35.098, 139.069), '日出': (1000, 33.370, 131.529), '日立': (1000, 36.566, 140.638), '別府': (1000, 33.299, 131.488),
     '福山尾道': (1000, 34.444, 133.260), '上越海岸': (1000, 37.217, 138.312)}  # 最後の 2 つは、海ぞい以外で細い街

def pick(name):
    d, la, lo = T[name]; ts = pickle.load(open(C/f'towns_d{d}.pkl', 'rb'))
    return min(ts, key=lambda t: (t['lat']-la)**2+(t['lon']-lo)**2)

def terrain(bbox, mx, my, f=None):
    f = f or dem_grid_sampler(bbox, REPO/'tmp/.cache/gsi')
    nx = int((bbox[2]-bbox[0])*mx/S); ny = int((bbox[3]-bbox[1])*my/S)
    lon = bbox[0]+(np.arange(nx)+.5)*S/mx; lat = bbox[1]+(np.arange(ny)+.5)*S/my
    H = np.empty((ny, nx), np.float32)
    for a in range(0, ny, 400): H[a:a+400] = f(*np.meshgrid(lon, lat[a:a+400]))
    nan = np.isnan(H); lab, n = ndimage.label(nan)
    sz = np.bincount(lab.ravel()); big = sz*S*S > 2e5; big[0] = False
    sea = big[lab]
    G = np.where(nan, 0, H); w = ndimage.uniform_filter((~nan).astype(np.float32), 5)
    G = ndimage.uniform_filter(G, 5)/np.maximum(w, 1e-3)
    gy, gx = np.gradient(G, S); sl = np.degrees(np.arctan(np.hypot(gx, gy))); sl[ndimage.binary_dilation(nan, iterations=3)] = 0
    m = {}
    for deg in (10, 15, 20):
        l2, _ = ndimage.label(sl >= deg, np.ones((3, 3))); z = np.bincount(l2.ravel())*S*S >= 1e5; z[0] = False; m[deg] = z[l2]
    return H, sea, sl, m, lon, lat

def run(name):
    t = pick(name); mg = .012
    la = t['r']/480+20; lo = t['c']/320+122
    bbox = [float(lo.min()-mg), float(la.min()-mg), float(lo.max()+mg), float(la.max()+mg)]
    c0 = math.radians((bbox[1]+bbox[3])/2); my = 111132.9-559.8*math.cos(2*c0); mx = 111412.8*math.cos(c0)-93.5*math.cos(3*c0)
    H, sea, sl, mt, glon, glat = terrain(bbox, mx, my); ny, nx = H.shape
    town = np.zeros((ny, nx), bool)
    for a, b in zip(la, lo):
        town[int(round((a-bbox[1])*my/S)):int(round((a+1/480-bbox[1])*my/S)), int(round((b-bbox[0])*mx/S)):int(round((b+1/320-bbox[0])*mx/S))] = True
    import rasterio.features as rf
    from rasterio.transform import Affine
    from shapely.geometry import Polygon
    B = fetch_gsi_buildings(bbox, REPO/'tmp/.cache/gsi')
    ps = []
    for b in B:
        for p in [b['geometry']['coordinates']]:
            q = Polygon(np.array(p[0])*[mx/S, my/S]-[bbox[0]*mx/S, bbox[1]*my/S])
            i, j = int(q.centroid.y), int(q.centroid.x)
            if 0 <= i < ny and 0 <= j < nx and town[i, j]: ps.append(q)
    bl = rf.rasterize([(p, 1) for p in ps], out_shape=(ny, nx), transform=Affine.identity(), all_touched=True, dtype='uint8') > 0
    d = ndimage.distance_transform_edt(~bl)*S <= 25
    built = ndimage.distance_transform_edt(d)*S > 25
    built |= bl
    WB = built.sum()*S*S/(t['L']*1000)
    o = dict(name=name, t=t, bbox=bbox, mx=mx, my=my, nb=len(ps), WB=WB, built=np.packbits(built), shape=built.shape, foot={})
    near = ndimage.distance_transform_edt(~town)*S <= 250
    shore = (~sea) & ndimage.binary_dilation(sea) & near
    ii, jj = np.nonzero(shore)
    print(name, 'pop', t['pop'], 'L %.1f W250 %.0f Wbld %.0f L/Wbld %.1f' % (t['L'], t['W'], WB, t['L']*1000/WB), 'bld', len(ps), 'flat(<15)/town %.2f' % (1-(mt[15] & town).sum()/town.sum()), flush=True)
    for deg in (10, 15, 20):
        dm, idx = ndimage.distance_transform_edt(~mt[deg], return_indices=True); v = dm[ii, jj]*S
        if not len(v): break
        k = int(np.argmin(v)); a, b = ii[k], jj[k]; e, f = idx[:, a, b]
        o['foot'][deg] = dict(min=float(v[k]), med=float(np.median(v)), shore=(float(glon[b]), float(glat[a])), foot=(float(glon[f]), float(glat[e])),
                              lon=glon[jj].astype('f4'), lat=glat[ii].astype('f4'), v=v.astype('f4'))
        print('   foot', deg, 'min %.0f med %.0f p10 %.0f' % (v[k], np.median(v), np.percentile(v, 10)), 'at %.5f,%.5f -> %.5f,%.5f' % (glat[a], glon[b], glat[e], glon[f]), flush=True)
    pickle.dump(o, open(C/f'local_{name}.pkl', 'wb'))
    return o

if __name__ == '__main__':
    for n in sys.argv[1:] or T: run(n)
    with open(HERE/'out/local.csv', 'w', newline='') as h:
        w = csv.writer(h); w.writerow('name,pop,L_km,W250_m,Wbuilding_m,L_over_Wb,shore_to_foot_min_m,shore_to_foot_median_m,min_10deg,min_20deg'.split(','))
        for n in T:
            p = C/f'local_{n}.pkl'
            if p.exists():
                o = pickle.load(open(p, 'rb')); t = o['t']; f = o['foot']; g = lambda d, k: round(f[d][k]) if d in f else ''
                w.writerow([n, t['pop'], round(t['L'], 2), round(t['W']), round(o['WB']), round(t['L']*1000/o['WB'], 1), g(15, 'min'), g(15, 'med'), g(10, 'min'), g(20, 'min')])
