"""20 km の窓の上位で、線路の弧の上の町村 (駅がある) と、直線の上の町村 (駅が無い) を 1920 年の市町村で並べる。

再現の手順: 02_rank.py の後に、systemd-run の囲みで実行する。引数: 1920 年の市町村の parquet (国土数値情報 行政区域を市町村ごとに溶かした物。
  作り方は projects/_ideas/river-stranded-borders/trial/00_n03_1920.py と同じ)、2020 年の国勢調査 500 m メッシュの parquet のフォルダ
選び方 (人口を見る前に決めた): 弧 = 窓の両端の 2 km を除いた線路の上に、いまの駅がある町村。
  直線 = 直線の両端 15% を除いた所が 1 km 以上通り、いまの駅 (どの路線でも) が無い町村。
2020 年の人口: 500 m メッシュを、中心が入る 1920 年の町村へ足す。
出力: tmp/.cache/longest-rail-detours/towns.json
"""
import json, pickle, sys
from pathlib import Path
import geopandas as gpd, networkx as nx, numpy as np, pandas as pd, shapely
from pyproj import Geod
C = Path("tmp/.cache/longest-rail-detours"); G = Geod(ellps="GRS80")
geo = pickle.load(open(C/"lines.pkl", "rb")); R = json.load(open(C/"rank.json"))
d = pd.read_parquet(sys.argv[1]); g = shapely.make_valid(shapely.from_wkb(d.wkb.values)); T = shapely.STRtree(g)
st = gpd.read_file("tmp/.cache/lost-rail-cities/n02/N02-25_GML/UTF-8/N02-25_Station.geojson"); sp = shapely.centroid(st.geometry.values)
hs = set(T.query(sp, predicate="intersects")[1].tolist())
out = []; done = set()
for w in R["win20"][:20]+R["win10"][:3]:
    k = (w["co"], w["line"])
    if "丸ノ内" in w["line"]: continue
    gr, S = geo[k]; p = nx.dijkstra_path(gr, min(gr, key=lambda v: abs(v[0]-w["a"][0])+abs(v[1]-w["a"][1])), min(gr, key=lambda v: abs(v[0]-w["b"][0])+abs(v[1]-w["b"][1])), weight="w")
    cu = np.r_[0, np.cumsum([gr[a][b]["w"] for a, b in zip(p, p[1:])])]; ix = {v: c for v, c in zip(p, cu)}
    arc = {}
    for n, v in S.items():
        if v in ix and 2 <= ix[v] <= cu[-1]-2:
            for i in T.query(shapely.Point(v), predicate="intersects"): arc.setdefault(int(i), []).append(n)
    c = shapely.LineString([w["a"]]+list(G.npts(*w["a"], *w["b"], 199))+[w["b"]]); mid = shapely.LineString(c.coords[30:171]); ch = []
    for i in T.query(mid, predicate="intersects"):
        km = shapely.intersection(mid, g[i]).length/mid.length*w["D"]*.7
        if km >= 1 and i not in hs: ch.append((int(i), round(km, 1)))
    out.append(dict(line=w["line"], near=w["near"], D=w["D"], arc=[(i, d.pref[i], d["name"][i], s) for i, s in arc.items()], chord=[(i, d.pref[i], d["name"][i], km) for i, km in ch]))
json.dump(out, open(C/"towns.json", "w"), ensure_ascii=False)
for o in out: print(o["line"], o["near"], o["D"]); print("  弧:", " ".join(f"{b}{c}({'/'.join(s)})" for a, b, c, s in o["arc"])); print("  直線:", " ".join(f"{b}{c}{k}km" for a, b, c, k in o["chord"]))
# 1920 年の人口は、国勢調査 第 33 表 (e-Stat 000007900880〜882) の画像を目で読んだ。直線の側に駅の無い村がある 6 路線だけ
P = {"大船渡線": ("岩手県東磐井郡", "摺沢村3117 松川村2450 長坂村2846", "磐清水村1684"),
     "中央線": ("長野県", "諏訪郡川岸村12548 上伊那郡川島村2820 上伊那郡伊那富村10479", "東筑摩郡筑摩地村2766"),
     "紀勢線": ("和歌山県", "海草郡椒村2121 有田郡宮原村2797 海草郡大崎村3391 有田郡箕島町10850 海草郡浜中村3740", "有田郡田殿村3500 海草郡加茂村3258"),
     "米坂線": ("山形県", "西置賜郡豊田村3916 東置賜郡犬川村2529 西置賜郡豊原村5600", "南置賜郡玉庭村3841"),
     "福知山線": ("兵庫県氷上郡", "柏原町4777 生郷村3245 久下村3740", "国領村2841"),
     "磐越西線": ("福島県", "耶麻郡山郷村1668 河沼郡登世島村882 河沼郡野沢町2742 河沼郡上野尻村926", "耶麻郡新郷村1887"),
     "久大線 (同じ郡で大きさが近い村)": ("大分県速見郡", "北由布村2502 南由布村2746", "藤原村2259 東山香村2873 東村3242 北杵築村3247 上村1963"),
     "大船渡線 (窓の外の千厩と、変わる前の道筋にあった薄衣)": ("岩手県東磐井郡", "千厩町3794", "薄衣村4062")}
import re
import pyarrow.parquet as pq
m = pq.read_table(Path(sys.argv[2])/"T001101.parquet", columns=["KEY_CODE", "T001101001"]).to_pandas(); k = m.KEY_CODE.astype(str)
n = lambda a, b: k.str[a:b].astype(int)
lat = n(0, 2)/1.5+n(4, 5)/12+n(6, 7)/120+((n(8, 9)-1)//2)/240+1/480; lon = n(2, 4)+100+n(5, 6)/8+n(7, 8)/80+((n(8, 9)-1) % 2)/160+1/320
v = pd.to_numeric(m.T001101001, errors="coerce").fillna(0).values; pts = shapely.points(lon, lat)
a, b = T.query(pts, predicate="intersects"); now = np.bincount(b, weights=v[a], minlength=len(d))
name = {f"{x}{y}": i for i, (x, y) in enumerate(zip(d.pref, d["name"]))}; res = []
for l, (pre, A, B) in P.items():
    o = dict(line=l)
    for key, t in (("arc", A), ("chord", B)):
        o[key] = []
        for z in t.split():
            q, w = re.match(r"(\D+)(\d+)", z).groups(); i = name.get(pre+q)
            if i is None: print("無い", pre+q); continue
            o[key].append((q, int(w), int(now[i]), round(now[i]/int(w), 2), i in hs))
    res.append(o); print(l)
    for key in ("arc", "chord"):
        r = o[key]; print("  ", key, r, "計", round(sum(x[2] for x in r)/sum(x[1] for x in r), 2), "中央値", np.median([x[3] for x in r]))
A = [x[3] for o in res[:6] for x in o["arc"]]; B = [x[3] for o in res[:6] for x in o["chord"]]
from scipy.stats import mannwhitneyu
print("6 路線 弧", len(A), np.median(A), "直線", len(B), np.median(B), mannwhitneyu(A, B))
for o in res[:6]:      # 直線の村ごとに、同じ路線の弧の上でいちばん大きさが近い町村を相手にする
    for x in o["chord"]:
        y = min(o["arc"], key=lambda y: abs(np.log(y[1]/x[1]))); print("組", o["line"], "直線", x, "弧", y)
json.dump(res, open(C/"pop.json", "w"), ensure_ascii=False)
