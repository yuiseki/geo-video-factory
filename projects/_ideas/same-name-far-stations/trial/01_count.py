"""同じ名前の駅の組を数える。

再現の手順 (リポジトリの根で):
  1. 国土数値情報 N02-25_GML.zip (CC BY 4.0) の UTF-8/N02-25_Station.geojson を
     tmp/.cache/lost-rail-cities/n02/ に展開しておく。
  2. 市区町村の境 tmp/.cache/lost-rail-cities/muni.parquet は
     projects/_ideas/lost-rail-cities/trial/01_no_station_now.py が作る。
  3. systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
       python3 projects/_ideas/same-name-far-stations/trial/01_count.py
出力: tmp/.cache/same-name-far-stations/stations.parquet (まとめたあとの駅)、
      research/same-names.csv (同じ名前の駅の一覧)、画面に集計。
"""
from pathlib import Path
from itertools import combinations
import re
import geopandas as gpd, numpy as np, pandas as pd
from pyproj import Geod
from shapely.ops import nearest_points

ROOT = Path(__file__).resolve().parents[4]
C = ROOT / "tmp/.cache/same-name-far-stations"
HERE = Path(__file__).resolve().parents[1]
GEOD = Geod(ellps="GRS80")
KEEP21 = re.compile("大阪市高速電気軌道|北大阪急行|けいはんな線|豊川線|京津線|石山坂本線|世田谷線")


def dist(a, b):
    return GEOD.inv(a[0], a[1], b[0], b[1])[2]


def load():
    s = gpd.read_file(ROOT / "tmp/.cache/lost-rail-cities/n02/N02-25_GML/UTF-8/N02-25_Station.geojson").to_crs(4326)
    s = s.rename(columns={"N02_001": "kind", "N02_003": "line", "N02_004": "op", "N02_005": "name"})
    s["name"] = s["name"].str.strip().str.replace("ヶ", "ケ")
    s["tram"] = (s.kind == "21") & ~(s.op + s.line).str.contains(KEEP21)
    m = s.geometry.interpolate(0.5, normalized=True)
    s["lon"], s["lat"] = m.x, m.y
    return s


def cluster(s, limit):
    """名前ごとに、線の間が limit m 以内のものを鎖のようにつなぐ"""
    out = np.zeros(len(s), int)
    s = s.reset_index(drop=True)
    n = 0
    for _, g in s.groupby("name", sort=False):
        idx = list(g.index); par = {i: i for i in idx}
        def f(i):
            while par[i] != i: i = par[i]
            return i
        for a, b in combinations(idx, 2):
            if f(a) == f(b): continue
            if abs(s.lat[a] - s.lat[b]) > .05 or abs(s.lon[a] - s.lon[b]) > .05: continue
            p, q = nearest_points(s.geometry[a], s.geometry[b])
            if dist((p.x, p.y), (q.x, q.y)) <= limit: par[f(a)] = f(b)
        lab = {}
        for i in idx:
            r = f(i)
            if r not in lab: lab[r] = n; n += 1
            out[i] = lab[r]
    s["cid"] = out
    j = lambda x: "/".join(sorted(set(x)))
    return s.groupby("cid").agg(name=("name", "first"), lon=("lon", "mean"), lat=("lat", "mean"),
                                ops=("op", j), lines=("line", j), tram=("tram", "all")).reset_index()


def pairs(st):
    r = []
    for name, g in st.groupby("name"):
        if len(g) < 2: continue
        for a, b in combinations(g.itertuples(), 2):
            r.append((name, a.cid, b.cid, dist((a.lon, a.lat), (b.lon, b.lat)) / 1000))
    return pd.DataFrame(r, columns=["name", "a", "b", "km"])


def summary(st, label):
    p = pairs(st); g = p.groupby("name").km.agg(["min", "max"])
    n = st.name.value_counts(); d = n[n > 1]
    print(f"{label}: 駅 {len(st)}、名前 {n.size}、同じ名前が 2 つ以上 {len(d)} (駅の数 {d.sum()})、"
          f"最大の離れ 10km 以上 {(g['max']>=10).sum()}、100km 以上 {(g['max']>=100).sum()}、どの 2 つも 10km 以上 {(g['min']>=10).sum()}")
    return p, d


if __name__ == "__main__":
    s = load()
    print("行", len(s), "路面電車の行", s.tram.sum())
    rail = s[~s.tram]
    for lim in (300, 500, 1200, 2000):
        summary(cluster(rail, lim), f"路面電車なし {lim}m")
    summary(cluster(s, 800), "路面電車あり 800m")
    st = cluster(rail, 800)
    m = gpd.read_parquet(ROOT / "tmp/.cache/lost-rail-cities/muni.parquet")[["code5", "pref", "county", "city", "name", "geometry"]].rename(columns={"name": "muni"})
    pt = gpd.GeoDataFrame(st, geometry=gpd.points_from_xy(st.lon, st.lat), crs=4326)
    j = gpd.sjoin(pt, m, predicate="within", how="left").drop_duplicates("cid").drop(columns="index_right")
    miss = j.muni.isna()
    if miss.any():
        k = gpd.sjoin_nearest(pt[miss.values].to_crs(3857), m.to_crs(3857)).drop_duplicates("cid").set_index("cid")
        for c in ("code5", "pref", "county", "city", "muni"): j.loc[miss, c] = j.loc[miss, "cid"].map(k[c])
        print("市の外に落ちて最寄りに入れた駅", list(j.loc[miss, "name"]))
    j.to_parquet(C / "stations.parquet")
    p, d = summary(st, "主な数え方 (路面電車なし 800m)")
    print("数の多い名前", d[d >= 4].to_dict()); print("組の大きさ", d.value_counts().to_dict())
    I = j.set_index("cid")
    for x, y in (("a", "a"), ("b", "b")):
        p["pref_" + x] = p[y].map(I.pref); p["muni_" + x] = p[y].map(I.muni); p["ops_" + x] = p[y].map(I.ops); p["lines_" + x] = p[y].map(I.lines)
    p.to_parquet(C / "pairs.parquet")
    pd.set_option("display.width", 250, "display.max_rows", 500, "display.max_colwidth", 40, "display.unicode.east_asian_width", True)
    cols = ["name", "km", "pref_a", "muni_a", "ops_a", "pref_b", "muni_b", "ops_b"]
    print("遠い組\n", p.nlargest(25, "km")[cols].to_string()); print("近い組\n", p.nsmallest(60, "km")[cols].to_string())
    sm = p[(p.pref_a == p.pref_b) & (p.muni_a == p.muni_b)]
    print("同じ市町村の中", sm.name.nunique(), "\n", sm.sort_values("km")[cols].to_string())
    so = p[[bool(set(a.split("/")) & set(b.split("/"))) for a, b in zip(p.ops_a, p.ops_b)]]
    print("同じ会社の中", so.name.nunique(), "\n", so.sort_values("km")[cols + ["lines_a", "lines_b"]].to_string())
    t = j[j.name.isin(d.index)].copy(); g = p.groupby("name").km.agg(["min", "max"]).round(1)
    t["駅の数"] = t.name.map(d); t["最も近い組km"] = t.name.map(g["min"]); t["最も遠い組km"] = t.name.map(g["max"])
    t = t.sort_values(["駅の数", "name", "lat"], ascending=[False, True, False])
    t[["name", "駅の数", "最も近い組km", "最も遠い組km", "pref", "muni", "ops", "lines", "lat", "lon"]].rename(columns={
        "name": "駅名", "pref": "都道府県", "muni": "市区町村", "ops": "会社", "lines": "路線", "lat": "緯度", "lon": "経度"}).round(5).to_csv(HERE / "research/same-names.csv", index=False)
