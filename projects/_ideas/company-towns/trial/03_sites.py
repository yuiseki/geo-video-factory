"""物差し 5: いちばん大きな工場の敷地と、街 (人が続けて住む所) の広さの比 (02_bounds.py の後に実行)。

材料: 手元の日本の OSM 抽出 (2026-08-31) から landuse=industrial、man_made=works を抜いた
tmp/.cache/company-towns/osm/ind.osm.pbf (osmium tags-filter で作る)、市区町村の境 (jp-admin)、2020 年国勢調査 250 m マスの人口。
敷地は、OSM の工業地の形のうち、すき間 60 m までをつないだ塊。市町村の境で切る。1 つの会社とは限らないので、名前を見て確かめる。
街は、250 m マスで 1 km2 あたり 1,000 人以上のマスの合計。
"""
from pathlib import Path
import sys, os, subprocess
import geopandas as gpd, pandas as pd
ROOT = Path(__file__).resolve().parents[4]; C = ROOT / "tmp/.cache/company-towns"
PUB = Path(os.environ.get("HF_PUBLISHED", ROOT / "../../hf_data/__published"))
g = C / "osm/ind.gpkg"
if not g.exists():
    subprocess.run(["ogr2ogr", "-f", "GPKG", g, C / "osm/ind.osm.pbf", "multipolygons", "-oo", "USE_CUSTOM_INDEXING=NO", "-nlt", "PROMOTE_TO_MULTI", "-skipfailures"], check=False)

b = pd.read_csv(ROOT / "projects/_ideas/company-towns/trial/out/bounds.csv")
m = gpd.read_parquet(PUB / "jp-admin-2026-09/data/municipalities.parquet", columns=["code5", "pref", "city", "name", "geometry"]).to_crs(6668)
m = m[m.code5.astype(int).isin(b.code)]
CRS = 6690  # UTM 53N。東西に広いので、面積は正積図法 (6933) で測る
cells = pd.read_parquet(ROOT / "tmp/.cache/narrowest-towns/cells.parquet")   # 250 m マスの人口 (narrowest-towns の 01_towns.py が作る)
import numpy as np
cells["lat"] = 20 + (cells.r + .5) / 480
cells["km2"] = (111.0 / 480) * (111.32 * np.cos(np.radians(cells.lat)) / 320)
cells = cells[cells["pop"] / cells.km2 >= 1000]
town = cells.groupby("muni").agg(km2=("km2", "sum"), pop=("pop", "sum"))
rows = []
for x in m.itertuples():
    q = gpd.read_file(g, bbox=x.geometry.bounds, columns=["name", "landuse", "man_made", "other_tags"]).to_crs(6668)
    q["geometry"] = q.make_valid().intersection(x.geometry)
    q = q[~q.is_empty]; q["ha"] = q.to_crs(6933).area / 1e4
    t = town.loc[x.pref + x.city] if x.pref + x.city in town.index else None
    q = q.sort_values("ha", ascending=False).head(6)
    tk = t.km2 if t is not None else np.nan
    print(x.name, f"街 {tk:.2f} km2", "｜".join(f"{r.name_ or '?'} {r.ha:.0f}ha" for r in q.rename(columns={'name': 'name_'}).itertuples()))
    if q.empty: continue   # OSM に工業地の形が無い町
    r0 = q.iloc[0]; rows.append((int(x.code5), x.name, tk, r0["name"], round(r0.ha, 1), round(r0.ha / 100 / tk, 3)))
pd.DataFrame(rows, columns=["code", "name", "town_km2", "site", "site_ha", "ratio"]).sort_values("ratio", ascending=False).to_csv(ROOT / "projects/_ideas/company-towns/trial/out/sites.csv", index=False)
