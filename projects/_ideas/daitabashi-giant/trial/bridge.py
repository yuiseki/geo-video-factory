"""下見 3: 橋のあった場所を、1936 年ごろの空中写真、淡色地図、標高で見る。"""
import numpy as np, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
import fetch_dem as F
F.BBOX = (139.6515, 35.6690, 139.6625, 35.6740)
F.LAYERS['ort_riku10'] = (17, 'png'); F.LAYERS['pale'] = (17, 'png')
h, *_ = F.dem(); b = F.BBOX; ext = [b[0], b[2], b[1], b[3]]
f, ax = plt.subplots(3, 1, figsize=(18, 30))
for a, im in zip(ax, [F.mosaic('ort_riku10')[0], F.mosaic('pale')[0], h]):
    a.imshow(im, extent=ext, aspect=1.23, **({'cmap': 'terrain', 'vmin': 38, 'vmax': 50} if im.ndim == 2 else {}))
    a.ticklabel_format(useOffset=False); a.grid(alpha=.3)
plt.tight_layout(); plt.savefig(F.BASE/'out/bridge.png', dpi=60)
