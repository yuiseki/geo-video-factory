"""名前は同じでも道筋が 2 本ある JR の線を、国土数値情報から機械的に探す (数え漏れを防ぐための点検)。

再現の手順 (リポジトリの根で実行する)
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- python3 <このファイル>
データ: 国土数値情報 鉄道 N02-25 (CC BY 4.0)。N02 は「東海道本線」を「東海道線」と書く。
やり方: 路線名ごとに線をつないで網にし、1 周 6 km 以上の輪と、端が 3 つ以上ある枝を出す。
出力: 画面
"""
import collections, json
import networkx as nx, pyproj
G = pyproj.Geod(ellps="GRS80"); B = "tmp/.cache/lost-rail-cities/n02/N02-25_GML/UTF-8/N02-25_"
g = {}; st = []
for f in json.load(open(B + "RailroadSection.geojson"))["features"]:
    p = f["properties"]
    if p["N02_002"] != "2": continue
    c = [tuple(round(v, 5) for v in a[:2]) for a in f["geometry"]["coordinates"]]
    q = g.setdefault(p["N02_003"], nx.Graph())
    for a, b in zip(c, c[1:]): q.add_edge(a, b, d=G.inv(*a, *b)[2])
for f in json.load(open(B + "Station.geojson"))["features"]:
    p = f["properties"]
    if p["N02_002"] == "2": st.append((p["N02_003"], p["N02_005"], tuple(round(v, 5) for v in f["geometry"]["coordinates"][0][:2])))
for n, q in sorted(g.items()):
    s = {c: a for l, a, c in st if l == n}
    for cy in nx.minimum_cycle_basis(q, weight="d") if q.number_of_nodes() < 1500 else nx.cycle_basis(q):
        L = sum(q[a][b]["d"] for a, b in zip(cy, cy[1:] + cy[:1])) if all(q.has_edge(a, b) for a, b in zip(cy, cy[1:] + cy[:1])) else 0
        if L == 0:
            L = q.subgraph(cy).size(weight="d")
        if L > 6000: print("輪", n, round(L / 1000, 1), "km", [s[c] for c in cy if c in s][:12])
    for k in nx.connected_components(q):
        e = [c for c in k if q.degree(c) == 1]
        if len(e) > 2: print("枝", n, [s.get(c) or min((G.inv(*c, *x)[2], y) for x, y in s.items())[1] for c in e])
