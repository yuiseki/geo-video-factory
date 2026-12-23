"""計画だけの輪と、なくなった輪を、いまの駅の位置を結んだ折れ線で測る。最大の輪の線のつながりも点検する。

再現の手順: 01 と 02 の後に、同じ囲みで実行する。出力: tmp/.cache/loop-railways/plans.json
計画の線は、答申、市の年史、市の発表に書かれた経由地を直線で結んだ物で、実際の計画の線の形ではない。
"""
import importlib.util, json
from pathlib import Path
import geopandas as gpd, networkx as nx, shapely
from shapely.geometry import LineString, Point, Polygon
sp = importlib.util.spec_from_file_location("m", Path(__file__).with_name("01_measure.py")); M = importlib.util.module_from_spec(sp); sp.loader.exec_module(M)
s = gpd.read_file(M.N02 / "N02-25_RailroadSection.geojson"); t = gpd.read_file(M.N02 / "N02-25_Station.geojson"); m = M.census()
P = lambda co, ln, n: [ge.interpolate(.5, normalized=True).coords[0] for a, b, c, ge in zip(t.N02_004, t.N02_003, t.N02_005, t.geometry) if a.startswith(co) and ln in b and c == n][0]
out = {}


def track(co, lns, a, b):
    d = s[(s.N02_004 == co) & s.N02_003.isin(lns)]; g = M.graph(d.geometry); f = lambda q: min(g.nodes, key=lambda v: M.gd(v, q))
    p = nx.shortest_path(g, f(a), f(b), weight="w"); return p, sum(g[u][v]["w"] for u, v in zip(p, p[1:])) / 1000


def put(k, ring, **x):
    q = Polygon(ring).buffer(0); pop, _ = M.people(m, q); L = M.G.geometry_length(LineString(list(ring) + [ring[0]])) / 1000
    out[k] = dict(ring=[list(c) for c in ring], km=round(L, 1), km2=round(M.G.geometry_area_perimeter(shapely.geometry.polygon.orient(q))[0] / 1e6, 1) if q.geom_type == "Polygon" else None, pop=round(pop), **x); print(k, {a: b for a, b in out[k].items() if a != "ring"})


print("神戸の線", sorted({(a, b) for a, b in zip(t.N02_004, t.N02_003) if a == "神戸市"}))
yl = [b for a, b in set(zip(t.N02_004, t.N02_003)) if a == "神戸市" and "海岸" not in b]
sannomiya, nagata = P("神戸市", "山手", "三宮"), P("神戸市", "山手", "新長田"); hana, nagata2 = P("神戸市", "海岸", "三宮・花時計前"), P("神戸市", "海岸", "新長田")
a, La = track("神戸市", yl, nagata, sannomiya); b, Lb = track("神戸市", [x for x in set(t[t.N02_004 == "神戸市"].N02_003) if "海岸" in x], hana, nagata2)
print("山手側", round(La, 2), "海岸側", round(Lb, 2), "三宮のすき間 m", round(M.gd(sannomiya, hana)), "新長田のすき間 m", round(M.gd(nagata, nagata2)))
put("神戸 市営地下鉄", a + b, split=len(a), gap_m=round(M.gd(sannomiya, hana)))
J = ("東日本旅客鉄道",); jr = lambda ln, n: P(J[0], ln, n)
yk = [jr("東海道", "鶴見"), P("東急", "東横", "日吉"), jr("横浜線", "中山"), P("相模鉄道", "本線", "二俣川"), jr("東海道", "東戸塚"), P("京浜急行", "本線", "上大岡"), jr("根岸", "根岸"), P("横浜高速", "みなと", "元町・中華街")]
put("横浜環状鉄道", yk, open_ends=True); print("  端の間 km", round(M.gd(yk[0], yk[-1]) / 1000, 1))
E8 = [P("東急", "東横", "田園調布"), P("東急", "大井町", "等々力"), P("東急", "田園都市", "二子玉川"), P("小田急", "小田原", "千歳船橋"), P("京王", "京王線", "八幡山"), jr("中央", "荻窪"), P("西武", "新宿", "井荻"), P("東武", "東上", "東武練馬"), P("東京都", "6号", "志村三丁目"), jr("東北", "赤羽"), P("東武", "伊勢崎", "西新井"), jr("常磐", "亀有"), P("京成", "本線", "青砥"), P("東京都", "10号", "一之江"), P("東京地下鉄", "東西", "葛西"), jr("京葉", "葛西臨海公園")]
put("エイトライナーとメトロセブン", E8, open_ends=True); print("  端の間 km", round(M.gd(E8[0], E8[-1]) / 1000, 1))
KY = [P("京都市", "烏丸", "北大路"), P("叡山電鉄", "", "一乗寺"), P("叡山電鉄", "", "元田中"), P("京都市", "東西", "東山"), P("京阪", "", "祇園四条"), P("京阪", "", "七条"), P("京阪", "", "東福寺"), P("京都市", "烏丸", "九条"), P("近畿日本", "京都", "東寺"), P("西日本", "東海道", "西大路"), P("西日本", "山陰", "円町"), P("京福", "北野", "北野白梅町")]
put("京都 LRT 大環状線", KY, official_km=22.2)
co = "岡山電気軌道"
g = M.graph(s[(s.N02_004 == co)].geometry); f = lambda q: min(g.nodes, key=lambda v: M.gd(v, q)); n = lambda x: f([ge.interpolate(.5, normalized=True).coords[0] for a, c, ge in zip(t.N02_004, t.N02_005, t.geometry) if a == co and c == x][0])
p = nx.shortest_path(g, n("西大寺町・岡山芸術創造劇場ハレノワ前"), n("大雲寺前"), weight="w"); put("岡山 ハレノワ線", p, new_km=0.6)
# 最大の輪の点検: 外の線を作る路線と、線が替わる所に駅があるか
F = json.load(open(M.C / "outer.geojson"))["features"]; big = [f for f in F if f["properties"]["tag"] == "在来線だけ"][0]; ring = shapely.geometry.shape(big["geometry"]).exterior
q = s[s.N02_002 != "1"]; q = q[q.intersects(ring.buffer(2e-5))]; tree = shapely.STRtree(q.geometry.values); st = shapely.STRtree(t.geometry.values)
seq = []; c = list(ring.coords)
for a, b in zip(c, c[1:]):
    mid = Point((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); i = tree.nearest(mid); ln = q.iloc[i].N02_004[:6] + " " + q.iloc[i].N02_003
    if not seq or seq[-1][0] != ln: seq.append([ln, a, 0.0])
    seq[-1][2] += M.gd(a, b) / 1000
sw = []
for l, a, k in seq:
    d = M.gd(a, t.geometry.values[st.nearest(Point(a))].interpolate(.5, normalized=True).coords[0]); sw.append((l, round(k), round(d)))
print("最大の輪", [x[:2] for x in sw if x[1] >= 1]); print("駅から 800 m より遠い替わり目", [x for x in sw if x[2] > 800 and x[1] >= 1])
json.dump(out, open(M.C / "plans.json", "w"), ensure_ascii=False)
