"""都県ごとの面積を出し、公表値 (東京都の江戸期 約 2,700 ha、明治から平成 2 年 約 6,000 ha) と突き合わせる。
標高 0 m 以下のマスに住む人との重なりも出す (企画 lowland-population と答えが重ならないかの確認)。
再現: 02 のあとに、同じ囲み方 (systemd-run と HF_DATA) で実行する。"""
import os
from pathlib import Path
import geopandas as gpd
import pandas as pd
import shapely
REPO = Path(__file__).resolve().parents[4]
HF = Path(os.environ["HF_DATA"])
OUT = REPO / "tmp/.cache/edo-coastline-population/out"
for k, n in (("13", "東京都"), ("14", "神奈川県"), ("12", "千葉県")):
    d = pd.read_parquet(HF / f"__published/estat-boundary-2020/data/parquet/r2ka{k}.parquet", columns=["geometry"])
    g = gpd.GeoDataFrame(geometry=shapely.from_wkb(d.geometry.values), crs=4612).cx[139.55:140.25, 35.18:35.80].to_crs(6677)
    g["geometry"] = g.geometry.make_valid()
    for z in ("after1909", "before1909"):
        x = gpd.overlay(g, gpd.read_file(OUT / "reclaimed.gpkg", layer=z), how="intersection", keep_geom_type=True)
        print(n, z, round(x.area.sum() / 1e4), "ha")
m = pd.read_csv(OUT / "by_mesh.csv", dtype={"KEY_CODE": str, "prefecture": str})
e = pd.read_parquet(REPO / "tmp/.cache/lowland-population/out/resampled.parquet", columns=["c", "prefecture", "elev_best"]).astype({"c": str, "prefecture": str})
m = m.merge(e, left_on=["KEY_CODE", "prefecture"], right_on=["c", "prefecture"], how="left")
for name, zs in (("狭い案と吉田新田", ["after", "before_s", "yoshida"]), ("広い案と吉田新田", ["after", "before_s", "yoshida", "before_n"])):
    f = (m[zs].sum(axis=1) / m.land.where(m.land > 1)).fillna(0).clip(0, 1) * m["pop"]
    print(name, round(f.sum()), "うち標高 0 m 以下のマス", round(f[m.elev_best <= 0].sum()), f.groupby(m.prefecture).sum().round().to_dict())
    for lab, lo in (("inside", .99), ("touch", .01)):
        ff = (m[zs].sum(axis=1) / m.land.where(m.land > 1)).fillna(0)
        print("  ", lab, m["pop"][ff >= lo].sum())
    print("   center", m["pop"][m[["c_" + z for z in zs]].any(axis=1)].sum())
