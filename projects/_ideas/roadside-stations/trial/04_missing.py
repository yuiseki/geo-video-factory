"""03 で座標が付かなかった駅について、「道の駅」と書かれていない OSM の名前から、同じ市町村の候補を並べる (目で選ぶため)。
手順: リポジトリの根で
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- python3 <このファイル> <jp-admin の municipalities.parquet>
"""
import json, sys
from pathlib import Path
import geopandas as gpd, pandas as pd
from shapely.geometry import shape
C = Path("tmp/.cache/roadside-stations/data")
R = []
for line in open(C / "miss.geojsonseq"):
    d = json.loads(line); p = d["properties"]
    if p.get("name") and not p.get("public_transport") and not p.get("railway") and not p.get("waterway") and p.get("highway") in (None, "rest_area", "services", "bus_stop"):
        c = shape(d["geometry"]).centroid
        kind = ",".join(f"{k}={p[k]}" for k in ("highway", "amenity", "shop", "tourism", "building", "leisure", "place") if k in p)
        R.append((d["id"], p["name"], kind, c.x, c.y))
o = pd.DataFrame(R, columns="id name kind lon lat".split())
g = gpd.GeoDataFrame(o, geometry=gpd.points_from_xy(o.lon, o.lat), crs=4326)
m = gpd.read_parquet(sys.argv[1], columns=["pref", "city", "geometry"]).to_crs(4326)
g = gpd.sjoin(g, m, how="inner", predicate="within")
s = pd.read_csv(C / "stations.csv")
for r in s[s.lat.isna()].itertuples():
    town = r.addr.split("郡")[-1]
    k = g[(g.pref == r.pref) & (g.city == town)]
    k = k[~k.name.str.contains("バス|公民館|小学校|保育|幼稚")] if len(k) > 14 else k
    print("##", r.pref, r.addr, r.name)
    for x in k.head(14).itertuples():
        print("   ", x.id, x.name, x.kind, round(x.lat, 5), round(x.lon, 5))
