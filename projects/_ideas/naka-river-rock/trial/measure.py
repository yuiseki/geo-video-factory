"""古毛の大岩のまわりの距離、川の向き、標高を測る。結果は research/measure.txt。"""
import math, sys
from pathlib import Path
import numpy as np
import gsi
OUT = Path(__file__).resolve().parents[1]/'research/measure.txt'
Z16 = (14659814, 6704975)  # 治水地形分類図 z16 を読み取った画像の左上の画素座標
P = lambda x, y: gsi.lonlat(Z16[0]+x, Z16[1]+y, 16)
# 国土交通省の距離標 (治水地形分類図の紫の点) を目で読んだ位置: 左岸, 右岸
POST = {13: (P(281, 911), P(486, 867)), 12: (P(272, 481), P(504, 634)), 11: (P(675, 190), P(711, 400)), 10: (P(1157, 246), P(1094, 425)), 9: (P(1646, 346), P(1641, 526))}
ROCK = gsi.lonlat(58641682+411, 26820351+289, 18)  # 空中写真 z18 で見える岩の中心
LEVEE_TOP = P(1000, 173)  # 左岸の連続堤防の上流端
LEVEE = [LEVEE_TOP, P(1157, 243), P(1270, 300), P(1530, 340)]  # 今の堤防を上流端から約 1.1 km たどった線
def en(a, b):
    k = 111195; return (b[0]-a[0])*k*math.cos(math.radians((a[1]+b[1])/2)), (b[1]-a[1])*k
def dist(a, b): return math.hypot(*en(a, b))
def az(a, b): e, n = en(a, b); return math.degrees(math.atan2(e, n)) % 360
mid = lambda k: tuple((POST[k][0][i]+POST[k][1][i])/2 for i in (0, 1))
def main():
    L = []; p = lambda *a: L.append(' '.join(map(str, a)))
    p(f'岩の位置 {ROCK[1]:.5f}N {ROCK[0]:.5f}E (空中写真 z18, 1 画素 {40075016.7*math.cos(math.radians(ROCK[1]))/256/2**18:.2f} m)')
    p(f'岩から 11 km 左岸の距離標まで {dist(ROCK, POST[11][0]):.0f} m, 方位 {az(ROCK, POST[11][0]):.0f}')
    p(f'岩から左岸の連続堤防の上流端まで {dist(ROCK, LEVEE_TOP):.0f} m')
    for a, b in ((13, 12), (12, 11), (11, 10), (10, 9)):
        p(f'川の向き {a} km から {b} km: 方位 {az(mid(a), mid(b)):.0f} 度, 直線 {dist(mid(a), mid(b)):.0f} m')
    p(f'左岸の堤防の向き (上流端から 10 km): 方位 {az(LEVEE[0], LEVEE[1]):.0f} 度, 10 km から下流 250 m: {az(LEVEE[1], LEVEE[2]):.0f} 度')
    p(f'図に引いた堤防の線の長さ {sum(dist(a, b) for a, b in zip(LEVEE, LEVEE[1:])):.0f} m')
    for k in POST: p(f'{k} km の左右の距離標の間隔 {dist(*POST[k]):.0f} m')
    box = (134.565, 33.905, 134.70, 33.966)
    A, oa = gsi.dem('dem5a_png', (134.5655, 33.922, 134.625, 33.953), 15); B, ob = gsi.dem('dem_png', box, 14)
    def h(pt, r=40):
        for a, o, z, n in ((A, oa, 15, 'DEM5A'), (B, ob, 14, 'DEM10B')):
            x, y = gsi.px(*pt, z); x, y = int(x-o[0]), int(y-o[1]); k = max(1, int(r/(40075016.7*.83/256/2**z)))
            if 0 <= x < a.shape[1] and 0 <= y < a.shape[0]:
                w = a[max(0, y-k):y+k+1, max(0, x-k):x+k+1]
                if np.isfinite(w).sum() > w.size*.3: return f'中央値 {np.nanmedian(w):.1f} m, 最小 {np.nanmin(w):.1f}, 最大 {np.nanmax(w):.1f} ({n}, 半径 {r} m)'
        return '欠測'
    p('岩のまわり', h(ROCK, 20)); p('岩の北の覗石の山, 半径 350 m', h((ROCK[0]+.001, ROCK[1]+.0022), 350))
    p('堤防の上流端', h(LEVEE_TOP, 30)); p('10 km 左岸の堤防', h(POST[10][0], 30))
    W = (134.56, 33.905, 134.70, 33.965); wx, wy = map(int, gsi.px(W[0], W[3], 14))
    for n, x, y in (('古毛の旧河道 (堤防のすぐ北)', 372, 296), ('古毛', 410, 310), ('明見', 510, 315), ('岩脇', 690, 275), ('古庄', 770, 300), ('宮倉', 740, 190), ('中庄', 860, 180), ('那賀川町八幡', 985, 135), ('那賀川町手島', 1065, 165), ('南岸 上大野の扇状地', 370, 410), ('10 km 付近の河川敷', 420, 340)):
        q = gsi.lonlat(wx+x, wy+y, 14); p(f'{n}: {h(q, 60)}, 岩から {dist(ROCK, q)/1000:.1f} km')
    OUT.write_text('\n'.join(L)+'\n'); print('\n'.join(L))
if __name__ == '__main__': main()
