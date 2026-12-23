"""単線の点をつないで区間にし、1 km 以内の人口密度を測る。県ごとの単線の割合も出す。

手順: 01_tracks.py のあと、リポジトリの根で (systemd-run で囲む)
  MESH=<estat-census-mesh-250m-2020 の T001142.parquet> ADMIN=<jp-admin-2026-09 の municipalities.parquet> python3 02_sections.py
区間: 同じ会社の同じ路線で、単線の点どうしが 1.2 km 未満なら続きとみなす (駅の構内だけ 2 本の所をつなぐため)。
人口密度: 区間から 1 km (500 m、2 km も) 以内に中心が入る 250 m メッシュの人口を、線のまわりの面積で割る。海や川も面積に入る。
出力: research/sections.csv、research/prefectures.csv、tmp/.cache/busiest-single-track/samples2.parquet
"""
import os
from pathlib import Path
import duckdb, numpy as np, pandas as pd, shapely, geopandas as gpd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
C = "tmp/.cache/busiest-single-track/"; OUT = Path(__file__).resolve().parents[1] / "research"
R = 6378137.0
S = pd.read_parquet(C + "samples.parquet")
KIND = {"11": "JR", "12": "鉄道", "13": "鋼索", "14": "懸垂", "15": "跨座", "16": "案内", "21": "軌道", "22": "懸垂", "23": "跨座", "24": "案内", "25": "浮上"}
S["kind"] = S.k1.map(KIND).fillna("他"); S.loc[S.k2 == "1", "kind"] = "新幹線"
S = S[S.kind != "鋼索"].copy()
S["lon"] = np.degrees(S.x / R); S["lat"] = np.degrees(2 * np.arctan(np.exp(S.y / R)) - np.pi / 2)
S["single"] = (S.n == 1) & (S.wide == 0)
# 手で除く: 会社の資料で全線が複線以上なのに、地図の線の抜けで 1 本と出た所
ALL2 = ["東京地下鉄", "東京都", "横浜市", "大阪市高速電気軌道", "名古屋市", "福岡市", "京都市", "神戸市", "仙台市", "札幌市", "北九州高速鉄道", "広島電鉄", "東京モノレール", "横浜シーサイドライン", "阪堺電気軌道", "京阪電気鉄道"]
LINE2 = [("亀戸線", "東武鉄道"), ("世田谷線", "東急電鉄"), ("西武有楽町線", "西武鉄道"), ("今津線", "阪急電鉄"), ("京王線", "京王電鉄"), ("逗子線", "京浜急行電鉄"), ("東急新横浜線", "東急電鉄"), ("高野線汐見橋", ""), ("桜島線", "西日本旅客鉄道"), ("あおなみ線", "名古屋臨海高速鉄道"), ("青梅線短絡線", "")]
bad = S.op.isin(ALL2)
for l, o in LINE2: bad |= (S.line == l) & (S.op == o)
bad |= (S.line == "関西線") & (S.op == "西日本旅客鉄道") & (S.x < np.radians(135.62) * 6378137) & S.single  # 天王寺〜柏原は複線
bad |= (S.line == "高野線") & (S.op == "南海電気鉄道") & (S.y > 6378137 * np.log(np.tan(np.pi / 4 + np.radians(34.6) / 2)))
bad |= (S.line == "成田空港線") & (S.op == "京成電鉄") & (S.x < np.radians(140.2) * 6378137)
bad |= (S.line == "奈良線") & (S.op == "近畿日本鉄道")
print("手で除いた単線 km", round(S.len[bad & S.single].sum() / 1000, 1)); S.loc[bad, "single"] = False
# 単線の途中のすれ違いの駅 (2 本になる所が続けて 0.8 km 未満で、単線の点から 200 m 以内) は、会社の資料と同じく単線に数える
S["loop"] = False
for _, G in S.groupby(["line", "op", "kind"]):
    A, B = G[G.single], G[(~G.single) & (G.n > 0)]
    if len(A) == 0 or len(B) == 0: continue
    s = G.s.mean(); xy = np.c_[B.x, B.y]; pr = cKDTree(xy).query_pairs(170 / s, output_type="ndarray")
    n, lab = connected_components(coo_matrix((np.ones(len(pr)), (pr[:, 0], pr[:, 1])), shape=(len(B),) * 2), directed=False)
    near = cKDTree(np.c_[A.x, A.y]).query(xy)[0] * s < 200
    L = pd.Series(B.len.values).groupby(lab).sum(); ok = pd.Series(near).groupby(lab).any()
    S.loc[B.index[[L[c] < 800 and ok[c] for c in lab]], "loop"] = True
S["single0"] = S.single; S["single"] = S.single | S.loop
a = pd.read_parquet(os.environ["ADMIN"])
g = gpd.GeoDataFrame(a[["pref", "city", "name", "code5", "ward"]].reset_index(drop=True), geometry=shapely.from_wkb(a.geometry.values), crs=4326)
des = set(a[a.ward.notna() & (a.pref != "東京都")].city)
g = g[~((g.ward.isna()) & g.name.isin(des))]
p = gpd.GeoDataFrame(S[[]], geometry=gpd.points_from_xy(S.lon, S.lat), crs=4326)
j = gpd.sjoin(p, g, predicate="within", how="left"); j = j[~j.index.duplicated()]
S["pref"] = j.pref; S["muni"] = j.name.where(j.ward.isna() | (j.pref == "東京都"), j.city + j.name.str.replace(".*市", "", regex=True))
S.to_parquet(C + "samples2.parquet")

d = duckdb.sql(f"select KEY_CODE k, max(try_cast(T001142001 as int)) p from '{os.environ['MESH']}' where coalesce(HTKSYORI,'0')<>'2' group by 1 having p>0").df()
k = d.k.str; q = k[8].astype(int) - 1; r = k[9].astype(int) - 1
la = k[:2].astype(int) / 1.5 + k[4].astype(int) / 12 + k[6].astype(int) / 120 + (q // 2) / 240 + (r // 2) / 480 + 1 / 960
lo = k[2:4].astype(int) + 100 + k[5].astype(int) / 8 + k[7].astype(int) / 80 + (q % 2) / 160 + (r % 2) / 320 + 1 / 640
print("人口の合計", d.p.sum())
MX, MY = np.radians(lo.values) * R, R * np.log(np.tan(np.pi / 4 + np.radians(la.values) / 2)); mesh = cKDTree(np.c_[MX, MY]); pop = d.p.values

rows = []; sid = pd.Series(-1, index=S.index)
for (line, op, kind), G in S[S.single0].groupby(["line", "op", "kind"]):
    xy = np.c_[G.x, G.y]; s = G.s.mean(); pr = cKDTree(xy).query_pairs(1200 / s, output_type="ndarray")
    n, lab = connected_components(coo_matrix((np.ones(len(pr)), (pr[:, 0], pr[:, 1])), shape=(len(G),) * 2), directed=False)
    for c in range(n):
        H = G[lab == c]; L = H.len.sum() / 1000
        if L < .5: continue
        w = H.s.mean(); row = dict(line=line, op=op, kind=kind, km=round(L, 2))
        for rad in (500, 1000, 2000):
            buf = shapely.union_all(shapely.buffer(shapely.points(np.c_[H.x, H.y]), rad / w, quad_segs=6))
            idx = np.unique(np.concatenate([np.array(v, int) for v in mesh.query_ball_point(np.c_[H.x, H.y], rad / w)]))
            row[f"pop{rad}"] = int(pop[idx].sum()) if len(idx) else 0; row[f"den{rad}"] = round(row[f"pop{rad}"] / (buf.area * w * w / 1e6))
        row["pref"] = "/".join(H.pref.dropna().value_counts().index[:3]); row["muni"] = "/".join(H.muni.dropna().value_counts().index[:4])
        i, e = H.x.idxmin(), H.x.idxmax(); row["west"] = f"{H.lat[i]:.4f},{H.lon[i]:.4f}"; row["east"] = f"{H.lat[e]:.4f},{H.lon[e]:.4f}"
        row["near"] = round((H.how == "near").mean(), 2); row["sid"] = len(rows); sid[H.index] = len(rows); rows.append(row)
T = pd.DataFrame(rows).sort_values("den1000", ascending=False); T.to_csv(OUT / "sections.csv", index=False)
S["sid"] = sid; S.to_parquet(C + "samples2.parquet")
print("区間", len(T)); print(T.head(70).drop(columns=["pop500", "pop2000", "kind"]).to_string())
V = S[S.n > 0]
def share(X): return pd.Series(dict(km=X.len.sum() / 1000, single_km=X.len[X.single].sum() / 1000, single_pct=100 * X.len[X.single].sum() / X.len.sum()))
Z = V[V.kind != "新幹線"]
print("全部", share(V).round(1).to_dict(), "新幹線を除く", share(Z).round(1).to_dict(), "離れた複線かもしれない km", V.len[(V.wide == 1)].sum() / 1000)
P = Z.groupby("pref").apply(share, include_groups=False).round(1).sort_values("single_pct"); P.to_csv(OUT / "prefectures.csv"); print(P.to_string())
