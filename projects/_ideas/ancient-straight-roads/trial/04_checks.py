"""(1) 江戸の街道から離れた駅の、偶然の分を引いた倍率 (2) 仮説 H1 の確認 (標高の代わりに、駅のまわりの人口) (3) 遠回りの倍率の揺れ (4) 推定の線に沿う、まっすぐな市町村の境
  python3 projects/_ideas/ancient-straight-roads/trial/04_checks.py <T001100.parquet> <jp-admin-2026-09 の municipalities.parquet>
(1) と (4) は 02、03 の結果を見たあとに足した。出力: research/borders.csv
"""
import sys, importlib.util, numpy as np, pandas as pd, geopandas as gpd, shapely
from scipy.spatial import cKDTree
P = "projects/_ideas/ancient-straight-roads/"
ARG = sys.argv[:]; sys.argv = sys.argv[:2]
sp = importlib.util.spec_from_file_location("o", P + "trial/02_overlap.py"); o = importlib.util.module_from_spec(sp); sp.loader.exec_module(o)
q = pd.read_csv(P + "research/distances.csv"); q = q[(q.確かさ != "C") & q.道筋.notna()]; pd.set_option("display.unicode.east_asian_width", True); pd.set_option("display.width", 200)
C = ["組", "相手", "数", "中央値km", "2km以内%", "2km基準%", "2km倍率", "2km幅", "3km倍率", "3km幅"]
for t in (3, 5):
    f = q[q.江戸の街道km > t]; r = o.table(f.経度.values, f.緯度.values, f"幹線の駅で江戸の街道から {t} km より遠い"); print(r[C].to_string())
f = q[q.江戸の街道km <= 3]; print(o.table(f.経度.values, f.緯度.values, "幹線の駅で江戸の街道から 3 km 以内")[C].to_string())
for n, f in (("文献で照合した駅だけ", q[(q.江戸の街道km > 3) & q.出どころ.isin(list("TWS"))]), ("調査者の知識で置いた駅だけ", q[(q.江戸の街道km > 3) & (q.出どころ == "K")])): print(n, len(f), {k: round((f[k + "km"] <= 2).mean() * 100, 1) for k in ("高速道路", "国道1〜58号", "在来線", "新幹線")})
pv = pd.to_numeric(o.pop.loc[o.k.index, o.val]).values
def people(lon, lat): return np.array([pv[o.MT.query_ball_point(x, 2.0)].sum() for x in o.xyz(lon, lat)])
E = o.E; main = q; pe = o.xyz(E.geometry.x, E.geometry.y); near = cKDTree(o.xyz(main.経度, main.緯度)).query(pe)[0] <= 15; e = E[near]; ic = np.vstack(o.G["高速の入口"]); ic = ic[cKDTree(o.xyz(main.経度, main.緯度)).query(o.xyz(*ic.T))[0] <= 15]
print("半径 2 km の人口の中央値: 駅家", np.median(people(main.経度, main.緯度)), "江戸の宿場", np.median(people(e.geometry.x, e.geometry.y)), "高速の入口", np.median(people(*ic.T)))
# (4)
M = gpd.read_parquet(ARG[2]); print(list(M.columns)); lines = []
s = pd.read_csv(P + "research/stations.csv"); s = s[s.道筋.notna() & (s.確かさ != "C")]
legs = [(r, a, b) for r, g in s.groupby("道筋", sort=False) for a, b in zip(g.sort_values("順").iloc[:-1].itertuples(), g.sort_values("順").iloc[1:].itertuples())]
G = shapely.STRtree(M.geometry.values); out = []
for r, a, b in legs:
    kx = np.cos(np.radians((a.緯度 + b.緯度) / 2)) * 111.32; T = lambda c: np.c_[(c[:, 0] - a.経度) * kx, (c[:, 1] - a.緯度) * 111.0]
    L = shapely.LineString([(a.経度, a.緯度), (b.経度, b.緯度)]); Z = shapely.LineString(T(np.array(L.coords))); ang = np.degrees(np.arctan2(*(np.array(Z.coords)[1] - np.array(Z.coords)[0])[::-1])); seen = set()
    for i in G.query(L.buffer(0.03)):
        c = shapely.intersection(M.geometry.values[i].boundary, L.buffer(0.03).envelope)
        for p in shapely.get_parts(shapely.line_merge(c)):
            if p.geom_type != "LineString": continue
            z = np.array(shapely.LineString(T(np.array(p.coords))).simplify(0.03).coords)
            for u, v in zip(z[:-1], z[1:]):
                n = np.hypot(*(v - u)); da = abs((np.degrees(np.arctan2(*(v - u)[::-1])) - ang + 90) % 180 - 90); m = (u + v) / 2
                if n >= 1.5 and da <= 20 and Z.distance(shapely.Point(m)) <= 3:
                    k = tuple(np.round(m, 1)); 
                    if k in seen: continue
                    seen.add(k); out.append((r, a.国 + a.駅, b.国 + b.駅, round(n, 2), round(da, 1), round(Z.distance(shapely.Point(m)), 2), round(m[0] / kx + a.経度, 5), round(m[1] / 111 + a.緯度, 5), M.iloc[i]["pref"] + str(M.iloc[i]["name"])))
B = pd.DataFrame(out, columns="道筋 始 終 長さkm 向きのずれ度 推定の線からkm 経度 緯度 市町村".split()).sort_values("長さkm", ascending=False); B.to_csv(P + "research/borders.csv", index=False); print(len(B)); print(B.head(45).to_string())
