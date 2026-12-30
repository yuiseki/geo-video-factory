"""確認用の図: 旧代田橋の辺り、代田橋駅、足跡とされる谷を、標高と陰影で見せる。"""
import csv
from pathlib import Path
import numpy as np, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LightSource
import fetch_dem as F
plt.rcParams['font.family'] = 'Noto Sans CJK JP'
F.BBOX = (139.6525, 35.6605, 139.6685, 35.6740)
h, *_ = F.dem(); b = F.BBOX; H, W = h.shape; ext = [b[0], b[2], b[1], b[3]]
rgb = LightSource(315, 40).shade(h, cmap=plt.cm.terrain, vmin=28, vmax=52, vert_exag=6, dx=3.9, dy=3.9, blend_mode='soft')
f, (a, p) = plt.subplots(1, 2, figsize=(22, 13), width_ratios=[1.5, 1])
a.imshow(rgb, extent=ext, aspect=1.23)
xs = np.linspace(b[0], b[2], W); ys = np.linspace(b[3], b[1], H)
a.contour(xs, ys, h, levels=[42], colors='k', linewidths=.8)
box = dict(fc='white', ec='k', alpha=.9)
for (x, y), t, (tx, ty) in [((139.6566, 35.6714), '橋「代田橋」のあった辺り (推定)\n玉川上水が甲州街道をくぐる所', (139.6530, 35.6731)),
                            ((139.6597, 35.6712), '京王線 代田橋駅', (139.6605, 35.6722)),
                            ((139.6623, 35.6662), '巨人の足跡とされる窪地\n(旧守山小学校の北から東)', (139.6636, 35.6685)),
                            ((139.6617, 35.6654), '旧守山小学校', (139.6560, 35.6645))]:
    a.plot(x, y, 'o', c='red', ms=11, mec='w'); a.annotate(t, (x, y), (tx, ty), fontsize=17, bbox=box, arrowprops=dict(arrowstyle='-', lw=2))
a.plot([139.6530]*2+[139.6530+200/90450]*2, [35.6612]*4, 'k-', lw=5); a.text(139.6530, 35.6614, '200 m', fontsize=16)
a.set_title('標高 (国土地理院 5 m メッシュ)。黒い線は標高 42 m', fontsize=19); a.set_xticks([]); a.set_yticks([])
R = list(csv.reader((Path(__file__).resolve().parents[1]/'research/valley.csv').open()))[1:]
d = [float(r[2]) for r in R]; lo = [float(r[3]) for r in R]; sh = [float(r[4]) for r in R]
p.fill_between(d, 32, lo, color='#c8a878'); p.plot(d, lo, 'o-', c='#604020', lw=3, label='谷底'); p.plot(d, sh, 's--', c='green', label='両肩の低いほう')
p.axvspan(50, 50+182, color='red', alpha=.15); p.text(60, 32.4, '柳田国男の「約百間」= 182 m', fontsize=16)
p.set_xlabel('谷の北の端からの距離 (m)、右が下流', fontsize=16); p.set_ylabel('標高 (m)', fontsize=16); p.set_ylim(32, 46); p.legend(fontsize=16)
p.set_title('谷の縦断面 (高さを強調)', fontsize=19); p.tick_params(labelsize=14)
plt.figtext(.01, .01, '出典: 地理院タイル (標高タイル DEM5A) を加工して作成', fontsize=14); plt.tight_layout(rect=(0, .02, 1, 1)); plt.savefig(F.BASE/'out/map.png', dpi=70)
