"""道の駅がどこに建つかを、同じ道の無作為の場所と比べる。
前もって (データ置き場で):
  osmium export roads.osm.pbf -f geojsonseq --geometry-types=linestring  → data/roads.geojsonseq
  osmium tags-filter japan.osm.pbf n/railway=station,halt → osmium export → data/rail.geojsonseq
手順: リポジトリの根で (HF_DATA に手元のデータセットの置き場を入れる)
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- python3 <このファイル>
使う物: data/stations2.csv、OSM の道と駅と海岸線、国土数値情報 A16-20 (人口集中地区 2020 年)、G04-d (250 m マスの平均標高)、2020 年国勢調査の 500 m メッシュ
比べる相手: 国道 (OSM の trunk) と都道府県道 (primary、secondary) の線の上に、長さに比例して置いた 20,000 点。種は 20261224。
  上下が別の線の道 (oneway) は長さを半分に数える。道の駅のいちばん近い道の種類の割合に、重みを合わせた組も作る。
海が見えるか: 250 m マスの平均標高だけで見通しを計算する。目の高さは 1.5 m。建物、木、細かい崖は入らないので、目安でしかない。
出力: data/places.parquet、data/rand.parquet、画面に表
"""
import glob, json, math, os
from pathlib import Path
import numpy as np, pandas as pd, geopandas as gpd, shapely
from scipy.spatial import cKDTree
C = Path("tmp/.cache/roadside-stations/data"); T = Path("tmp/.cache"); HF = Path(os.environ["HF_DATA"])
R = 6371.0088
def xyz(lon, lat):
    a, b = np.radians(lon), np.radians(lat)
    return np.c_[np.cos(b) * np.cos(a), np.cos(b) * np.sin(a), np.sin(b)] * R
def near(tree, lon, lat, k=1):
    d, i = tree.query(xyz(np.asarray(lon), np.asarray(lat)), k=k)
    return 2 * R * np.arcsin(np.clip(d / 2 / R, 0, 1)), i
s = pd.read_csv(C / "stations2.csv"); s = s[s.lat.notna()].reset_index(drop=True)
print("座標のある駅", len(s))
# 道: 頂点の列を作り、長さに比例して点を置く
rng = np.random.default_rng(20261224)
seg, cls = [], []
KIND = {"trunk": 0, "primary": 1, "secondary": 2}
for line in open(C / "roads.geojsonseq"):
    d = json.loads(line); h = d["properties"].get("highway")
    if h not in KIND: continue
    c = np.asarray(d["geometry"]["coordinates"], dtype="f4")
    if len(c) < 2: continue
    w = .5 if d["properties"].get("oneway") == "yes" else 1
    seg.append(np.c_[c[:-1], c[1:], np.full(len(c) - 1, w, "f4")]); cls.append(np.full(len(c) - 1, KIND[h], "i1"))
S = np.concatenate(seg); K = np.concatenate(cls); del seg, cls
L = np.hypot((S[:, 2] - S[:, 0]) * np.cos(np.radians(S[:, 1])), S[:, 3] - S[:, 1]) * 111.195 * S[:, 4]
print("道の長さ km", {k: round(float(L[K == v].sum())) for k, v in KIND.items()})
cum = np.cumsum(L.astype("f8")); j = np.searchsorted(cum, rng.random(20000) * cum[-1]); t = rng.random(20000)
r = pd.DataFrame({"lon": S[j, 0] + (S[j, 2] - S[j, 0]) * t, "lat": S[j, 1] + (S[j, 3] - S[j, 1]) * t, "road": K[j]})
# 駅のいちばん近い道の種類 (道の線分の中点と端から 40 m おき程度の近似で十分なので、線分を 50 m に割った点を使う)
n = np.maximum(1, np.ceil(L / S[:, 4] / .05).astype(int)); idx = np.repeat(np.arange(len(S)), n)
o = np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n); f = ((o + .5) / n[idx]).astype("f4")
P = xyz(S[idx, 0] + (S[idx, 2] - S[idx, 0]) * f, S[idx, 1] + (S[idx, 3] - S[idx, 1]) * f).astype("f4")
KP = K[idx]; del idx, o, f
for k, v in KIND.items():
    tr = cKDTree(P[KP == v]); s["d_" + k], _ = near(tr, s.lon, s.lat); del tr
del P, KP, S, L, K, cum
dm = s[["d_trunk", "d_primary", "d_secondary"]].to_numpy()
s["road"] = dm.argmin(1)
# 国道が 150 m 以内にあれば国道ぞいとする
print("国道 (OSM の trunk) が 100, 150, 200, 300 m 以内:", [round(float((s.d_trunk < x / 1000).mean()), 3) for x in (100, 150, 200, 300)])
s["road"] = np.where(s.d_trunk < .15, 0, s.road)
share = s.road.value_counts(normalize=True)
r["w"] = r.road.map(share / r.road.value_counts(normalize=True))
def rail():
    a = [json.loads(l) for l in open(C / "rail.geojsonseq")]
    a = [d for d in a if d["properties"].get("name") not in ("端出場", "打除", "青函トンネル記念館", "体験坑道")]  # 園内と観光の乗り物を除く
    a = [d for d in a if d["geometry"]["type"] == "Point" and d["properties"].get("station") not in ("miniature", "amusement") and not d["properties"].get("usage") == "tourism"]
    return np.array([d["geometry"]["coordinates"] for d in a]), [d["properties"].get("name") for d in a]
rx, rn = rail(); trail = cKDTree(xyz(rx[:, 0], rx[:, 1]))
co = []
for line in open(T / "coastline-walk/coast.geojsonseq"):
    g = json.loads(line.strip("\x1e\n"))["geometry"]; co += [np.asarray(q, "f4") for q in ([g["coordinates"]] if g["type"] == "LineString" else [])]
co = np.concatenate(co); tco = cKDTree(xyz(co[:, 0], co[:, 1]).astype("f4")); print("海岸線の点", len(co))
did = pd.concat([gpd.read_file(f)[["geometry"]] for f in sorted(glob.glob(str(T / "capital-not-largest/did/*.geojson")))]).set_crs(4326, allow_override=True)
did = did.to_crs(3857).geometry.values
dt = shapely.STRtree(did)
mesh = pd.read_parquet(T / "highest-towns/mesh.parquet", columns=["p", "lat", "lon"])
tm = cKDTree(xyz(mesh.lon, mesh.lat)); mp = mesh.p.to_numpy()
el = pd.read_parquet(T / "highest-towns/slope.parquet", columns=["k", "e"]); k = el.k.to_numpy().astype("i8")
# 250 m マス (10 桁) の番号を行と列に直す
a, b, c, d, e, f2, g1, h1 = k // 10**8, k // 10**6 % 100, k // 10**5 % 10, k // 10**4 % 10, k // 1000 % 10, k // 100 % 10, k // 10 % 10, k % 10
row = a * 320 + c * 40 + e * 4 + ((g1 - 1) // 2) * 2 + (h1 - 1) // 2
col = b * 320 + d * 40 + f2 * 4 + ((g1 - 1) % 2) * 2 + (h1 - 1) % 2
r0, c0 = row.min() - 60, col.min() - 60; G = np.full((row.max() - r0 + 61, col.max() - c0 + 61), np.nan, "f4"); G[row - r0, col - c0] = np.maximum(el.e.to_numpy(), 0)
def rc(lon, lat): return lat * 1.5 * 320 - r0, (lon - 100) * 320 - c0
def elev(lon, lat):
    y, x = rc(np.asarray(lon), np.asarray(lat)); return G[y.astype(int).clip(0, G.shape[0] - 1), x.astype(int).clip(0, G.shape[1] - 1)]
def sea(lon, lat, reach, eye=1.5):
    """36 方位に 100 m おきに進む。海のマス (値なし、または海岸線の外) に届き、間の地面に隠れなければ見える"""
    e0 = elev(lon, lat); e0 = 0 if np.isnan(e0) else float(e0); H = e0 + eye
    x = np.arange(.25, reach + .01, .1); az = np.radians(np.arange(0, 360, 10))[:, None]
    la = lat + x * np.cos(az) / 111.195; lo = lon + x * np.sin(az) / (111.195 * math.cos(math.radians(lat)))
    z = elev(lo, la); water = np.isnan(z); drop = (x * 1000) ** 2 / (2 * 6371000) * .87
    ang = (np.where(water, 0, z) - drop - H) / (x * 1000)
    hide = np.maximum.accumulate(np.where(water, -9, ang), 1)
    vis = water & (ang >= hide)
    # 湖や陸の欠けを海と間違えないよう、3 点 (300 m) 続く水と、海岸線の近さ (道端の点から reach 以内) を求める
    run = vis[:, :-2] & vis[:, 1:-1] & vis[:, 2:]
    return bool(run.any())
def add(q):
    q["rail"], i = near(trail, q.lon, q.lat); q["rail_name"] = [rn[z] for z in i]
    q["coast"], _ = near(tco, q.lon, q.lat)
    pt = gpd.GeoSeries(gpd.points_from_xy(q.lon, q.lat), crs=4326).to_crs(3857).values
    i, dist = dt.query_nearest(np.asarray(pt), return_distance=True, all_matches=False); dd = np.empty(len(q)); dd[i[0]] = dist
    q["did"] = dd / 1000 * np.cos(np.radians(q.lat))
    q["elev"] = elev(q.lon, q.lat)
    b5 = tm.query_ball_point(xyz(q.lon, q.lat), 5); q["pop5"] = [mp[z].sum() for z in b5]
    for reach in (3, 5, 10): q[f"sea{reach}"] = [c <= reach and sea(x, y, reach) for x, y, c in zip(q.lon, q.lat, q.coast)]
    return q
s = add(s); r = add(r)
ts = cKDTree(xyz(s.lon, s.lat)); dd, ii = near(ts, s.lon, s.lat, 2); s["next"] = dd[:, 1]; s["next_name"] = s.name.to_numpy()[ii[:, 1]]; s["next_pref"] = s.pref.to_numpy()[ii[:, 1]]
r["to_michi"], _ = near(ts, r.lon, r.lat)
s.to_parquet(C / "places.parquet"); r.to_parquet(C / "rand.parquet")
def wq(v, w, q):
    o = np.argsort(v); v, w = np.asarray(v)[o], np.asarray(w)[o]; c = np.cumsum(w); return float(v[np.searchsorted(c, q * c[-1])])
print("種類の割合", share.round(3).to_dict())
one = np.ones(len(r))
for c in ("rail", "coast", "did", "elev", "pop5"):
    v = r[c].fillna(0)
    print(c, "駅 中央値", round(s[c].median(), 2), "| 無作為", round(wq(v, one, .5), 2), "| 種類を合わせた無作為", round(wq(v, r.w, .5), 2), "| 四分位 駅", s[c].quantile([.25, .75]).round(2).tolist(), "無作為(合)", round(wq(v, r.w, .25), 2), round(wq(v, r.w, .75), 2))
def sh(name, fs, fr): print(name, "駅", round(float(fs.mean()) * 100, 1), "% | 無作為", round(float(fr.mean()) * 100, 1), "| 合", round(float(np.average(fr, weights=r.w)) * 100, 1))
for k in (3, 5, 10): sh(f"海が見える {k}km", s[f"sea{k}"], r[f"sea{k}"])
sh("海から 1 km 以内", s.coast < 1, r.coast < 1); sh("海から 500 m 以内", s.coast < .5, r.coast < .5)
sh("人口集中地区の中", s.did == 0, r.did == 0); sh("人口集中地区から 10 km 超", s.did > 10, r.did > 10)
sh("標高 300 m 以上", s.elev >= 300, r.elev >= 300); sh("標高 500 m 以上", s.elev >= 500, r.elev >= 500); sh("鉄道の駅から 500 m 以内", s.rail < .5, r.rail < .5)
sh("5 km 以内の人口 1,000 人未満", s.pop5 < 1000, r.pop5 < 1000); sh("5 km 以内の人口 10 万人以上", s.pop5 >= 1e5, r.pop5 >= 1e5)
q = s.next; print("隣まで 中央値", round(q.median(), 2), "四分位", q.quantile([.1, .25, .75, .9]).round(1).tolist(), "無作為の道から道の駅まで 中央値", round(r.to_michi.median(), 1), "10,20,30 km 以内", [round(float((r.to_michi < z).mean()), 3) for z in (10, 20, 30)])
print(s.sort_values("next")[["pref", "name", "next", "next_name"]].head(14).to_string()); print(s.sort_values("next")[["pref", "name", "next", "next_name"]].tail(12).to_string())
print("本土の外 (沖縄など) を含む。北海道を除く中央値", round(s[s.pref != "北海道"].next.median(), 2), "北海道", round(s[s.pref == "北海道"].next.median(), 2))
print("標高の高い順\n", s.sort_values("elev")[["pref", "name", "elev"]].tail(8).to_string()); print("DID から遠い順\n", s.sort_values("did")[["pref", "name", "did"]].tail(8).to_string())
print("鉄道の駅に近い\n", s.sort_values("rail")[["pref", "name", "rail", "rail_name"]].head(45).to_string())
tk = near(cKDTree(xyz(np.array([139.7528]), np.array([35.6852]))), s.lon, s.lat)[0]; s["tokyo"] = tk; print("皇居から近い\n", s.sort_values("tokyo")[["pref", "name", "tokyo"]].head(8).to_string())
print("国道から離れた駅の数 (>150 m, >1 km)", int((s.d_trunk > .15).sum()), int((s.d_trunk > 1).sum()))
