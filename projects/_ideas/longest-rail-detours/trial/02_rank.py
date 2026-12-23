"""01 の結果を並べる。重なる窓を除き、直線が海と湖の上を通る割合で分ける。

再現の手順: 01_measure.py の後に、同じ systemd-run の囲みで実行する。
  陸と湖の形: 国土地理院 地球地図日本 第 2.2 版の polbnda と inwatera (parquet のフォルダを引数で渡す)
出力: tmp/.cache/longest-rail-detours/rank.json と標準出力
"""
import json, pickle, sys
from pathlib import Path
import numpy as np, shapely
from pyproj import Geod
C = Path("tmp/.cache/longest-rail-detours"); G = Geod(ellps="GRS80")
GM = Path(sys.argv[1])
WATER = 0.30
geo = pickle.load(open(C/"lines.pkl", "rb"))
import pyarrow.parquet as pq
def tree(f):
    v = pq.read_table(GM/f, columns=["geometry"])["geometry"].to_pylist(); return shapely.STRtree(shapely.from_wkb(v))
land, lake = tree("polbnda.parquet"), tree("inwatera.parquet")
_m = {}
def water(a, b):
    k = (tuple(a), tuple(b))
    if k not in _m:
        p = np.array(G.npts(*a, *b, 200)); pt = shapely.points(p)
        on = np.zeros(200, bool); on[land.query(pt, predicate="intersects")[0]] = True
        wet = np.zeros(200, bool); wet[lake.query(pt, predicate="intersects")[0]] = True
        _m[k] = float((~on | wet).mean())
    return _m[k]
def near(co, ln, p):
    st = geo[co, ln][1]
    if not st: return "?"
    k = min(st, key=lambda n: G.inv(*p, *st[n])[2]); return f"{k}{G.inv(*p, *st[k])[2]/1000:+.1f}"
def nodes(co, ln, a, b):
    import networkx as nx
    g = geo[co, ln][0]; return nx.dijkstra_path(g, tuple(a), tuple(b), weight="w")

SW = ["会津若松", "遠軽", "出雲坂根", "立野", "十和田南"]
def through(co, ln, p):
    """分かれ目で折り返す道なら False"""
    g, st = geo[co, ln]; sw = [st[k] for k in SW if k in st]
    d = np.r_[0, np.cumsum([g[a][b]["w"] for a, b in zip(p, p[1:])])]
    x = np.array(p)
    for i in range(1, len(p)-1):
        if g.degree(p[i]) < 3: continue
        h = []
        for s0, s1 in ((max(0, d[i]-.2), d[i]), (d[i], min(d[-1], d[i]+.2))):
            q = [(np.interp(s, d, x[:, 0]), np.interp(s, d, x[:, 1])) for s in (s0, s1)]; h.append(G.inv(*q[0], *q[1])[0])
        t = abs((h[1]-h[0]+180) % 360-180)
        if t > 60 and not any(G.inv(*p[i], *s)[2] < 2000 for s in sw): return False
    return True
def ok(co, ln, st, a, b):
    if ln == "上越線": return False
    k = (co, ln, a, b)
    if k not in _t: _t[k] = through(co, ln, nodes(co, ln, st[a], st[b]))
    return _t[k]
_t = {}
out = {}
W = json.load(open(C/"windows.json"))
for L in (10, 20, 50):
    c = sorted((w for w in W if w[2] == L), key=lambda w: w[5]); used = {}; dry, wet = [], []
    for co, ln, _, a, q, D, u in c:
        if len(dry) >= 25: break
        p = nodes(co, ln, a, u); s = used.setdefault((co, ln), set())
        if ln == '上越線' or s & set(p[1:-1]) or not through(co, ln, p): continue
        s |= set(p)
        w = water(a, q); r = dict(co=co, line=ln, a=a, b=q, D=D, ratio=round(L/D, 2), diff=round(L-D, 2), water=round(w, 2), near=[near(co, ln, a), near(co, ln, q)])
        (wet if w >= WATER else dry).append(r)
    out[f"win{L}"] = dry; out[f"win{L}wet"] = wet
P = json.load(open(C/"pairs.json"))
for th in (1.5, 2, 3):
    c = sorted((p for p in P if p[4]/max(p[5], .01) >= th), key=lambda p: p[5]-p[4]); seen = set(); dry, wet = [], []
    for co, ln, a, b, L, D in c:
        if (co, ln) in seen: continue
        st = geo[co, ln][1]
        if not ok(co, ln, st, a, b): continue
        w = water(st[a], st[b]); (wet if w >= WATER else dry).append(dict(co=co, line=ln, near=[a, b], L=L, D=D, ratio=round(L/max(D,.01), 2), diff=round(L-D, 2), water=round(w, 2)))
        if w < WATER: seen.add((co, ln))
        elif sum(x["line"] == ln for x in wet) > 1: wet.pop()
        if len(dry) >= 20: break
    out[f"pair{th}"] = dry; out[f"pair{th}wet"] = wet
A = json.load(open(C/"adjacent.json"))
for key, f in (("adjdiff", lambda p: p[5]-p[4]), ("adjratio", lambda p: p[5]/p[4])):
    out[key] = [dict(co=p[0], line=p[1], near=p[2:4], L=p[4], D=p[5], ratio=round(p[4]/max(p[5], .01), 2), diff=round(p[4]-p[5], 2), water=round(water(geo[p[0], p[1]][1][p[2]], geo[p[0], p[1]][1][p[3]]), 2)) for p in [p for p in sorted(A, key=f)[:60] if ok(p[0], p[1], geo[p[0], p[1]][1], p[2], p[3])][:15]]
T = [t for t in json.load(open(C/"lines.json")) if t["far"] and t["far"][2] >= 20]
for key, f in (("lineratio", lambda t: -t["far"][2]/max(t["far"][3], .01)), ("linediff", lambda t: t["far"][3]-t["far"][2])):
    out[key] = [dict(co=t["co"], line=t["line"], near=t["far"][:2], L=t["far"][2], D=t["far"][3], ratio=round(t["far"][2]/max(t["far"][3], .01), 2), diff=round(t["far"][2]-t["far"][3], 2), parts=t["parts"],
                 water=round(water(geo[t["co"], t["line"]][1][t["far"][0]], geo[t["co"], t["line"]][1][t["far"][1]]), 2)) for t in [t for t in sorted(T, key=f)[:40] if ok(t['co'], t['line'], geo[t['co'], t['line']][1], *t['far'][:2])][:15]]
json.dump(out, open(C/"rank.json", "w"), ensure_ascii=False, indent=0)
for k, v in out.items():
    print("##", k)
    for i, r in enumerate(v[:20], 1): print(i, r["co"][:8], r["line"], "〜".join(r["near"]), "L", r.get("L", k[3:5]), "D", r["D"], "x", r["ratio"], "+", r["diff"], "水", r["water"], r.get("parts", ""))
