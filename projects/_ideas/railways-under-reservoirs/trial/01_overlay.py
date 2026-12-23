"""OpenStreetMap の廃線と湖を重ね、湖の中を通る線路の跡を探す。

再現の手順 (リポジトリの根で実行する。geopandas と shapely 2 が要る)
1. 線路: osmium tags-filter japan-260831.osm.pbf w/railway w/abandoned:railway w/razed:railway w/disused:railway w/historic:railway w/historic=railway w/demolished:railway w/removed:railway w/was:railway w/old_railway -o rail.osm.pbf
   osmium export rail.osm.pbf -f geojsonseq -u type_id --geometry-types=linestring -o rail.seq
   湖: osmium tags-filter japan-260831.osm.pbf wr/natural=water wr/waterway=riverbank wr/landuse=reservoir nwr/waterway=dam -o water.osm.pbf
   osmium export water.osm.pbf -f geojsonseq -u type_id --geometry-types=polygon,point,linestring -o water.seq
2. systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- python3 <このファイル>
データ: OpenStreetMap (ODbL)
出力: tmp/.cache/railways-under-reservoirs/overlay.csv、overlay.gpkg、lakes.gpkg
"""
import json
from pathlib import Path
import geopandas as gpd
import pandas as pd
from shapely.geometry import shape

C = Path("tmp/.cache/railways-under-reservoirs")
DEAD = {"abandoned", "razed", "disused", "dismantled", "historic", "demolished", "removed", "destroyed", "obliterated"}

lk = []
for line in open(C / "water.seq", encoding="utf8"):
    f = json.loads(line.lstrip("\x1e"))
    if "Polygon" not in f["geometry"]["type"]:
        continue
    p = f["properties"]
    lk.append(dict(lake=p.get("name", ""), water=p.get("water") or p.get("landuse") or "", geometry=shape(f["geometry"])))
lk = gpd.GeoDataFrame(lk, crs=4326).to_crs(6933)
lk["km2"] = lk.area / 1e6
lk = lk[lk.km2 > 0.03].reset_index(drop=True)
lk.to_crs(4326).to_file(C / "lakes.gpkg")

rl = []
for line in open(C / "rail.seq", encoding="utf8"):
    f = json.loads(line.lstrip("\x1e"))
    p = f["properties"]
    pref = [k for k in p if ":" in k and k.split(":")[0] in DEAD | {"was"} and k.split(":")[1] == "railway"]
    st = p.get("railway", "")
    if not (st in DEAD or pref or "old_railway" in p or p.get("historic") == "railway"):
        live = 1
    else:
        live = 0
    if live and (p.get("tunnel") == "yes" or p.get("bridge")):
        continue
    rl.append(dict(id=f.get("id"), live=live, state=st or ",".join(pref), kind=" ".join(str(p[k]) for k in pref) or p.get("abandoned", ""),
                   name=p.get("name") or p.get("old_name") or p.get("abandoned:name") or "", tunnel=p.get("tunnel", ""), bridge=p.get("bridge", ""),
                   geometry=shape(f["geometry"])))
rl = gpd.GeoDataFrame(rl, crs=4326).to_crs(6933)
print("線路", len(rl), "廃線", (rl.live == 0).sum(), "湖", len(lk))
j = gpd.overlay(rl[rl.live == 0], lk, how="intersection", keep_geom_type=True)
ll = j.to_crs(4326)
G = ll.crs.get_geod()
j["m"] = [G.geometry_length(g) for g in ll.geometry]
c = ll.geometry.representative_point()
j["lon"], j["lat"] = c.x.round(4), c.y.round(4)
j = j[j.m > 20]
j.to_crs(4326).to_file(C / "overlay.gpkg")
j["cell"] = j.lon.round(1).astype(str) + "," + j.lat.round(1).astype(str)
g = j.groupby([j.lake, j.cell, "live"]).agg(m=("m", "sum"), n=("m", "size"), km2=("km2", "max"), lat=("lat", "median"), lon=("lon", "median"),
                                   names=("name", lambda s: "/".join(sorted(set(x for x in s if x)))[:80])).reset_index().sort_values(["live", "m"], ascending=[True, False])
g.to_csv(C / "overlay.csv", index=False)
pd.set_option("display.width", 220, "display.max_rows", 300, "display.unicode.east_asian_width", True)
print(g[g.m > 60].round(2).to_string())
