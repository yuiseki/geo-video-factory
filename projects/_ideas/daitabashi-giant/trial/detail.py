"""下見 2: 代田六丁目の谷を拡大し、1936 年ごろの空中写真と並べる。"""
import numpy as np, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
import fetch_dem as F
F.BBOX = (139.6585, 35.6595, 139.6675, 35.6695)
F.LAYERS['ort_riku10'] = (17, 'png')
h, ox, oy = F.dem(); old, *_ = F.mosaic('ort_riku10'); pale, *_ = F.mosaic('pale')
b = F.BBOX; ext = [b[0], b[2], b[1], b[3]]; H, W = h.shape
xs = np.linspace(b[0], b[2], W); ys = np.linspace(b[3], b[1], H)
f, ax = plt.subplots(1, 3, figsize=(27, 13))
ax[0].imshow(h, extent=ext, cmap='terrain', vmin=30, vmax=47, aspect=1.23)
c = ax[0].contour(xs, ys, h, levels=range(28, 50), colors='k', linewidths=.5); ax[0].clabel(c, fontsize=9)
ax[1].imshow(old, extent=ext, aspect=1.23); ax[2].imshow(pale, extent=ext, aspect=1.23)
for a in ax:
    a.contour(xs, ys, h, levels=[40, 43], colors=['c', 'r'], linewidths=.8)
    a.ticklabel_format(useOffset=False); a.grid(alpha=.3)
plt.tight_layout(); plt.savefig(F.BASE/'out/detail.png', dpi=72)
