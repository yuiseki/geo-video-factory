"""確認用の図: 治水地形分類図に川の向き、岩、堤防を重ね、岩の空中写真を添える。out/map.png に描く。"""
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, matplotlib.patheffects as pe
import gsi, measure as m
plt.rcParams['font.family'] = 'Noto Sans CJK JP'
BOX = (134.565, 33.918, 134.668, 33.962)
im, o = gsi.mosaic('lcmfc2', BOX, 15)
f = lambda pt: (gsi.px(*pt, 15)[0]-o[0], gsi.px(*pt, 15)[1]-o[1])
fig, ax = plt.subplots(figsize=(19.2, 10.8), dpi=100); ax.imshow(im, alpha=.8); ax.axis('off')
halo = [pe.withStroke(linewidth=5, foreground='white')]
def text(s, xy, at, c='black', size=22): ax.annotate(s, f(xy), at, fontsize=size, color=c, weight='bold', path_effects=halo, arrowprops=dict(arrowstyle='-', color=c, lw=2.5))
c = [f(m.mid(k)) for k in (13, 12, 11, 10, 9)]
for a, b in zip(c, c[1:]): ax.annotate('', b, a, arrowprops=dict(arrowstyle='-|>,head_width=.7,head_length=1.2', color='#08306b', lw=7))
ax.plot(*zip(*[f(p) for p in m.LEVEE]), color='#d7191c', lw=8)
ax.plot(*f(m.ROCK), '*', ms=38, color='#d7191c', mec='white', mew=2.5)
W, H = im.size
text('古毛の大岩', m.ROCK, (W*.17, H*.05), '#a50f15', 28)
text('左岸の堤防 (万代堤のあった所)', m.LEVEE[1], (W*.32, H*.04), '#a50f15')
ax.text(W*.02, H*.93, '那賀川は北へ流れて来て、山の下で\n東へ約 100 度曲がります', fontsize=22, weight='bold', color='#08306b', path_effects=halo, va='bottom')
ax.text(W*.50, H*.30, '青い縞 = 旧河道。堤防の裏から北の平野へ続きます', fontsize=22, weight='bold', color='#08519c', path_effects=halo)
w = 2000/(40075016.7*.8296/256/2**15); ax.plot([W*.50, W*.50+w], [H*.96]*2, 'k', lw=6); ax.text(W*.50+w/2, H*.95, '2 km', ha='center', va='bottom', fontsize=20, path_effects=halo)
x, y = m.ROCK; r = .00055; ph, _ = gsi.mosaic('seamlessphoto', (x-r, y-r*.7, x+r, y+r*.7), 18)
i = ax.inset_axes([.74, .02, .25, .33]); i.imshow(ph); i.set_xticks([]); i.set_yticks([])
i.set_title('空中写真の古毛の大岩 (幅 約 100 m の範囲)', fontsize=15, weight='bold', path_effects=halo)
fig.text(.01, .008, '出典: 国土地理院 治水地形分類図 (更新版)、全国最新写真 (シームレス) を加工', fontsize=14)
fig.subplots_adjust(0, .035, 1, 1); fig.savefig(gsi.WORK/'out/map.png')
