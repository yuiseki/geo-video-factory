"""三上山が「1 つだけ」かを測る: 鞍部 (キー・コル)、いちばん近い高い地点、麓からの高さ、円すいへの近さ。"""
import heapq, json, math
import numpy as np
from gsidem import dem, px, lonlat, ROOT
Z = 15
BB = (135.985, 34.975, 136.135, 35.105)
H, ox, oy = dem(BB, Z, 'dem5a_png', 'dem_png')
MPP = 40075016.686*math.cos(math.radians(35.05))/(256*2**Z)     # 1 画素の実距離 [m]
print('画素', H.shape, 'm/画素', round(MPP, 3), '欠け', int(np.isnan(H).sum()))
H = np.nan_to_num(H, nan=-99)
def ij(lo, la): x, y = px(lo, la, Z); return int(y-oy), int(x-ox)
def ll(i, j): return tuple(round(v, 5) for v in lonlat(j+ox+.5, i+oy+.5, Z))
def peak(lo, la, r=450):
    i, j = ij(lo, la); k = int(r/MPP); s = H[max(i-k,0):i+k, max(j-k,0):j+k]
    a, b = np.unravel_index(s.argmax(), s.shape); return a+max(i-k,0), b+max(j-k,0)
def dist(p, q): return math.hypot(p[0]-q[0], p[1]-q[1])*MPP

def climb(start, stop):
    """start から、通る道の最低点が最も高くなるように広げ、stop(i,j) が真になった地点と、鞍部を返す。"""
    seen = np.zeros(H.shape, bool); par = {}; q = [(-H[start], start)]; seen[start] = True
    low, col = H[start], start
    while q:
        h, p = heapq.heappop(q); h = -h
        if h < low: low, col = h, p
        if stop(*p): return p, col, low
        for d in ((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)):
            n = (p[0]+d[0], p[1]+d[1])
            if 0 <= n[0] < H.shape[0] and 0 <= n[1] < H.shape[1] and not seen[n]:
                seen[n] = True; heapq.heappush(q, (-H[n], n))
    return None, None, None

if __name__ == '__main__':
    M = peak(136.0383, 35.0508); hM = H[M]; out = {}
    print('三上山', ll(*M), hM)
    # 主な峰: 300 m 以内で最も高く、標高 180 m 以上の画素
    from scipy.ndimage import maximum_filter
    k = int(300/MPP)*2+1
    pk = np.argwhere((maximum_filter(H, k) == H) & (H >= 180))
    pk = [tuple(p) for p in pk if dist(p, M) < 9000 and tuple(p) != tuple(M)]
    rows = []
    for p in sorted(pk, key=lambda p: dist(p, M)):
        t, col, low = climb(M, lambda i, j, p=p: (i, j) == p)
        rows.append((ll(*p), round(H[p], 1), round(dist(p, M)), round(low, 1), ll(*col), round(dist(col, M))))
        if len(rows) >= 14: break
    print('峰 (経緯度, 標高, 三上山からの距離 m) / 三上山との鞍部 (標高, 経緯度, 三上山からの距離 m)')
    for r in rows: print(r)
    print('範囲で 432 m を超える画素', int((H > hM).sum()))
    t, col, low = climb(M, lambda i, j: H[i, j] > hM)
    print('三上山より高い所へ歩く道の最低点 (範囲内)', round(low, 1), ll(*col), 'たどり着く所', ll(*t), '山の独立した高さ', round(hM-low, 1))
