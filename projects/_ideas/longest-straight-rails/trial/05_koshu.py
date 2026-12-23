"""甲州街道を 1 本の道としてたどり、中央線の直線と縦断を比べる。04 の profile の甲州街道は粗いので、こちらを使う。
  $PY projects/_ideas/longest-straight-rails/trial/05_koshu.py
新宿 (139.699, 35.689) から立川市の日野橋の手前 (139.413, 35.683) まで、name=甲州街道 の線の上の最短の道。切れ目は 1500 m まで直線でつなぐ (長さに 5 倍の重み)。
"""
import json, heapq, sys, runpy, collections
import numpy as np
sys.argv = ["04", "none"]
src = open("projects/_ideas/longest-straight-rails/trial/04_terrain.py").read().split('if sys.argv[1] == "profile"')[0]
exec(src)
E = collections.defaultdict(list); 
def km(a, b): return G.inv(*a, *b)[2]
ends = set()
for l in open(OUT / "koshu.geojsonl"):
    c = [tuple(p) for p in json.loads(l.strip("\x1e"))["geometry"]["coordinates"]]
    c = [p for p in c if 139.40 < p[0] < 139.71 and 35.6 < p[1] < 35.72]
    if len(c) < 2: continue
    for a, b in zip(c, c[1:]): w = km(a, b); E[a].append((b, w)); E[b].append((a, w))
    ends |= {c[0], c[-1]}
V = np.array(list(E)); K = [tuple(v) for v in V]
for p in ends:
    d = np.hypot((V[:, 0] - p[0]) * 90500, (V[:, 1] - p[1]) * 111000)
    for i in np.flatnonzero((d < 1500) & (d > 0))[::3]: E[p].append((K[i], d[i] * 5)); E[K[i]].append((p, d[i] * 5))
near = lambda q: K[int(np.argmin(np.hypot((V[:, 0] - q[0]) * .81, V[:, 1] - q[1])))]
s, t = near((139.699, 35.689)), near((139.413, 35.683)); D = {s: 0}; pv = {}; h = [(0, s)]
while h:
    d, u = heapq.heappop(h)
    if u == t: break
    if d > D[u]: continue
    for v, w in E[u]:
        if d + w < D.get(v, 1e18): D[v] = d + w; pv[v] = u; heapq.heappush(h, (d + w, v))
p = [t]
while p[-1] != s: p.append(pv[p[-1]])
prof(p, "甲州街道 (たどった道)"); json.dump(p, open(OUT / "koshu_path.json", "w"))
print([[round(v, 3) for v in q] for q in p[::max(1, len(p) // 14)]])
S = [x for x in json.load(open(OUT / "straights.json")) if x["W"] == 20 and x["pts"] and x["kind"] == "conv"]
prof(S[2]["pts"], "中央線の直線")
