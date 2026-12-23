"""県庁所在地の市の駅が、県で 1 番ではない県を数える。

再現の手順
1. 国土数値情報「駅別乗降客数 2024 年度版」S12-25_GML.zip を
   tmp/.cache/capital-station-not-busiest/s12_25/ に置く (CC BY 4.0)。
2. jp-admin-2026-09 の data/municipalities.parquet の場所を JP_ADMIN に入れる (CC BY 4.0)。
3. リポジトリの根で実行する。
   systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
     env JP_ADMIN=<municipalities.parquet> python3 projects/_ideas/capital-station-not-busiest/trial/01_rank.py

数え方の決まりは research/findings.md の「数え方」。県庁の座標は、このファイルの CAP に概略値で持つ。
"""
import json
import os
import zipfile
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import fcluster, linkage

ROOT = Path.cwd()
CACHE = ROOT / "tmp/.cache/capital-station-not-busiest"
OUT = ROOT / "projects/_ideas/capital-station-not-busiest/trial/out"
YEARS = range(2011, 2025)
# 県庁所在地: 市、県庁の緯度と経度 (概略)。東京は特別区部
CAP = """札幌市 43.064 141.347|青森市 40.824 140.740|盛岡市 39.704 141.153|仙台市 38.269 140.872|秋田市 39.719 140.102
山形市 38.240 140.363|福島市 37.750 140.468|水戸市 36.342 140.447|宇都宮市 36.566 139.884|前橋市 36.391 139.061
さいたま市 35.857 139.649|千葉市 35.605 140.123|特別区部 35.690 139.692|横浜市 35.448 139.643|新潟市 37.902 139.023
富山市 36.695 137.211|金沢市 36.595 136.626|福井市 36.065 136.222|甲府市 35.664 138.568|長野市 36.651 138.181
岐阜市 35.391 136.722|静岡市 34.977 138.383|名古屋市 35.180 136.907|津市 34.730 136.509|大津市 35.004 135.868
京都市 35.021 135.756|大阪市 34.686 135.520|神戸市 34.691 135.183|奈良市 34.685 135.833|和歌山市 34.226 135.168
鳥取市 35.504 134.238|松江市 35.472 133.051|岡山市 34.662 133.935|広島市 34.396 132.459|山口市 34.186 131.471
徳島市 34.066 134.559|高松市 34.340 134.043|松山市 33.842 132.766|高知市 33.560 133.531|福岡市 33.606 130.418
佐賀市 33.249 130.299|長崎市 32.750 129.868|熊本市 32.790 130.742|大分市 33.238 131.613|宮崎市 31.911 131.424
鹿児島市 31.560 130.558|那覇市 26.212 127.681"""
CAP = [c.split() for line in CAP.splitlines() for c in line.split("|")]


def load():
    z = zipfile.ZipFile(CACHE / "s12_25/S12-25_GML.zip")
    p = CACHE / "s12_25/stations.geojson"
    if not p.exists():
        p.write_bytes(z.read("S12-25_GML/UTF-8/S12-25_NumberOfPassengers.geojson"))
    g = gpd.read_file(p)
    g = g.rename(columns={"S12_001": "name", "S12_001g": "grp", "S12_002": "op", "S12_003": "line", "S12_005": "kind", "S12_060": "note"})
    for i, y in enumerate(YEARS):
        g[f"n{y}"] = pd.to_numeric(g[f"S12_{9 + 4 * i:03d}"]).fillna(0)
        g[f"d{y}"] = pd.to_numeric(g[f"S12_{7 + 4 * i:03d}"])
    g["geometry"] = g.geometry.interpolate(0.5, normalized=True)
    g = g.set_crs(6668, allow_override=True).to_crs(4326)
    a = gpd.read_parquet(os.environ["JP_ADMIN"]).to_crs(4326)
    return g, a


def main():
    g, a = load()
    print(a.drop(columns="geometry").iloc[0].to_dict())
    a.drop(columns="geometry").to_csv(CACHE / "admin.csv", index=False)
    a = a[~a.is_empty & a.geometry.notna()]
    j = gpd.sjoin_nearest(g.to_crs(3857), a[["pref_code", "lg_code", "geometry"]].to_crs(3857), max_distance=3000)
    j = j[~j.index.duplicated()]
    j = j.merge(a[["lg_code"] + [c for c in a.columns if c not in ("geometry", "bbox", "lg_code", "pref_code")]], on="lg_code")
    p = gpd.GeoDataFrame(j, geometry="geometry", crs=3857).to_crs(4326)
    p["lon"], p["lat"] = p.geometry.x, p.geometry.y
    pd.DataFrame(p.drop(columns=["geometry"] + [c for c in p.columns if c.startswith("S12_")])).to_parquet(CACHE / "stations.parquet")
    print(len(g), len(p), p.columns.tolist())


if __name__ == "__main__":
    main()
