"""足跡とされる窪地 (旧守山小学校の北から東の谷) と、橋のあった辺りを測る。結果は research/valley.csv。

使うのは公開の施設と谷だけ。旧守山小学校の位置は地理院の住所検索 (代田六丁目21番)、
橋の位置は、杉並区の情報サイトの記述 (和田堀給水所の北で上水が甲州街道にぶつかる所) と、
1936 年ごろの空中写真で甲州街道が曲がり、上水が北側から離れる所からの推定 (誤差 50 m ほど)。
"""
import csv, json, time, urllib.request
from pathlib import Path
import numpy as np
import fetch_dem as F
h, ox, oy = F.dem(); H, W = h.shape
RES = 156543.03392*np.cos(np.radians(35.666))/2**15
LAT = 111320*np.cos(np.radians(35.666))


def at(lon, lat):
    x, y = F.px(lon, lat, 15); return h[int(y)-oy, int(x)-ox]


def lonlat(r, c):
    p = (c+ox)/(256*2**15)*360-180
    q = np.degrees(np.arctan(np.sinh(np.pi*(1-2*(r+oy)/(256*2**15)))))
    return p, q


def dist(a, b):
    dx = (b[0]-a[0])*LAT; dy = (b[1]-a[1])*111000
    return np.hypot(dx, dy), (np.degrees(np.arctan2(dx, dy))+360) % 360


rows = []
for lat in np.arange(35.6680, 35.6624, -.00045):
    y = int(F.px(139.66, lat, 15)[1])-oy
    c0, c1 = [int(F.px(l, lat, 15)[0])-ox for l in (139.6614, 139.6640)]
    band = np.nanmedian(h[y-1:y+2], axis=0); c = c0+int(np.nanargmin(band[c0:c1])); lo = band[c]
    w = band[c-int(110/RES):c+1]; e = band[c:c+int(110/RES)+1]
    shoulder = min(np.nanpercentile(w, 95), np.nanpercentile(e, 95))
    L = c
    while L > 0 and band[L] < 42: L -= 1
    R = c
    while R < W-1 and band[R] < 42: R += 1
    lon, _ = lonlat(y, c)
    rows.append([round(lat, 5), round(lon, 5), round((35.6680-lat)*111000), round(lo, 1), round(shoulder, 1),
                 round(shoulder-lo, 1), round((R-L)*RES) if lo < 42 else 0])
out = Path(__file__).resolve().parents[1]/'research/valley.csv'
with out.open('w') as f:
    w = csv.writer(f); w.writerow('緯度,谷底の経度,北端からの距離m,谷底の標高m,両肩の低い方m,深さm,標高42m未満の幅m'.split(',')); w.writerows(rows)
print(out.read_text())
P = {'旧代田橋の辺り(推定)': (139.6566, 35.6714), '代田橋駅': (139.6593, 35.6711), '旧守山小学校': (139.6617, 35.6654),
     '谷の頭': (139.6626, 35.6670), '窪地の下手': (139.6622, 35.6660)}
for k, p in P.items(): print(k, p, round(float(at(*p)), 1))
for a in ('旧代田橋の辺り(推定)', '代田橋駅'):
    for b in ('谷の頭', '窪地の下手'):
        d, az = dist(P[a], P[b]); print(a, '→', b, f'{d:.0f} m = {d/109.09:.1f} 町, 方位 {az:.0f} 度')
print('甲州街道の辺りの南北断面 (経度 139.6566):', [(round(l, 4), round(float(at(139.6566, l)), 1)) for l in np.arange(35.6745, 35.6655, -.0008)])
for lon, lat in [(139.6626, 35.6670), (139.6630, 35.6645), (139.6617, 35.6654), (139.6566, 35.6714)]:
    u = f'https://cyberjapandata2.gsi.go.jp/general/dem/scripts/getelevation.php?lon={lon}&lat={lat}&outtype=JSON'
    print('標高API', lon, lat, json.load(urllib.request.urlopen(u, timeout=30)), 'このスクリプト', round(float(at(lon, lat)), 1)); time.sleep(.5)
fl = {r[2]: r[3] for r in rows}
print('谷底の勾配 50→200 m: %.1f %%, 200→500 m: %.1f %%' % ((fl[50]-fl[200])/1.5, (fl[200]-fl[500])/3))
