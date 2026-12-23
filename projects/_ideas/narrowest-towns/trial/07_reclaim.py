"""1961〜1969 年の空中写真で読んだ海岸線と、いまの標高タイルの海岸線の差から、海の上に増えた陸の広さを出す。

古い海岸線は、地理院タイル ort_old10 のズーム 16 を目で読んだ画素の並び (読みの誤差は 10 m ほど)。
写真の時点ですでに埋め立てが始まっていた所は、増えた分に入らない。増えた分には、港の岸壁と防波堤も入る。
使い方 (05 のあと、01 と同じ囲みで): python3 07_reclaim.py   出力: trial/out/reclaim.json
"""
import importlib.util, json, math, sys
from pathlib import Path
import numpy as np, rasterio.features as rf
from scipy import ndimage
from shapely.geometry import Polygon, Point
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H))
from gsitiles import px
s = importlib.util.spec_from_file_location('l', H/'04_local.py'); L4 = importlib.util.module_from_spec(s); s.loader.exec_module(L4)
OLD = {'由比': ((138.545, 35.083, 138.567, 35.107), (1024, 1366), [(125, 1367), (150, 1270), (165, 1190), (180, 1100), (200, 1000), (215, 940), (245, 880), (270, 790), (290, 745), (325, 735), (345, 690), (400, 610), (450, 540), (500, 475), (525, 440), (540, 350), (525, 310), (570, 275), (650, 235), (730, 190), (800, 165), (880, 140), (935, 110), (970, 70), (1025, 45)], (1025, 1367)),
       '熱海': ((139.0705, 35.0855, 139.0860, 35.1035), (721, 1024), [(635, 0), (600, 50), (560, 110), (520, 175), (480, 190), (440, 205), (400, 195), (360, 200), (310, 235), (270, 285), (235, 345), (232, 375), (265, 392), (240, 460), (215, 530), (195, 600), (195, 655), (215, 700), (240, 750), (290, 770), (330, 810), (380, 850), (430, 860), (478, 850), (485, 890), (500, 905), (540, 960), (575, 1005), (575, 1025)], (722, 1025))}
out = {}
for n, (bb, _, ln, corner) in OLD.items():
    c0 = math.radians((bb[1]+bb[3])/2); my = 111132.9-559.8*math.cos(2*c0); mx = 111412.8*math.cos(c0)-93.5*math.cos(3*c0)
    x0, y0 = px(bb[0], bb[3], 16); x1, y1 = px(bb[2], bb[1], 16)
    hh, sea, sl, mt, lon, lat = L4.terrain(list(bb), mx, my); S = L4.S; ny, nx = sea.shape
    q = ln+([corner] if n == '由比' else [(722, 1025), (722, 0)])
    pg = Polygon([(a/(x1-x0)*nx, (1-b/(y1-y0))*ny) for a, b in q])
    m = rf.rasterize([(pg, 1)], out_shape=sea.shape, dtype='uint8') > 0          # 昔の海
    new = m & ~sea; big, k = ndimage.label(ndimage.binary_opening(new, iterations=1)); z = np.bincount(big.ravel())*S*S; z[0] = 0
    # 読みの誤差 10 m ぶん、昔の海岸線を動かした時の幅
    lo = (ndimage.distance_transform_edt(m)*S > 10) & ~sea; hi = (ndimage.distance_transform_edt(~m)*S <= 10) & ~sea
    out[n] = dict(new_ha=round(new.sum()*S*S/1e4, 1), low_ha=round(lo.sum()*S*S/1e4, 1), high_ha=round(hi.sum()*S*S/1e4, 1), biggest_ha=round(z.max()/1e4, 1), lost_ha=round((~m & sea).sum()*S*S/1e4, 1))
    print(n, out[n])
json.dump(out, open(H/'out/reclaim.json', 'w'), ensure_ascii=False, indent=1)
