"""Which gap between the Nobi plain and the Omi basin is the lowest, and what comes second?

データ: 国土地理院 標高タイル dem_png の z11 (1 画素およそ 60 m)
方法:
  濃尾平野 (名古屋駅) と近江盆地 (草津駅) の間で、「標高 h 以下の土地だけを通って行ける」いちばん小さい h を探す。
  標高 h 以下の画素を塗り、名古屋と草津が同じかたまりに入るかを見る (8 方向のつながり)。h を 1 m ずつ上げる。
  つながった瞬間の h が、いちばん低い越え方の峠の高さである。峠の場所は、h-1 のときの名古屋側のかたまりと
  草津側のかたまりの両方に近く、h で新しく塗られた画素から読む。
  見つけた峠のまわり 6 km をふさいで、もう一度探す。これを繰り返して 2 番目、3 番目の越え方を出す。
  海と湖 (値の無い画素) は通れないものとする。
注意: 60 m の画素なので、幅の狭い切り通しや谷は実際より高く出る。峠の高さは ±10 m ほどの目安。
出力: 標準出力と REPO/tmp/.cache/route-terrain/sekigahara_gaps.json
使い方: systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
        uv run --no-project --with numpy --with pillow --with scipy python -I 03_lowest_gap.py
"""
import json
import pathlib
import sys

import numpy as np
from scipy import ndimage

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from terrain import REPO, Dem  # noqa: E402

A, B = (136.8816, 35.1709), (135.9600, 35.0180)  # 名古屋駅、草津駅
z, lons, lats = Dem(11).grid(135.7, 34.55, 137.0, 35.65)
z = np.where(np.isnan(z), 9999.0, z)
EIGHT = np.ones((3, 3))


def cell(p):
    return int(np.argmin(abs(lats - p[1]))), int(np.argmin(abs(lons - p[0])))


def lowest(z):
    a, b = cell(A), cell(B)
    lo, hi = 0, 1500
    while lo < hi:  # smallest h with A and B connected
        h = (lo + hi) // 2
        lab, _ = ndimage.label(z <= h, structure=EIGHT)
        if lab[a] and lab[a] == lab[b]:
            hi = h
        else:
            lo = h + 1
    h = lo
    below, _ = ndimage.label(z <= h - 1, structure=EIGHT)
    # saddle: cells opened at h that lie within a few cells of both sides as they were at h-1
    new = (z <= h) & (z > h - 1)
    for reach in (2, 4, 8, 16):
        near_a = ndimage.binary_dilation(below == below[a], structure=EIGHT, iterations=reach)
        near_b = ndimage.binary_dilation(below == below[b], structure=EIGHT, iterations=reach)
        cand = np.argwhere(new & near_a & near_b)
        if len(cand):
            break
    else:
        raise SystemExit(f"no saddle found at {h} m")
    i, j = cand[len(cand) // 2]
    return h, (float(lons[j]), float(lats[i])), (i, j)


out = []
for rank in range(1, 6):
    h, where, (i, j) = lowest(z)
    print(f"{rank} 番目に低い越え方: 峠の高さ {h} m、{where[1]:.3f}N {where[0]:.3f}E")
    out.append({"rank": rank, "pass_m": h, "lonlat": where})
    r = int(6000 / 60)
    yy, xx = np.ogrid[:z.shape[0], :z.shape[1]]
    z = np.where((yy - i) ** 2 + (xx - j) ** 2 <= r * r, 9999.0, z)
(REPO / "tmp/.cache/route-terrain/sekigahara_gaps.json").write_text(json.dumps(out, ensure_ascii=False))
