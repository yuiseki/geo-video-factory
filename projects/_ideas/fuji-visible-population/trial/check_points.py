"""Check named places against the viewshed: margin (m) by which the summit line of sight clears the terrain.

Data: viewshed npz from viewshed.py (rays of ground heights H). Method: for every ray sample within RADIUS_KM of the
place, margin = ground height - (height a point there would need to see the summit), with the same curvature,
refraction and 1.5 km crater-rim exclusion as viewshed.py. The best (largest) margin nearby is reported, with its
distance from 剣ヶ峰. margin >= -1.5 means visible at eye height 1.5 m.

Usage (from REPO):
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    python3 -I projects/_ideas/fuji-visible-population/trial/check_points.py viewshed_z11_k0.13.npz
"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from analyze import CACHE, inverse  # noqa: E402

R = 6371000.0
SUMMIT_H = 3776.0
PLACES = {
    '色川富士見峠 (和歌山県那智勝浦町、記録 322.9 km)': (135.849, 33.694, 2.0),
    '妙法山 (和歌山県那智勝浦町、旧記録 322.6 km)': (135.888, 33.648, 2.0),
    '花塚山 (福島県川俣町・飯舘村、北限 308 km、DEM の頂)': (140.667, 37.650, 1.0),
    '日山 (福島県、二本松市・葛尾村ほか)': (140.684, 37.543, 1.0),
    '八丈島 三原山 (南限 271 km)': (139.833, 33.083, 2.0),
    '銚子ポートタワー付近 (東限)': (140.858, 35.733, 1.0),
    '皆子山 (京都府最高峰、OSM の頂)': (135.835, 35.202, 1.0),
    '武奈ヶ岳 (滋賀県)': (135.888, 35.250, 2.0),
    '名古屋 名古屋城付近': (136.900, 35.185, 2.0),
    '大阪 通天閣付近': (135.506, 34.652, 2.0),
    '高崎駅付近': (139.012, 36.323, 2.0),
    '富士見町 (長野県)': (138.240, 35.915, 2.0),
}


def main():
    z = np.load(CACHE / sys.argv[1])
    az_step, step = float(z['meta'][2]), float(z['meta'][3])
    k = float(z['meta'][1])
    reff = R / (1 - k)
    H, d = z['H'].astype(np.float64), z['d']
    for name, (lon, lat, rad) in PLACES.items():
        a, dist = inverse(np.array(lon), np.array(lat))
        da = math.degrees(rad * 1000 / dist)
        best = None
        for ia in range(int((a - da) / az_step), int((a + da) / az_step) + 1):
            ia %= H.shape[0]
            h = H[ia]
            drop = d ** 2 / (2 * reff)
            ang = (h - drop - SUMMIT_H) / d
            ang[d < 1500] = -np.inf
            prev = np.concatenate([[-np.inf], np.maximum.accumulate(ang)[:-1]])
            need = prev * d + SUMMIT_H + drop
            sel = np.abs(d - dist) <= rad * 1000
            margin = h[sel] - need[sel]
            j = int(np.argmax(margin))
            if best is None or margin[j] > best[0]:
                best = (margin[j], d[sel][j] / 1000, h[sel][j], ia * az_step)
        print(f'{name}: 中心まで {dist / 1000:.1f} km, 近く(半径{rad}km)の最良の余裕 {best[0]:+.0f} m (地点 {best[1]:.1f} km, 標高 {best[2]:.0f} m)')


if __name__ == '__main__':
    main()
