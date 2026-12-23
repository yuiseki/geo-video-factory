"""国の一覧の 1 駅ずつに、OpenStreetMap (2026-08-31 の手元の抽出) の座標を付け、もれを測る。
前もって: osmium tags-filter で名前に「道の駅」を含む物と highway=rest_area,services を取り出し、geojsonseq にする。
手順: リポジトリの根で
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- python3 <このファイル> <jp-admin の municipalities.parquet>
名前の揺れをそろえて比べ、同じ都道府県の中だけで付ける。市町村が合う物を先に選ぶ。
出力: data/stations.csv (lat, lon, how, muni_osm)。座標は © OpenStreetMap contributors (ODbL)
"""
import difflib, json, re, sys, unicodedata
from pathlib import Path
import geopandas as gpd, pandas as pd
from shapely.geometry import shape
C = Path("tmp/.cache/roadside-stations/data")
def norm(s):
    s = unicodedata.normalize("NFKC", str(s)).lower()
    s = re.sub(r"[((].*?[))]", "", s)
    s = s.replace("道の駅", "").replace("ヶ", "ケ").replace("ヵ", "カ").replace("之", "の")
    return re.sub(r"[\s・「」『』“”\"'〜~\-ー&＆.,、。!!]", "", s)
rows = []
with open(C / "named.geojsonseq") as f:
    for line in f:
        d = json.loads(line.strip("\x1e\n")); p = d["properties"]
        names = [p[k] for k in ("name", "official_name", "alt_name", "name:ja", "old_name", "short_name") if p.get(k)]
        if not names: continue
        michi = any("道の駅" in n for n in names)
        rest = p.get("highway") in ("rest_area", "services")
        if not (michi or rest): continue
        # 信号、バス停、交差点の名前は場所として使わない
        if p.get("highway") in ("bus_stop", "traffic_signals", "crossing", "motorway_junction") or p.get("public_transport") or p.get("railway"): continue
        g = shape(d["geometry"]); c = g.centroid
        score = 3 * rest + 2 * any(n.startswith("道の駅") for n in names) + (g.geom_type != "Point") - 2 * ("highway" in p and not rest) - ("amenity" in p) * 1
        rows.append((d["id"], names, michi, rest, score, c.x, c.y))
o = pd.DataFrame(rows, columns=["id", "names", "michi", "rest", "score", "lon", "lat"])
g = gpd.GeoDataFrame(o, geometry=gpd.points_from_xy(o.lon, o.lat), crs=4326)
m = gpd.read_parquet(sys.argv[1], columns=["code5", "pref", "county", "city", "ward", "geometry"]).to_crs(4326)
g = gpd.sjoin(g, m, how="left", predicate="within").drop_duplicates("id")
print("OSM の候補", len(g), "名前に道の駅", int(g.michi.sum()))
S = pd.read_csv(C / "list.csv", dtype=str).fillna("")
out = []
for s in S.itertuples():
    q = norm(s.name); best = None
    town = re.sub(r"^.+?郡", "", s.addr) if "郡" in s.addr else s.addr
    for r in g[g.pref == s.pref].itertuples():
        same = isinstance(r.city, str) and bool(town) and (r.city in s.addr or town in r.city)
        for n in r.names:
            for part in re.split("[;;]", n):
                k = norm(part)
                if not k: continue
                if k == q: v = 100
                elif len(q) >= 2 and (q in k or (k in q and len(k) >= 2)): v = 70 * (min(len(k), len(q)) / max(len(k), len(q))) ** .3
                else:
                    v = 60 * difflib.SequenceMatcher(None, k, q).ratio()
                    if v < 36: continue
                if not r.michi: v -= 15
                v += 25 * same + r.score
                if best is None or v > best[0]: best = (v, r.id, part, r.lon, r.lat, r.city, same, k == q)
    ok = best and (best[7] or (best[6] and best[0] >= 65))
    out.append([*s[1:5], s.addr] + ([best[4], best[3], best[1], best[2], best[5], best[6], round(best[0])] if ok else [None] * 7))
    if not ok: print("無し", s.pref, s.addr, s.name, "| 近い候補", best and (best[2], best[5], round(best[0])))
d = pd.DataFrame(out, columns="pref name round ym addr lat lon osm osm_name osm_city same score".split())
print("座標あり", d.lat.notna().sum(), "/", len(d), "市町村も合う", int((d.same == True).sum()), "同じ物を 2 駅に付けた", int(d[d.osm.notna()].duplicated("osm", keep=False).sum()))
print(d[d.osm.notna() & d.duplicated("osm", keep=False)][["pref", "name", "osm_name"]].to_string())
print(d[(d.same == False)][["pref", "addr", "name", "osm_name", "osm_city", "score"]].to_string())
print("弱い一致\n", d[(d.score < 90)][["addr", "name", "osm_name", "osm_city", "score"]].to_string())
d.to_csv(C / "stations.csv", index=False)
