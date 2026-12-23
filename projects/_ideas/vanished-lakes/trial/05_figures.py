"""確認用の図。再現の手順は 01_extract.py の冒頭。日本の形は jp-admin (CC BY 4.0) の prefectures.parquet。

出力 (trial/out/): japan-map.png、rank.png、before-after.png (国土地理院の空中写真 1961-69 年と最新)、refill.png、depth.png
深さは田中阿歌麿『湖沼の研究』(1911) の値を手で写した DEPTH。
"""
import math, os, time, urllib.error, urllib.request
from pathlib import Path
import shapely, geopandas as gpd, numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from PIL import Image
HERE = Path(__file__).resolve().parent; REPO = HERE.parents[3]; OUT = HERE / 'out'; OUT.mkdir(exist_ok=True)
W = REPO / 'tmp/.cache/vanished-lakes'; C = REPO / 'tmp/.cache/gsi'
HF = Path(os.environ.get('HF_DATA', '../../hf_data/__published')); HF = HF if HF.is_absolute() else REPO / HF
plt.rcParams.update({'font.family': next(f.name for f in font_manager.fontManager.ttflist if 'Noto Sans CJK JP' in f.name), 'font.size': 15,
                     'text.color': '#191919', 'axes.edgecolor': '#bbbbbb', 'axes.spines.top': False, 'axes.spines.right': False})
COL = {'残った': '#257de0', '消えた': '#f47230', '小さくなった': '#00b894'}
t = gpd.read_file(W / 'lakes.gpkg'); n = t.cls.value_counts()

# 1 全国。残った湖で面の無いものは OSM の名前つきの水面から位置を取る
o = pd.read_parquet(W / 'osm/poly.parquet', columns=['name', 'way', 'natural']); o = o[o.name.notna() & (o['natural'] == 'water')]
pt = gpd.read_file(W / 'codh/lake_point.geojson').to_crs(t.crs)
A = '+proj=aea +lat_1=30 +lat_2=43 +lat_0=36 +lon_0=137'
pref = gpd.read_parquet(HF / 'jp-admin-2026-09/data/prefectures.parquet').to_crs(A); pref['geometry'] = pref.simplify(800)
fig, ax = plt.subplots(figsize=(16, 9)); pref.plot(ax=ax, color='#e9e9e9', edgecolor='#ffffff', lw=.5)
miss = 0
for c in ('残った', '小さくなった', '消えた'):
    xs, ys, ss = [], [], []
    for r in t[t.cls == c].itertuples():
        if r.geometry is not None and not r.geometry.is_empty: q = r.geometry.centroid
        else:
            k = pt[(pt.name == r.name) & (pt.pref == r.pref)]
            u = o[o.name.str.startswith(r.name.split('(')[0])]
            if len(k): q = k.geometry.iloc[0].centroid
            elif len(u): q = gpd.GeoSeries(shapely.from_wkb(u.way), crs=3857).to_crs(A).iloc[0].centroid
            else: miss += 1; print('位置なし', r.name, r.pref); continue
        xs.append(q.x); ys.append(q.y); ss.append(max(14, r.old * 5))
    ax.scatter(xs, ys, s=ss, color=COL[c], alpha=.85, lw=1, edgecolor='white', label=f'{c} {n[c]}', zorder=3)
for nm, dx, dy in (('八郎潟', -20, 10), ('大中の湖', -95, 45), ('品井沼', 25, 0), ('巨椋池', -70, -60), ('印旛沼', 40, -10), ('長都沼', 40, -45), ('鎧潟', -75, 25), ('河北潟', -80, 15)):
    q = t[t.name == nm].geometry.iloc[0].centroid; ax.annotate(nm, (q.x, q.y), (dx, dy), textcoords='offset points', arrowprops=dict(arrowstyle='-', color='#888'), ha='right' if dx < 0 else 'left')
ax.set_xlim(-7.5e5, 8.2e5); ax.set_ylim(-6.2e5, 11.3e5); ax.set_aspect('equal'); ax.axis('off')
L = ax.legend(loc='upper left', frameon=False, fontsize=20)
for h in L.legend_handles: h.set_sizes([160])
ax.set_title('明治から大正の地図で 1 km2 以上だった湖と沼 154 (丸の大きさは昔の面積)', loc='left', fontsize=20); fig.savefig(OUT / 'japan-map.png', dpi=110, bbox_inches='tight'); plt.close(); print('位置が無く地図に出せない湖', miss)

# 2 昔の面積の順、30 位まで (琵琶湖は除く)
s = t[t.name != '琵琶湖'].head(32).iloc[::-1]
fig, ax = plt.subplots(figsize=(14, 13)); y = np.arange(len(s))
ax.barh(y, s.old, color=['#fbd3bd' if c == '消えた' else '#dddddd' for c in s.cls], height=.7); ax.barh(y, np.minimum(s.now, s.old), color=[COL[c] for c in s.cls], height=.7)
ax.set_yticks(y, [f'{r}  {a}' for r, a in zip(s['rank'], s.name)])
for i, r in zip(y, s.itertuples()):
    if r.cls != '残った': ax.text(r.old + 2, i, f'{r.old:.0f} → {r.now:.1f}' if r.now >= .1 else f'{r.old:.0f} → 0', va='center', fontsize=13)
ax.set_xlabel('面積 (km2)。薄い色は昔の広さ、色はいまの水面'); ax.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=COL[c]) for c in COL], labels=list(COL), frameon=False, loc='lower right')
ax.set_title('昔の面積の順 (2 位から。1 位の琵琶湖は省いた)', loc='left'); fig.savefig(OUT / 'rank.png', dpi=90, bbox_inches='tight'); plt.close()


def tile(layer, ext, z, x, y):
    p = C / f'{layer}/{z}/{x}/{y}.{ext}'
    if not p.exists():
        p.parent.mkdir(parents=True, exist_ok=True)
        try: d = urllib.request.urlopen(f'https://cyberjapandata.gsi.go.jp/xyz/{layer}/{z}/{x}/{y}.{ext}', timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code != 404: raise
            d = b''
        p.write_bytes(d); time.sleep(.3)
    if not p.stat().st_size: return Image.new('RGB', (256, 256), '#dddddd')
    im = Image.open(p).convert('RGBA'); bg = Image.new('RGBA', im.size, '#dddddd'); bg.alpha_composite(im); return bg.convert('RGB')


H = 20037508.342789244


def scene(ax, name, layer, ext, z):
    g = t[t.name == name].to_crs(3857).geometry.iloc[0]; a, b, c, d = g.bounds; r = max(c - a, d - b) / 2 * 1.2; mx, my = (a + c) / 2, (b + d) / 2; s = 2 * H / 2 ** z
    X0, X1, Y0, Y1 = int((mx - r + H) // s), int((mx + r + H) // s), int((H - my - r) // s), int((H - my + r) // s)
    im = Image.new('RGB', ((X1 - X0 + 1) * 256, (Y1 - Y0 + 1) * 256))
    for x in range(X0, X1 + 1):
        for y in range(Y0, Y1 + 1): im.paste(tile(layer, ext, z, x, y), ((x - X0) * 256, (y - Y0) * 256))
    ax.imshow(im, extent=(X0 * s - H, (X1 + 1) * s - H, H - (Y1 + 1) * s, H - Y0 * s), interpolation='antialiased')
    gpd.GeoSeries([g]).boundary.plot(ax=ax, color='#ffe600', lw=1.8); ax.set_xlim(mx - r, mx + r); ax.set_ylim(my - r, my + r); ax.set_xticks([]); ax.set_yticks([])


P = [('八郎潟', 12), ('大中の湖', 14), ('河北潟', 13), ('鎧潟', 14), ('放生津潟', 15), ('内浪逆浦', 15)]
fig, ax = plt.subplots(2, 6, figsize=(27, 9.6))
for j, (nm, z) in enumerate(P):
    scene(ax[0, j], nm, 'ort_old10', 'png', z); scene(ax[1, j], nm, 'seamlessphoto', 'jpg', z); ax[0, j].set_title(nm, fontsize=24)
ax[0, 0].set_ylabel('1961-69 年', fontsize=22); ax[1, 0].set_ylabel('いま', fontsize=22)
fig.text(.5, .04, '黄色の線は昔の湖の形 (江戸末期湖沼データセット)。写真は国土地理院の空中写真', ha='center'); fig.subplots_adjust(wspace=.03, hspace=.03); fig.savefig(OUT / 'before-after.png', dpi=75, bbox_inches='tight'); plt.close()

# 4 水を戻す
R = pd.read_csv(HERE.parent / 'research/refill.csv').set_index('name'); fig, ax = plt.subplots(2, 3, figsize=(21, 14))
for a, nm in zip(ax.flat, R.index):
    d = np.load(W / f'refill/{nm}.npz'); e, w, old = d['e'], d['water'], d['old']; k = max(1, max(e.shape) // 1400); e, w, old = e[::k, ::k], w[::k, ::k], old[::k, ::k]
    e = np.nan_to_num(e, nan=float(d['L']) - 3); gy, gx = np.gradient(e, float(d['px']) * k); sh = np.clip(.8 + (gx + gy) * 1.2, .35, 1)
    im = np.dstack([sh * .97, sh * .96, sh * .93]); im[w] = np.array([.20, .53, .88]) * (.75 + .25 * sh[w][:, None]); a.imshow(im); a.contour(old, [.5], colors='#f47230', linewidths=2)
    a.set_xticks([]); a.set_yticks([]); a.set_title(f"{nm}  水面 {R.level_m[nm]} m、重なり {R.iou[nm]:.0%}", fontsize=20)
fig.text(.5, .07, '青はいまの標高で水を戻した範囲。橙の線は昔の湖の形。標高は国土地理院。形を思い出すための計算で、浸水の予測ではない', ha='center', fontsize=17)
fig.savefig(OUT / 'refill.png', dpi=65, bbox_inches='tight'); plt.close()

# 5 深さ
DEPTH = {'消えた': dict(巨椋池=1.82, 今江潟=2.8, 放生津潟=2.7, 板倉沼=1.3, 長沼=1.2, 馬追沼=1.7),
         '小さくなった': dict(八郎潟=4.6, 印旛沼=1.6, 手賀沼=3.5, 河北潟=2.7, 柴山潟=4.6, 神之池=2.2, 千波湖=1.2, 福島潟=1.8),
         '残った': dict(霞ヶ浦=7.58, 北浦=3.5, 外浪逆浦=9, 涸沼=3, 十三湖=2.3, 東郷池=1.8, 湖山池=5, 北潟湖=2.7, 久々子湖=2.5, 三方湖=4, 水月湖=43, 宍道湖=6.9, 中海=7.8, 加茂湖=8.2, 諏訪湖=7.8, 浜名湖=13, 猪鼻湖=12.12,
                    佐鳴湖=3.9, サロマ湖=18.29, 能取湖=21.95, 網走湖=16.46, 風蓮湖=10.97, 厚岸湖=6.87, 塘路湖=4, 屈斜路湖=120, 洞爺湖=192, 支笏湖=454.55, 十和田湖=378, 田沢湖=413.45, 猪苗代湖=103, 桧原湖=25, 秋元湖=15, 小野川湖=18, 中禅寺湖=172,
                    芦ノ湖=46, 山中湖=15, 河口湖=19, 本栖湖=126, 西湖=76.6, 池田湖=237, 青木湖=58, 木崎湖=29, 野尻湖=37, 小川原湖=45.5, 琵琶湖=98.36, 牛久沼=2)}
for k, v in DEPTH.items():
    for nm in v:
        if not ((t.name == nm) & (t.cls == k)).any(): print('分類が表と違うか表に無い', k, nm, t[t.name == nm].cls.tolist())
fig, ax = plt.subplots(figsize=(16, 6)); rng = np.random.default_rng(0)
for i, (k, v) in enumerate(DEPTH.items()):
    x = np.array(list(v.values())); ax.scatter(x, 2 - i + rng.uniform(-.22, .22, len(x)), s=110, color=COL[k], edgecolor='white'); print(k, len(x), '3 m 未満', (x < 3).sum(), '5 m 以上', (x >= 5).sum(), '最大', x.max())
ax.set_xscale('log'); ax.set_xticks([1, 2, 3, 5, 10, 30, 100, 400], ['1', '2', '3', '5', '10', '30', '100', '400 m']); ax.minorticks_off(); ax.set_yticks([2, 1, 0], [f'{k}\n{len(v)}' for k, v in DEPTH.items()])
ax.axvline(5, color='#999', ls=':'); ax.set_xlabel('いちばん深い所の深さ (1911 年の本。目盛りは 10 倍ごとに等しい幅)。\n伊庭内湖 8.0 m は、まわりの内湖と合わず疑わしいので図に入れていない'); ax.set_title('深さの記録がある湖: 消えた湖と小さくなった湖は、どれも 5 m より浅い', loc='left', fontsize=19); fig.savefig(OUT / 'depth.png', dpi=90, bbox_inches='tight')
