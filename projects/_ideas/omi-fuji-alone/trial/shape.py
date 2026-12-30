"""三上山の形 (等高線の丸さ、円すいへの当てはめ)、麓、いちばん近い高い所、地質ごとの高さ、方角ごとの見え方を測り、図を描く。"""
import csv, io, math, time, urllib.request
import numpy as np
from PIL import Image
from scipy import ndimage as nd
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from gsidem import px, WORK, ROOT
from measure import H, MPP, Z, ox, oy, ij, ll, peak, dist
RES = ROOT/'projects/_ideas/omi-fuji-alone/research'
fonts = [f.name for f in fm.fontManager.ttflist if 'Noto Sans CJK JP' in f.name or 'IPAexGothic' in f.name or 'Noto Sans JP' in f.name]
plt.rcParams['font.family'] = fonts[0]
M = peak(136.0383, 35.0508); hM = H[M]
yy, xx = np.indices(H.shape); D = np.hypot(yy-M[0], xx-M[1])*MPP; AZ = np.degrees(np.arctan2(xx-M[1], M[0]-yy)) % 360

# 1 麓と、いちばん近い高い所
hi = np.where(H > hM, D, 1e9); a = np.unravel_index(hi.argmin(), hi.shape)
print('432 m を超えるいちばん近い所', ll(*a), round(D[a]), 'm 標高', H[a])
print('御上神社付近', H[ij(136.0275, 35.0497)])
rows = []
for s in range(0, 360, 45):
    w = np.abs((AZ-s+180) % 360-180) < 22.5
    r = [round(float(np.median(H[w & (D > d-25) & (D < d+25)])), 1) for d in (200, 400, 600, 800, 1000, 1200, 1500)]
    rows.append(['北 北東 東 南東 南 南西 西 北西'.split()[s//45]]+r); print(rows[-1])
csv.writer(open(RES/'radial_height.csv', 'w'), lineterminator='\n').writerows([['山頂から見た方角', *[f'{d}m' for d in (200, 400, 600, 800, 1000, 1200, 1500)]]]+rows)

# 2 等高線の丸さ: 山頂を含むひと続きの面の、面積、長短比 (主軸の標準偏差の比)
rows = []
for lv in (400, 350, 300, 250, 200, 180, 170, 150, 130, 120, 110):
    lab, _ = nd.label(H >= lv); m = lab == lab[M]; A = m.sum()*MPP**2
    p = np.argwhere(m)*MPP; e = np.sqrt(np.linalg.eigvalsh(np.cov(p.T)))
    rows.append([lv, round(A/1e6, 3), round(math.sqrt(A/math.pi)), round(e[1]/e[0], 2)]); print('等高線', rows[-1])
csv.writer(open(RES/'contours.csv', 'w'), lineterminator='\n').writerows([['標高m', '山頂とつながる面積km2', '同じ面積の円の半径m', '長短比']]+rows)
w = (D < 700); A = np.c_[D[w], np.ones(w.sum())]; c, *_ = np.linalg.lstsq(A, H[w], rcond=None)
res = H[w]-A@c; print('半径700mの円すい: 傾き', round(math.degrees(math.atan(-c[0])), 1), '度 R2', round(1-res.var()/H[w].var(), 3), '残差の標準偏差', round(res.std(), 1))

# 3 地質図の色と標高
def geotile(z, x, y):
    p = WORK/'gsi/seamless'/f'{z}_{x}_{y}.png'
    if not p.exists():
        p.parent.mkdir(parents=True, exist_ok=True)
        rq = urllib.request.Request(f'https://gbank.gsj.jp/seamless/v2/api/1.2.1/tiles/{z}/{y}/{x}.png', headers={'User-Agent': 'geo-video-factory/1.0'})
        p.write_bytes(urllib.request.urlopen(rq, timeout=60).read()); time.sleep(.3)
    return np.asarray(Image.open(p).convert('RGB'))
gz = 13; f = 2**(Z-gz); tx, ty = ox//f//256, oy//f//256; nx, ny = (H.shape[1]-1)//f//256+2, (H.shape[0]-1)//f//256+2
G = np.vstack([np.hstack([geotile(gz, tx+i, ty+j) for i in range(nx)]) for j in range(ny)]).repeat(f, 0).repeat(f, 1)
G = G[oy-ty*256*f:, ox-tx*256*f:][:H.shape[0], :H.shape[1]].astype(int)
def near(c): return np.abs(G-np.array(c)).sum(2) < 12
chert, gran = near((244, 152, 0)), near((221, 155, 173)); box = D < 4500
for n, m in (('チャート', chert), ('花崗岩', gran)):
    v = H[m & box]; print(n, '山頂から4.5km以内', round(v.size*MPP**2/1e6, 2), 'km2 中央値', round(float(np.median(v)), 1), '90%', round(float(np.percentile(v, 90)), 1), '最高', v.max())
lab, _ = nd.label(chert); m = lab == lab[M]; print('三上山のチャート岩体', round(m.sum()*MPP**2/1e6, 2), 'km2 最高', H[m].max(), '最低', H[m].min())
sl = np.degrees(np.arctan(np.hypot(*np.gradient(nd.uniform_filter(H, 5), MPP))))
for n, m in (('チャート', chert), ('花崗岩', gran)): print(n, '斜面の中央値', round(float(np.median(sl[m & box & (H > 130)])), 1), '度')

# 4 見え方: 山頂から 5 km 離れた目の高さ (標高 90 m) から見た稜線。標高データの範囲内の山だけ
def sky(az, d=5000, eye=90, half=30):
    vy, vx = M[0]-math.cos(math.radians(az))*d/MPP, M[1]+math.sin(math.radians(az))*d/MPP
    dy, dx = (vy-yy)*MPP, (xx-vx)*MPP; r = np.hypot(dx, dy)
    b = (np.degrees(np.arctan2(dx, dy))-(az+180)+180) % 360-180
    ok = (np.abs(b) < half) & (r > 1500); e = np.degrees(np.arctan((H-eye-0.87*r*r/12742000)/np.maximum(r, 1)))
    k = ((b[ok]+half)/.1).astype(int); s = np.full(int(half*2/.1)+1, -9.); np.maximum.at(s, k, e[ok]); return np.arange(len(s))*.1-half, s
rows = []; S = {}
for i, n in enumerate('北 北東 東 南東 南 南西 西 北西'.split()):
    x, s = sky(i*45); S[n] = (x, s); c0 = s[np.abs(x) < 1.5].max(); o = {}
    for side, w in (('左', x < 0), ('右', x > 0)):
        xs, ss = (x[w][::-1], s[w][::-1]) if side == '左' else (x[w], s[w])
        low = np.minimum.accumulate(ss); j = (ss-low).argmax()        # 谷のあと、いちばん大きくせり上がる隣の山
        o[side] = (round(float(low[j]/c0), 2), round(float(ss[j]/c0), 2), round(float(xs[j]), 1))
    rows.append([n, round(float(c0), 2), *o['左'], *o['右']]); print('見え方', rows[-1])
csv.writer(open(RES/'skyline.csv', 'w'), lineterminator='\n').writerows([['見る人のいる方角', '三上山の見上げる角度', '左の谷/三上山', '左の隣/三上山', '左の隣の向き', '右の谷/三上山', '右の隣/三上山', '右の隣の向き']]+rows)

# 5 図
fig = plt.figure(figsize=(15, 12)); gs = fig.add_gridspec(3, 2, height_ratios=(3.2, 1, 1), hspace=.35, wspace=.12)
ax = fig.add_subplot(gs[0, :]); y0, y1 = M[0]-900, M[0]+1200; x0, x1 = M[1]-1150, M[1]+2050
q = H[y0:y1, x0:x1]; gy, gx = np.gradient(nd.gaussian_filter(q, 1.2), MPP); shade = np.clip(.72+(-gx*.6-gy*.6)*.75, .25, 1)
rgb = np.where(q[..., None] < 125, (.93, .93, .86), (.80, .83, .76))
rgb = np.where(gran[y0:y1, x0:x1][..., None], (.95, .72, .78), rgb); rgb = np.where(chert[y0:y1, x0:x1][..., None], (.98, .62, .15), rgb)
ax.imshow(rgb*shade[..., None]); ax.contour(nd.gaussian_filter(q, 2), [150, 200, 250, 300, 350, 400], colors='k', linewidths=.4)
def mk(lo, la, t, m='^', c='k', dy=-22):
    i, j = ij(lo, la); ax.plot(j-x0, i-y0, m, color=c, ms=8, mec='w'); ax.text(j-x0+(25 if m == 'o' else 0), i-y0+dy, t, ha='left' if m == 'o' else 'center', va='bottom', fontsize=13, bbox=dict(fc='w', ec='none', alpha=.8, pad=1))
mk(*ll(*M), '三上山 432 m', dy=175); mk(136.03686, 35.06058, '妙光寺山 268 m', dy=-30); mk(136.0563, 35.04959, '302 m の峰', dy=95); mk(136.05119, 35.0316, '菩提寺山 353 m')
mk(136.07299, 35.06297, '324 m の峰'); mk(136.04098, 35.0551, '鞍部 174 m', 'o', 'b', 10)
ax.plot([80, 80+1000/MPP], [2030, 2030], 'k', lw=4); ax.text(80, 2010, '1 km', fontsize=13); ax.axis('off')
ax.set_title('三上山のまわり  橙: チャート (付加体)  桃: 花崗岩  黒線: 等高線 50 m ごと', fontsize=15)
for k, n in enumerate(('西', '北西', '南', '東')):
    a = fig.add_subplot(gs[1+k//2, k % 2]); x, s = S[n]; a.fill_between(x, 0, np.maximum(s, 0), color='.55'); w = np.abs(x) < 5
    a.fill_between(x[w], 0, np.maximum(s[w], 0), color=(.9, .5, .1)); a.set_ylim(0, 5); a.set_xlim(-30, 30); a.set_title(f'{n}へ 5 km 離れて見た稜線 (縦 {"見上げる角度"}、橙: 三上山の向き ±5 度)', fontsize=12)
fig.text(.01, .01, '標高: 国土地理院 標高タイル (DEM5A、DEM10B) を加工。地質: 産総研 20万分の1日本シームレス地質図V2 を加工。稜線は図の範囲の標高だけで計算', fontsize=11)
(WORK/'out').mkdir(exist_ok=True); fig.savefig(WORK/'out/map.png', dpi=100, bbox_inches='tight')
