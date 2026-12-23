"""いまの線路の、付け替え区間の長さとトンネルの割合を OpenStreetMap の線路網で測る。
systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- python3 <このファイル>
入力: rail.seq (01_overlay.py の手順)。両端の駅の座標は OSM と地図から。最短経路なので、側線の差で数十 m ずれる。
出力: research/reroute_osm.csv
"""
import csv, json, math
from pathlib import Path
import networkx as nx
HERE = Path(__file__).resolve().parents[1]
C = HERE.parents[2] / "tmp/.cache/railways-under-reservoirs"
P = {"佐久間 (佐久間駅から大嵐駅)": ((137.81015, 35.09209), (137.81867, 35.19093)), "草木 (神戸駅から沢入駅)": ((139.35639, 36.5375), (139.39623, 36.58037)),
     "八田原 (河佐駅から備後三川駅)": ((133.16708, 34.58997), (133.11008, 34.63025)), "滝里 (野花南駅から島ノ下信号場)": ((142.26179, 43.4743), (142.35042, 43.37441)),
     "八ッ場 (岩島駅から長野原草津口駅)": ((138.75971, 36.56324), (138.64933, 36.54654)), "大川 (芦ノ牧温泉駅から湯野上温泉駅)": ((139.93231, 37.39564), (139.89517, 37.304)),
     "長島 (アプトいちしろ駅から接岨峡温泉駅)": ((138.1447, 35.16758), (138.18519, 35.17864)), "湯田 (ゆだ錦秋湖駅から大荒沢信号場)": ((140.83554, 39.29546), (140.86458, 39.29711))}


def km(a, b):
    return math.hypot((a[0] - b[0]) * 111.32 * math.cos(math.radians(a[1])), (a[1] - b[1]) * 111.0)


Gs = {k: nx.Graph() for k in P}
for l in open(C / "rail.seq", encoding="utf8"):
    if '"railway":"rail"' not in l and '"railway":"narrow_gauge"' not in l:
        continue
    f = json.loads(l.lstrip("\x1e")); p = f["properties"]; q = [tuple(c) for c in f["geometry"]["coordinates"]]
    if p.get("railway") not in ("rail", "narrow_gauge"):
        continue
    for k, (a, b) in P.items():
        if abs(q[0][0] - (a[0] + b[0]) / 2) < .15 and abs(q[0][1] - (a[1] + b[1]) / 2) < .12:
            for u, v in zip(q, q[1:]):
                Gs[k].add_edge(u, v, w=km(u, v), t=p.get("tunnel") == "yes", b=bool(p.get("bridge")))
rows = []
for k, (a, b) in P.items():
    g = Gs[k]; s, t = (min(g, key=lambda n: km(n, x)) for x in (a, b))
    try:
        r = nx.shortest_path(g, s, t, "w")
    except nx.NetworkXNoPath:
        print(k, "つながらない"); continue
    e = [g[u][v] for u, v in zip(r, r[1:])]; L = sum(x["w"] for x in e); T = sum(x["w"] for x in e if x["t"])
    rows.append(dict(section=k, km=round(L, 2), tunnel_km=round(T, 2), tunnel_pct=round(100 * T / L)))
    print(rows[-1])
with open(HERE / "research/reroute_osm.csv", "w", newline="", encoding="utf8") as f:
    w = csv.DictWriter(f, rows[0]); w.writeheader(); w.writerows(rows)
