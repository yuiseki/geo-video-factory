"""割り方が決まりを守っているかの検査。飛び地なし、47 県、人口の合計。01 から 03 の後に実行する"""
import importlib

import networkx as nx
import pandas as pd

m = importlib.import_module("03_analyse")
g, plans = m.load(); e = pd.read_csv(m.C / "edges.csv")
n = g["name"].tolist()
for a, b in (("町田市", "横浜市青葉区"), ("福山市", "尾道市"), ("福島町", "今別町")):
    print(a, b, [(k.kind, k.km) for k in e.itertuples() if {n[k.a], n[k.b]} == {a, b}])
bad = 0
for q in plans:
    G = nx.Graph(); G.add_nodes_from(range(len(g))); D = q["D"]
    G.add_edges_from((a, b) for a, b in zip(e.a, e.b) if D[a] == D[b])
    bad += nx.number_connected_components(G) != 47 or len(set(D)) != 47
print("割り方", len(plans), "つながっていない物", bad)
near = {k: sum(1 for x in e.kind if x == k) for k in set(e.kind)}; print(near)
z = e[(e.kind == "land") & (e.km < .5)]; print("接する長さが 0.5 km より短い陸のつながり", len(z))
for q in plans:
    G = nx.Graph(); G.add_nodes_from(range(len(g))); D = q["D"]
    G.add_edges_from((a, b) for a, b in zip(e.a, e.b) if D[a] == D[b])
    c = sorted(nx.connected_components(G), key=len)
    if len(c) != 47:
        print("飛び地のある割り方", q["y"], q["obj"], q["tol"], len(c), [[n[i] for i in s][:3] for s in c[:2]])
