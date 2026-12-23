"""いま旅客駅が無い市区町村を出す。

再現の手順 (リポジトリの根で実行する)
  CACHE=tmp/.cache/lost-rail-cities
  1. N02-25_GML.zip (国土数値情報 鉄道 2025 年度、CC BY 4.0) を $CACHE/n02 に取り、UTF-8 の geojson を展開する
  2. ADMIN に jp-admin-2026-09 の municipalities.parquet の場所を入れる
  3. systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
     uv run --no-project --with geopandas --with pyarrow python <このファイル>
出力: $CACHE/muni.parquet (1,741 市区町村)、$CACHE/no_station.csv
政令指定都市は市で 1 つ、東京の特別区は区で 1 つ。北方領土の 6 村は数えない。
"""
import os
from pathlib import Path

import geopandas as gpd
import pandas as pd
import shapely

C = Path("tmp/.cache/lost-rail-cities")
a = pd.read_parquet(os.environ["ADMIN"])
a = a[(a["ward"].isna()) | (a["pref"] == "東京都")]
a = a[~((a["code5"] >= "01695") & (a["code5"] <= "01700"))]
print("市区町村", len(a))
g = gpd.GeoDataFrame(a.drop(columns=["geometry", "bbox"]),
                     geometry=shapely.from_wkb(a["geometry"].values), crs="EPSG:4326")
s = gpd.read_file(C / "n02/N02-25_GML/UTF-8/N02-25_Station.geojson").to_crs(4326)
s["line_geom"] = s.geometry
s["geometry"] = s.geometry.apply(lambda x: x.interpolate(0.5, normalized=True) if x.geom_type == "LineString" else x.representative_point())
print("N02 の駅", len(s), s["N02_001"].value_counts().to_dict())
j = gpd.sjoin(s, g[["code5", "geometry"]], predicate="within")
print("どの市区町村にも入らない駅", sorted(set(s.loc[~s.index.isin(j.index), "N02_005"])))
g["n_all"] = g["code5"].map(j.groupby("code5").size()).fillna(0).astype(int)
nc = j[~j["N02_001"].isin(["13", "14", "24"])]
g["n_no_cable"] = g["code5"].map(nc.groupby("code5").size()).fillna(0).astype(int)
g["kinds"] = g["code5"].map(j.groupby("code5")["N02_001"].agg(lambda x: "/".join(sorted(set(x)))))
s2 = s.set_geometry("line_geom", crs=4326)
k = gpd.sjoin(s2[["N02_005", "N02_003", "line_geom"]], g[["code5", "geometry"]], predicate="intersects")
g["touch"] = g["code5"].map(k.groupby("code5")["N02_005"].agg(lambda x: "/".join(sorted(set(x)))))
g.to_parquet(C / "muni.parquet")
z = g[g["n_no_cable"] == 0]
z.drop(columns="geometry").to_csv(C / "no_station.csv", index=False)
kind = z["name"].str[-1].value_counts().to_dict()
print("駅が無い", len(z), kind, "人口", z["population"].sum())
print("鋼索線だけ", z[z["n_all"] > 0]["name"].tolist())
print("ホームが境にかかる", z[z["touch"].notna() & (z["n_all"] == 0)][["name", "touch"]].values.tolist())
print(z[z["name"].str.endswith("市")].sort_values("population", ascending=False)[["pref", "name", "population"]].to_string())
