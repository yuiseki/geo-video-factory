"""取りこぼしを探す。ダムの堤に接する湖のうち、いまの線路か廃線が 600 m 以内にある物を全部挙げる。

先に 01_overlay.py を走らせる (lakes.gpkg を使う)。挙がった湖を 1 つずつ、5 万分の 1 の旧版地図と年史で確かめる。
systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- python3 <このファイル>
データ: OpenStreetMap (ODbL)
"""
import json
from pathlib import Path
import geopandas as gpd
import pandas as pd
from shapely.geometry import shape
C = Path("tmp/.cache/railways-under-reservoirs")
dm = []
for l in open(C / "water.seq", encoding="utf8"):
    if '"waterway":"dam"' not in l: continue
    f = json.loads(l.lstrip("\x1e")); dm.append(dict(dam=f["properties"].get("name") or "", height=f["properties"].get("height") or "", geometry=shape(f["geometry"])))
dm = gpd.GeoDataFrame(dm, crs=4326).to_crs(6933)
lk = gpd.read_file(C / "lakes.gpkg").to_crs(6933); lk["lid"] = lk.index
lk = lk[lk.km2 > .15]
a = dm.copy(); a["geometry"] = a.buffer(150)
j = gpd.sjoin(lk, a[["dam", "height", "geometry"]], predicate="intersects")
info = j.groupby("lid").agg(dam=("dam", lambda s: "/".join(sorted({x for x in s if x}))[:40]))
lk = lk[lk.lid.isin(info.index)].join(info, on="lid")
rl = []
for l in open(C / "rail.seq", encoding="utf8"):
    f = json.loads(l.lstrip("\x1e")); p = f["properties"]; st = p.get("railway", "")
    if st in {"subway", "tram", "platform", "station", "monorail", "proposed", "construction"} or p.get("highspeed") == "yes": continue
    rl.append(dict(line=p.get("name") or "無名", st=st, geometry=shape(f["geometry"])))
rl = gpd.GeoDataFrame(rl, crs=4326).to_crs(6933)
b = lk.copy(); b["geometry"] = b.buffer(600 / .82)
k = gpd.sjoin(rl, b[["lid", "geometry"]], predicate="intersects")
s = k.groupby("lid").agg(lines=("line", lambda s: "/".join(sorted(set(s)))[:70]), st=("st", lambda s: ",".join(sorted(set(s)))[:40]))
o = lk.join(s, on="lid", how="inner"); c = o.to_crs(4326).representative_point(); o["lat"], o["lon"] = c.y.round(3), c.x.round(3)
o = o[["lake", "dam", "km2", "lat", "lon", "lines", "st"]].sort_values("lat", ascending=False)
o.to_csv(C / "nearby.csv", index=False); print(len(lk), "湖のうち", len(o)); print(o.round(2).to_csv(sep="|", index=False))
