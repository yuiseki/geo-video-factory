"""消えた競馬場と今の競馬場の立地を、同じ距離の別の場所と比べる。

使い方: python3 04_location.py <キャッシュのフォルダ>
入力: sites.json (跡地の位置。個人サイト「競馬場跡地マイマップ」の点を手がかりに使う)、
      poi.json (手元の OSM から抜いた駅、役所、川、海岸線)、国土地理院の標高タイル dem_png (z14)
比べ方: 競馬場ごとに、最寄りの役所から同じ距離で向きだけを変えた 6 点を対照にする (海の点は除く)。
        こうすると「街からの距離」をそろえたまま、平らさと川への近さを比べられる。
弱い所: 駅と役所と川は今のもの。競馬場があった時代の位置ではない。
"""
import sys, json, math, time, os, io, csv, random, urllib.request
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree
D = sys.argv[1]; random.seed(1)
poi = json.load(open(f'{D}/poi.json'))
def xyz(a):
    a = np.radians(np.atleast_2d(np.array([p[:2] for p in a], float)))
    return 6371000 * np.column_stack([np.cos(a[:, 1]) * np.cos(a[:, 0]), np.cos(a[:, 1]) * np.sin(a[:, 0]), np.sin(a[:, 1])])
TR = {k: cKDTree(xyz(poi[k])) for k in 'SCRL'}
os.makedirs(f'{D}/tiles/dem', exist_ok=True); cache = {}
def tile(x, y):
    if (x, y) in cache: return cache[x, y]
    p = f'{D}/tiles/dem/{x}_{y}.png'
    if not os.path.exists(p):
        for k in range(4):
            try: b = urllib.request.urlopen(urllib.request.Request(f'https://cyberjapandata.gsi.go.jp/xyz/dem_png/14/{x}/{y}.png', headers={'User-Agent': 'Mozilla/5.0'}), timeout=30).read(); break
            except urllib.error.HTTPError: b = b''; break
            except Exception: b = b''; time.sleep(3)
        open(p, 'wb').write(b); time.sleep(.05)
    b = open(p, 'rb').read()
    if b:
        a = np.asarray(Image.open(io.BytesIO(b)).convert('RGB')).astype('i4'); v = (a[..., 0] << 16) + (a[..., 1] << 8) + a[..., 2]
        v = np.where(v == 1 << 23, np.nan, np.where(v > 1 << 23, v - (1 << 24), v) * .01)
    else: v = None
    cache[x, y] = v; return v
def elev(lon, lat):
    n = 1 << 14; X = (lon + 180) / 360 * n; Y = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n
    t = tile(int(X), int(Y)); return float('nan') if t is None else t[int(Y % 1 * 256), int(X % 1 * 256)]
def relief(lon, lat):
    """半径 100, 200, 300 m の円の上の標高の 10〜90 % の幅 (土手や盛土の外れ値に強い)"""
    k = math.cos(math.radians(lat)); v = [elev(lon + r * math.cos(t) / 111320 / k, lat + r * math.sin(t) / 110950) for r in (100, 200, 300) for t in np.linspace(0, 2 * math.pi, 16, False)]
    v = [z for z in v if z == z]
    return (np.percentile(v, 90) - np.percentile(v, 10), np.median(v)) if len(v) > 36 else (float('nan'),) * 2
def feats(lon, lat):
    q = xyz([(lon, lat)]); d = {k: float(TR[k].query(q)[0][0]) for k in 'SCRL'}; r, e = relief(lon, lat)
    return [d['S'], d['C'], d['R'], d['L'], r, e]
NOW = dict(札幌=(141.3256, 43.0773), 函館=(140.776, 41.7822), 福島=(140.4818, 37.7633), 新潟=(139.1896, 37.9488), 東京=(139.4850, 35.6625), 中山=(139.9604, 35.7257), 中京=(136.9900, 35.0660), 京都=(135.7250, 34.9072), 阪神=(135.3646, 34.7800), 小倉=(130.8725, 33.8430), 帯広=(143.1823, 42.923), 門別=(142.0009, 42.5408), 盛岡=(141.2191, 39.6921), 水沢=(141.1703, 39.1309), 浦和=(139.6705, 35.8573), 船橋=(139.9976, 35.6854), 大井=(139.7424, 35.5921), 川崎=(139.7105, 35.5325), 金沢=(136.6732, 36.6378), 笠松=(136.7683, 35.3723), 名古屋=(136.7836, 35.0515), 園田=(135.4455, 34.7665), 姫路=(134.7005, 34.8554), 高知=(133.5307, 33.5045), 佐賀=(130.4724, 33.351))
S = json.load(open(f'{D}/sites.json')); rows = []; ctl = []; seen = []
for s in S:
    if any(abs(s['lon'] - a) < .002 and abs(s['lat'] - b) < .002 for a, b in seen): continue   # 同じ場所の別の時代は 1 つに
    seen.append((s['lon'], s['lat'])); rows.append(['消えた', s['name'], s['lon'], s['lat'], *feats(s['lon'], s['lat'])])
for k, (a, b) in NOW.items(): rows.append(['いま', k, a, b, *feats(a, b)])
for r in rows:
    q = xyz([(r[2], r[3])]); c = poi['C'][int(TR['C'].query(q)[1][0])]; d = r[5]; k = math.cos(math.radians(c[1]))
    for _ in range(6):
        t = random.uniform(0, 2 * math.pi); a, b = c[0] + d * math.cos(t) / 111320 / k, c[1] + d * math.sin(t) / 110950
        f = feats(a, b)
        if f[4] == f[4]: ctl.append([r[0], r[1], a, b, *f])
json.dump(dict(rows=rows, ctl=ctl), open(f'{D}/location.json', 'w'), ensure_ascii=False)
def show(t, A):
    A = np.array([x[4:] for x in A], float); print(f'{t} n={len(A)}')
    for i, n in enumerate(['駅まで m', '役所まで m', '川の線まで m', '海岸線まで m', '起伏 m', '標高 m']):
        v = A[:, i]; v = v[v == v]; print(f'  {n}: 中央値 {np.median(v):.1f}  四分位 {np.percentile(v, 25):.1f}〜{np.percentile(v, 75):.1f}')
    r = A[:, 4]; r = r[r == r]; print(f'  起伏 5 m 未満 {np.mean(r < 5):.0%}  川 300 m 以内 {np.mean(A[:, 2] < 300):.0%}  海岸 1 km 以内 {np.mean(A[:, 3] < 1000):.0%}  駅 2 km 以内 {np.mean(A[:, 0] < 2000):.0%}')
for g in ('消えた', 'いま'):
    show(g, [r for r in rows if r[0] == g]); show(g + 'の対照', [r for r in ctl if r[0] == g])
for r in rows:
    if r[0] == 'いま': print(r[1], [round(x) for x in r[4:]])
