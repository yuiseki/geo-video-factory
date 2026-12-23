"""上位の候補を、駅から駅までの線で測り直す (物差し A の 500 m、1 km、2 km)。

手順: 02_sections.py のあと、リポジトリの根で (systemd-run で囲む) MESH=<T001142.parquet> python3 04_key_lines.py
区間の端は、国と会社の資料にある単線の区間 (駅の名前)。線の形は N02-25。
"""
import os, json
from pathlib import Path
import duckdb, numpy as np, pandas as pd, shapely
from scipy.spatial import cKDTree
C = "tmp/.cache/busiest-single-track/"; R = 6378137.0; OUT = Path(__file__).resolve().parents[1] / "research"
S = pd.read_parquet(C + "samples2.parquet")
st = {}
for f in json.load(open(C + "n02/N02-25_Station.geojson"))["features"]:
    p = f["properties"]; c = np.mean(np.array(f["geometry"]["coordinates"])[:, :2], 0); st[(p["N02_005"], p["N02_004"])] = c
KEY = [("南武線", "東日本旅客鉄道", "尻手", "八丁畷"), ("南武線", "東日本旅客鉄道", "尻手", "川崎新町"), ("豊島線", "西武鉄道", "練馬", "豊島園"), ("大師線", "東武鉄道", "西新井", "大師前"),
       ("金町線", "京成電鉄", "柴又", "京成金町"), ("金町線", "京成電鉄", "京成高砂", "京成金町"), ("松戸線", "京成電鉄", "新津田沼", "京成津田沼"), ("国分寺線", "西武鉄道", "国分寺", "恋ヶ窪"), ("国分寺線", "西武鉄道", "国分寺", "東村山"), ("多摩湖線", "西武鉄道", "国分寺", "萩山"),
       ("新宿線", "西武鉄道", "南大塚", "本川越"), ("甲陽線", "阪急電鉄", "夙川", "甲陽園"), ("川越線", "東日本旅客鉄道", "日進", "川越"), ("流山線", "流鉄", "馬橋", "流山"), ("武庫川線", "阪神電気鉄道", "武庫川", "武庫川団地前"),
       ("多摩川線", "西武鉄道", "武蔵境", "是政"), ("阪和線", "西日本旅客鉄道", "鳳", "東羽衣"), ("嵐山線", "阪急電鉄", "桂", "嵐山"), ("札沼線", "北海道旅客鉄道", "桑園", "八軒"), ("宇野線", "西日本旅客鉄道", "岡山", "大元"), ("山陽線", "西日本旅客鉄道", "兵庫", "和田岬"), ("貝塚線", "西日本鉄道", "貝塚", "西鉄新宮"), ("関西線", "東海旅客鉄道", "名古屋", "八田"), ("築港線", "名古屋鉄道", "大江", "東名古屋港"), ("相模線", "東日本旅客鉄道", "茅ヶ崎", "橋本"), ("江ノ島電鉄線", "江ノ島電鉄", "藤沢", "鎌倉")]
d = duckdb.sql(f"select KEY_CODE k, max(try_cast(T001142001 as int)) p from '{os.environ['MESH']}' where coalesce(HTKSYORI,'0')<>'2' group by 1 having p>0").df()
k = d.k.str; q = k[8].astype(int) - 1; r = k[9].astype(int) - 1
la = k[:2].astype(int) / 1.5 + k[4].astype(int) / 12 + k[6].astype(int) / 120 + (q // 2) / 240 + (r // 2) / 480 + 1 / 960
lo = k[2:4].astype(int) + 100 + k[5].astype(int) / 8 + k[7].astype(int) / 80 + (q % 2) / 160 + (r % 2) / 320 + 1 / 640
m = lambda x, y: np.c_[np.radians(x) * R, R * np.log(np.tan(np.pi / 4 + np.radians(y) / 2))]
mesh = cKDTree(m(lo.values, la.values)); pop = d.p.values
rows = []
for line, op, a, b in KEY:
    G = S[(S.line == line) & (S.op == op)].reset_index(drop=True); xy = np.c_[G.x, G.y]
    pa, pb = (m(*[np.array([v]) for v in st[(z, op)]]) for z in (a, b))
    # 100 m おきの点を 160 m 以内でつなぎ、駅から駅までの最短の道を取る
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import dijkstra
    s = G.s.mean(); t = cKDTree(xy); pr = t.query_pairs(260 / s, output_type="ndarray"); w = np.linalg.norm(xy[pr[:, 0]] - xy[pr[:, 1]], axis=1) ** 1.2 + .01
    M = coo_matrix((w, (pr[:, 0], pr[:, 1])), shape=(len(G),) * 2); i, j = t.query(pa)[1][0], t.query(pb)[1][0]
    dist, pre = dijkstra(M, directed=False, indices=i, return_predecessors=True); path = [j]
    while path[-1] != i and pre[path[-1]] >= 0: path.append(pre[path[-1]])
    P = xy[path[::-1]]; P = np.r_[pa, P, pb]; ln = shapely.linestrings(P); row = dict(line=line, op=op, a=a, b=b, km=round(ln.length * s / 1000, 2))
    for rad in (500, 1000, 2000):
        buf = shapely.buffer(ln, rad / s, quad_segs=16); idx = np.array(mesh.query_ball_point(P.mean(0), ln.length + rad / s + 500)); inside = shapely.contains_xy(buf, mesh.data[idx, 0], mesh.data[idx, 1])
        row[f"pop{rad}"] = int(pop[idx][inside].sum()); row[f"den{rad}"] = round(row[f"pop{rad}"] / (buf.area * s * s / 1e6))
    G2 = G.iloc[path]; row["single_share"] = round(G2.single.mean(), 2); rows.append(row)
T = pd.DataFrame(rows).sort_values("den1000", ascending=False); T.to_csv(OUT / "key_lines.csv", index=False); print(T.to_string())
