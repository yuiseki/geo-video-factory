"""新幹線の全駅と、街の中心 (市役所、在来線の駅、人の多い所) の距離を測る。

再現の手順
1. 国土数値情報から鉄道 (N02-25)、市町村役場 (P05-22) を取り、
   tmp/.cache/lost-rail-cities/n02/ と tmp/.cache/shinkansen-station-offset/p05/ に置く。
2. 環境変数 GEO_DATA に、公開済みのデータセットの親フォルダを入れる
   (estat-census-mesh-250m-2020、jp-admin-2026-09)。
3. リポジトリの根で python projects/_ideas/shinkansen-station-offset/trial/01_measure.py
駅と街の対応は stations.csv に手で書いた。答えは research/distances.csv。
"""
import json, os, zipfile
from pathlib import Path
import numpy as np, pandas as pd, geopandas as gpd, shapely
from pyproj import Geod
from scipy.spatial import cKDTree
from shapely.geometry import shape

HERE = Path(__file__).resolve().parent
CACHE = HERE.parents[3] / "tmp/.cache"
PUB = Path(os.environ["GEO_DATA"])
G = Geod(ellps="GRS80")
km = lambda a, b: G.inv(a[0], a[1], b[0], b[1])[2] / 1000

# 駅: ホームの線の中点
bullet, conv = {}, {}
for f in json.load(open(CACHE / "lost-rail-cities/n02/N02-25_GML/UTF-8/N02-25_Station.geojson"))["features"]:
    p = f["properties"]
    c = shape(f["geometry"]).interpolate(.5, normalized=True)
    (bullet if p["N02_002"] == "1" else conv).setdefault(p["N02_005"], []).append((c.x, c.y))
bullet = {k: tuple(np.mean(v, axis=0)) for k, v in bullet.items()}

adm = gpd.read_parquet(PUB / "jp-admin-2026-09/data/municipalities.parquet")
adm = adm[adm.ward.isna() & adm.geometry.notna()]

# 役場の本庁 (P05_002 = 1)。政令市は区役所と分けるため、名前が「◯◯市役所」の物
halls = []
for i in range(1, 48):
    z = zipfile.ZipFile(CACHE / f"shinkansen-station-offset/p05/P05-22_{i:02d}_GML.zip")
    n = [x for x in z.namelist() if x.endswith(".geojson")][0]
    for f in json.load(z.open(n))["features"]:
        p = f["properties"]
        halls.append((i, str(p["P05_002"]), p["P05_003"], *f["geometry"]["coordinates"]))
halls = pd.DataFrame(halls, columns=["pref", "kind", "name", "x", "y"])

mesh = pd.read_parquet(PUB / "estat-census-mesh-250m-2020/data/parquet/T001142.parquet")
popcol = [c for c in mesh.columns if c.endswith("001")][0]
mesh = mesh[["KEY_CODE", popcol]].astype(str)
k = mesh.KEY_CODE
d = lambda i: k.str[i].astype(int)
lat = (k.str[:2].astype(int) + d(4) / 8 + d(6) / 80) / 1.5
lon = 100 + k.str[2:4].astype(int) + d(5) / 8 + d(7) / 80
for pos, s in ((8, 1 / 2), (9, 1 / 4)):
    q = d(pos) - 1
    lat += (q // 2) * s / 120
    lon += (q % 2) * s / 80
mesh["y"], mesh["x"] = lat + 1 / 960, lon + 1 / 640
mesh["pop"] = pd.to_numeric(mesh[popcol], errors="coerce").fillna(0)
print("mesh total", mesh["pop"].sum())


def dense(poly):
    """街の境の中で、250m の升 1 つの最大と、半径 1km の合計が最大の升。周りの人も足す"""
    x0, y0, x1, y1 = poly.bounds
    m = mesh[mesh.x.between(x0 - .02, x1 + .02) & mesh.y.between(y0 - .02, y1 + .02)]
    xy = np.c_[m.x * 111.32 * np.cos(np.radians((y0 + y1) / 2)), m.y * 111.0]
    inside = shapely.contains_xy(poly, m.x.values, m.y.values)
    t, v = cKDTree(xy), m["pop"].values
    s = np.array([v[j].sum() if i else -1 for i, j in zip(inside, t.query_ball_point(xy, 1.0))])
    a, b = np.argmax(np.where(inside, v, -1)), np.argmax(s)
    return (m.x.iloc[a], m.y.iloc[a]), (m.x.iloc[b], m.y.iloc[b])


def pop_near(p, r=1.0):
    m = mesh[mesh.x.between(p[0] - .03, p[0] + .03) & mesh.y.between(p[1] - .03, p[1] + .03)]
    dd = G.inv(np.full(len(m), p[0]), np.full(len(m), p[1]), m.x.values, m.y.values)[2]
    return int(m["pop"].values[dd <= r * 1000].sum())


rows = []
allconv = [(n, q) for n, v in conv.items() for q in v]
for r in pd.read_csv(HERE / "stations.csv", dtype=str, keep_default_na=False).itertuples():
    p = bullet[r.station]
    out = dict(station=r.station, opened=int(r.opened), x=round(p[0], 5), y=round(p[1], 5))
    names = r.city_hall.split("|")
    cents = r.central.split("|") if r.central else []
    near = min(allconv, key=lambda q: km(p, q[1]))
    out["nearest_conv"], out["nearest_conv_km"] = near[0], round(km(p, near[1]), 2)
    for i in range(2):
        s = str(i + 1)
        if i >= len(names):
            continue
        town = adm[adm.city.eq(names[i]) | adm.name.eq(names[i])]
        town = town.assign(dd=[km(p, (a, b)) for a, b in zip(town.rep_lon.astype(float), town.rep_lat.astype(float))]).sort_values("dd").iloc[0]
        suffix = names[i] + ("役場" if names[i][-1] in "町村" else "役所")
        h = halls[halls.name.str.replace(" ", "").str.replace("\u3000", "").str.startswith(suffix) & halls.pref.eq(int(town.pref_code)) & halls.kind.eq("1")]
        out["town" + s] = names[i]
        if len(h):
            h = h.iloc[0]
            out.update({"hall" + s + "_km": round(km(p, (h.x, h.y)), 2), "hall" + s + "_name": h["name"], "hall" + s + "_x": h.x, "hall" + s + "_y": h.y})
        else:
            print("市役所が見つからない", r.station, names[i], halls[halls.name.str.contains(names[i][:-1]) & halls.kind.eq("1")].name.tolist()[:6])
        c1, c2 = dense(town.geometry)
        out.update({"cell" + s + "_km": round(km(p, c1), 2), "dense" + s + "_km": round(km(p, c2), 2), "dense" + s + "_x": c2[0], "dense" + s + "_y": c2[1],
                    "pop_dense" + s: pop_near(c2)})
        if i < len(cents):
            q = min(conv[cents[i]], key=lambda q: km(p, q))
            out.update({"cent" + s: cents[i], "cent" + s + "_km": round(km(p, q), 2), "cent" + s + "_x": q[0], "cent" + s + "_y": q[1]})
    out["pop1km"] = pop_near(p)
    out["note"] = r.note
    rows.append(out)
t = pd.DataFrame(rows)
for c in ("hall", "cent", "cell", "dense"):
    t[c + "_min"] = t[[c + "1_km", c + "2_km"]].min(axis=1)
    t[c + "_max"] = t[[c + "1_km", c + "2_km"]].max(axis=1)
t.to_csv(HERE.parent / "research/distances.csv", index=False)
