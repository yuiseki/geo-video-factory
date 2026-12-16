"""方法の確かめ: 宮地嶽神社 (福岡県福津市) の「光の道」(毎年 2 月と 10 月の 20 日前後に参道の先に夕日が沈む、
クロスロード福岡と JNTO の案内) を、同じ計算で再現できるか。

データ: OSM 2026-08-31 の点。宮地嶽神社 (place_of_worship の外形の重心 33.78006,130.48598) と
  宮地嶽神社 第一の鳥居 (33.77690,130.47071)。参道の方位 = 神社から第一の鳥居への方位とする。
観測者: 神社の位置 (石段の上の近く、正確な撮影位置ではない)。地平線は horizon.py (海の上は 0 m)。
使い方: systemd-run ... uv run --no-project --python-preference only-managed --with skyfield --with pyproj --with pillow --with numpy python -I 04_miyajidake_check.py
"""
import pathlib
import sys

from pyproj import Geod

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from horizon import terrain_horizon  # noqa: E402
from sun import align_dates  # noqa: E402

G = Geod(ellps="GRS80")
lat, lon = 33.78006, 130.48598
az = G.inv(lon, lat, 130.47071, 33.77690)[0] % 360
(t_ang, t_d, t_h), h_obs = terrain_horizon(lat, lon, az)
print(f"参道の方位 {az:.2f} 度、観測者の標高 {h_obs:.1f} m、地平線 {t_ang:.2f} 度 ({t_d/1000:.1f} km 先、標高 {t_h:.0f} m)")
for nm, h, limb in (("平らな地平線 0 度、中心", 0.0, "center"), ("本物の地平線、中心", t_ang, "center"), ("本物の地平線、下の縁", t_ang, "lower")):
    r = align_dates(lat, lon, az, h, False, limb=limb)
    print(nm, [f"{x['day']} {x['event']:%H:%M} ずれ{x['off_deg']:+.2f} 度 (1 日 {x['day_rate']:+.2f} 度)" for x in r])
