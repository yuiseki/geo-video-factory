"""磁北説の確かめ: 札幌、旭川、京都、名古屋の磁気偏角 (西偏を正) を、国際標準地球磁場 IGRF で 1900 年から 2025 年まで計算する。

データ: IGRF (ppigrf パッケージ同梱の係数。1900 年より前は IGRF の範囲外なので計算しない)
使い方 (リポジトリの根から):
  uv run --no-project --with ppigrf --with numpy --with pandas python -I projects/_ideas/grid-off-north/trial/06_declination.py
出力: 標準出力 (trial/out/06_declination.txt に写す)
"""
from datetime import datetime
import numpy as np
import ppigrf

PLACES = {"札幌": (43.06, 141.35), "旭川": (43.77, 142.36), "帯広": (42.92, 143.20),
          "名古屋": (35.17, 136.90), "京都": (35.01, 135.76)}
YEARS = [1900, 1910, 1920, 1930, 1940, 1950, 1960, 1970, 1980, 1990, 2000, 2010, 2020, 2025]
for name, (lat, lon) in PLACES.items():
    out = []
    for y in YEARS:
        Be, Bn, Bu = ppigrf.igrf(lon, lat, 0.0, datetime(y, 1, 1))
        dec = np.degrees(np.arctan2(float(np.ravel(Be)[0]), float(np.ravel(Bn)[0])))
        out.append(f"{y}: {-dec:.1f}")
    print(f"{name} 西偏 (度): " + "、".join(out))
