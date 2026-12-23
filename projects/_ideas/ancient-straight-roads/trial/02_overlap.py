"""駅家の点から、高速道路、国道、新幹線、在来線、江戸の街道、江戸の宿場までの距離を測り、偶然の分を引く。決め方は rules.md。

再現の手順 (01_stations.py のあと。S は rules のとおり systemd-run で囲む):
  osmium tags-filter <幹線道路だけにした OSM の抽出> w/highway=motorway w/highway=trunk n/highway=motorway_junction -o tmp/.cache/ancient-straight-roads/osm/r.osm.pbf
  osmium export その r.osm.pbf -f geojsonseq -x print_record_separator=false -o tmp/.cache/ancient-straight-roads/osm/r.geojsonl
  python3 projects/_ideas/ancient-straight-roads/trial/02_overlap.py <1 km メッシュ人口 T001100.parquet>
道路と線路: OpenStreetMap 2026-08-31 (ODbL)。江戸の街道と宿場: CODH の江戸主要街道、江戸宿場データセット (CC BY 4.0)。人口: 国勢調査 2020
出力: research/overlap.csv、research/distances.csv、tmp/.cache/ancient-straight-roads/lines.pkl (コミットしない)
"""
import json, sys, re, numpy as np, pandas as pd, geopandas as gpd, pickle
from scipy.spatial import cKDTree
C = "tmp/.cache/ancient-straight-roads/"; P = "projects/_ideas/ancient-straight-roads/"; ED = "tmp/.cache/tokaido-post-town-stations/codh/"
def xyz(lon, lat):
    lo, la = np.radians(np.asarray(lon, float)), np.radians(np.asarray(lat, float)); return np.c_[np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)] * 6371.0
def dens(c, step=0.1):
    c = np.asarray(c, float)[:, :2]; o = [c]
    d = np.hypot(np.diff(c[:, 0]) * 91, np.diff(c[:, 1]) * 111)
    for i in np.nonzero(d > step)[0]:
        n = int(d[i] / step) + 1; t = np.arange(1, n)[:, None] / n; o.append(c[i] * (1 - t) + c[i + 1] * t)
    return np.vstack(o)
G = {k: [] for k in ("高速道路", "高速の入口", "国道1〜58号", "新幹線", "在来線", "江戸の街道", "江戸の宿場")}
for l in open(C + "osm/r.geojsonl"):
    f = json.loads(l.lstrip("\x1e")); p = f["properties"]; g = f["geometry"]
    if g["type"] == "Point":
        if p.get("highway") == "motorway_junction" and not re.search("JCT|ジャンクション|PA|SA|本線", p.get("name", "")): G["高速の入口"].append(np.array([g["coordinates"]]))
    elif g["type"] == "LineString":
        if p.get("highway") == "motorway": G["高速道路"].append(dens(g["coordinates"]))
        elif p.get("highway") == "trunk" and any(r.strip().isdigit() and 1 <= int(r) <= 58 for r in p.get("ref", "").split(";")): G["国道1〜58号"].append(dens(g["coordinates"]))
for l in open("tmp/.cache/longest-straight-rails/rail.geojsonl"):
    f = json.loads(l.lstrip("\x1e")); p = f["properties"]; g = f["geometry"]
    if g["type"] != "LineString": continue
    if p.get("highspeed") == "yes" or "新幹線" in p.get("name", ""): G["新幹線"].append(dens(g["coordinates"]))
    elif p.get("railway") == "rail" and "旅客鉄道" in p.get("operator", ""): G["在来線"].append(dens(g["coordinates"]))
for g in gpd.read_file(ED + "gpkg/geopackage/edo-road-v4.gpkg").geometry: G["江戸の街道"].append(dens(g.coords))
E = gpd.read_file(ED + "post.geojson"); E = E[(E.geometry.x > 129.5) & (E.geometry.y < 41.0)]; G["江戸の宿場"] = [np.c_[E.geometry.x, E.geometry.y]]
TR = {k: cKDTree(xyz(*np.vstack(v).T)) for k, v in G.items()}
def dist(k, lon, lat): return TR[k].query(xyz(lon, lat))[0]
pickle.dump({k: np.vstack(v) for k, v in G.items() if k != "高速の入口"}, open(C + "lines.pkl", "wb"))

s = pd.read_csv(P + "research/stations.csv").drop_duplicates(["国", "駅", "大字"])
pop = pd.read_parquet(sys.argv[1]); key = [c for c in pop.columns if "KEY" in c.upper()][0]; val = sys.argv[2] if len(sys.argv) > 2 else "T001100001"
pop[val] = pd.to_numeric(pop[val], errors="coerce"); k = pop.loc[pop[val] > 0, key].astype(str); k = k[k.str.len() == 8]
a = k.str; mlat = a[0:2].astype(int) / 1.5 + a[4].astype(int) / 12 + a[6].astype(int) / 120 + 1 / 240; mlon = a[2:4].astype(int) + 100 + a[5].astype(int) / 8 + a[7].astype(int) / 80 + 1 / 160
M = np.c_[mlon, mlat]; MT = cKDTree(xyz(mlon, mlat)); print("人のいる 1 km のます", len(M))
def ctrl(lon, lat, rng):
    X = xyz(lon, lat); out = []
    for x in X:
        i = np.array(MT.query_ball_point(x, 15)); d = np.linalg.norm(MT.data[i] - x, axis=1); i = i[d >= 5]; out.append(rng.choice(i, 200, replace=len(i) < 200))
    return np.array(out)
def table(lon, lat, tag):
    rng = np.random.default_rng(1); ci = ctrl(lon, lat, rng); rows = []; n = len(lon); B = rng.integers(0, n, (1000, n))
    for g in TR:
        d = dist(g, lon, lat); dc = dist(g, M[ci.ravel(), 0], M[ci.ravel(), 1]).reshape(ci.shape); r = dict(組=tag, 相手=g, 数=n, 中央値km=round(np.median(d), 2), 基準の中央値km=round(np.median(dc), 2))
        for t in (1, 2, 3, 5):
            h = d <= t; hc = (dc <= t).mean(1); lift = h[B].mean(1) / hc[B].mean(1)
            r[f"{t}km以内%"] = round(100 * h.mean(), 1); r[f"{t}km基準%"] = round(100 * hc.mean(), 1); r[f"{t}km倍率"] = round(h.mean() / hc.mean(), 2)
            if t in (2, 3): r[f"{t}km幅"] = "{:.2f}-{:.2f}".format(*np.percentile(lift, [2.5, 97.5]))
        rows.append(r)
    return pd.DataFrame(rows)
if __name__ == "__main__":
    main = s[s.確かさ != "C"]; T = []
    for tag, d in [("A+B", main), ("A だけ", s[s.確かさ == "A"]), ("A+B+C", s), ("文献で照合した T,W,S の A+B", main[main.出どころ != "K"]), ("推定の幹線の上の A+B", main[main.道筋.notna()])] + [("A+B " + r, g) for r, g in main.groupby("道筋", sort=False) if len(g) >= 15]:
        T.append(table(d.経度.values, d.緯度.values, tag))
    ek = E[~E.id.isna()]; pe = xyz(ek.geometry.x, ek.geometry.y); T.append(table(ek.geometry.x.values, ek.geometry.y.values, "江戸の宿場 (比べる側)"))
    T = pd.concat(T); T.to_csv(P + "research/overlap.csv", index=False)
    pd.set_option("display.width", 250); pd.set_option("display.unicode.east_asian_width", True); print(T[["組", "相手", "数", "中央値km", "基準の中央値km", "1km以内%", "2km以内%", "2km基準%", "2km倍率", "2km幅", "3km以内%", "3km倍率", "3km幅", "5km以内%", "5km倍率"]].to_string())
    for g in TR: s[g + "km"] = dist(g, s.経度, s.緯度).round(2)
    s.to_csv(P + "research/distances.csv", index=False)
    # 同じ地域どうし: 古代の駅から 15 km 以内にある宿場だけ
    near = cKDTree(xyz(main.経度, main.緯度)).query(pe)[0] <= 15; q = ek[near]; d1 = dist("高速道路", main.経度, main.緯度); d2 = dist("高速道路", q.geometry.x, q.geometry.y)
    print("高速道路まで 駅家", len(d1), np.median(d1).round(2), (d1 <= 2).mean().round(3), "近くの宿場", len(q), np.median(d2).round(2), (d2 <= 2).mean().round(3))
