"""目で選んだ OSM の番号で座標を足し、残りについて同じ市町村の「道の駅」の使っていない名前を並べる。
手順: リポジトリの根で
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- python3 <このファイル> <jp-admin の municipalities.parquet>
出力: data/stations2.csv
"""
import json, sys
from pathlib import Path
import geopandas as gpd, pandas as pd
from shapely.geometry import shape
C = Path("tmp/.cache/roadside-stations/data")
PICK = {  # 国の一覧の名前: OSM の番号 (04 の結果を目で見て、名前と市町村が合う物だけ)
    "からむし織の里しょうわ": "n309824103", "みなかみ水紀行館": "a865672854", "漢学の里しただ": "n5432919021", "西山ふるさと公苑": "n5760881824",
    "じょんのびの里高柳": "n6937003385", "なかじまロマン峠": "n900943509", "モンデウス飛騨位山": "w1176717812",
    "デンパーク安城": "w236415912", "しんあさひ風車村": "w1227705688", "京丹波 味夢の里": "n3647092988", "こんだ温泉ぬくもりの郷": "n3500894750",
    "なら歴史芸術文化村": "w1037496981", "きなりの郷下北山": "w362768025", "マイントピア別子": "w368267049", "小松オアシス": "a887173912",
    "東洋町": "w1123183630", "水辺プラザかもと": "n6521054846", "美里「佐俣の湯」": "w333214766", "東陽": "n6495753422", "大野温泉": "n6495126825", "たからべ": "n4757342708",
}
# 2 回目: 下の「使っていない名前」を見て選んだ物 (改名、読みの違い)
PICK2 = json.loads((Path(__file__).parent / "pick2.json").read_text()) if (Path(__file__).parent / "pick2.json").exists() else {}
PICK.update(PICK2)
feat = {}
for f in ("miss.geojsonseq", "named.geojsonseq"):
    for line in open(C / f):
        d = json.loads(line); n = d["properties"].get("name")
        if n:
            c = shape(d["geometry"]).centroid; feat[d["id"]] = (n, c.x, c.y, d["properties"])
s = pd.read_csv(C / "stations.csv")
for i, r in s[s.lat.isna()].iterrows():
    if r["name"] in PICK:
        n, x, y, _ = feat[PICK[r["name"]]]
        s.loc[i, ["lat", "lon", "osm", "osm_name", "osm_city", "same", "score"]] = [y, x, PICK[r["name"]], n, r.addr, True, 1]
# 山田町には「やまだ」が 2 か所あり、03 は古い方 (いまの「ふなこし」) を選んだ。新しい方へ直す
q = feat["a2392523994"]; s.loc[(s["name"] == "やまだ") & (s.pref == "岩手県"), ["lat", "lon", "osm"]] = [q[2], q[1], "a2392523994"]
used = set(s.osm.dropna())
o = pd.DataFrame([(k, v[0], v[1], v[2]) for k, v in feat.items() if "道の駅" in v[0] and k not in used and v[3].get("highway") not in ("bus_stop", "traffic_signals") and not v[3].get("public_transport")], columns="id name lon lat".split())
m = gpd.read_parquet(sys.argv[1], columns=["pref", "city", "geometry"]).to_crs(4326)
g = gpd.sjoin(gpd.GeoDataFrame(o, geometry=gpd.points_from_xy(o.lon, o.lat), crs=4326), m, predicate="within")
for r in s[s.lat.isna()].itertuples():
    k = g[(g.pref == r.pref) & (g.city == r.addr.split("郡")[-1])]
    print("##", r.pref, r.addr, r.name, "|", "; ".join(f"{x.id} {x.name} {x.lat:.4f},{x.lon:.4f}" for x in k.head(12).itertuples()))
print("座標あり", s.lat.notna().sum(), "/", len(s))
s.to_csv(C / "stations2.csv", index=False)
