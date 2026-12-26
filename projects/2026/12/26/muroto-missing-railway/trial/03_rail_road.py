"""いまの線路の橋とトンネルの割合、途切れた区間と代わりの経路の道のりを OSM から出す。"""
import json
import math
import heapq
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
C = ROOT / "tmp/.cache/muroto-missing-railway"


def km(a, b):
    k = math.cos(math.radians((a[1] + b[1]) / 2))
    return 111.2 * math.hypot((a[0] - b[0]) * k, a[1] - b[1])


ln = lambda c: sum(km(a, b) for a, b in zip(c, c[1:]))
SPEED = {"motorway": 80, "trunk": 50, "primary": 45, "secondary": 40, "tertiary": 35, "unclassified": 25, "residential": 20}
road, rail, other = defaultdict(list), defaultdict(list), []
for l in open(C / "osm/net.geojsonl"):
    f = json.loads(l)
    p, c = f["properties"], f["geometry"]["coordinates"]
    kind = p.get("highway")
    if kind:
        v = SPEED.get(kind.replace("_link", ""))
        if not v:
            continue
        for a, b in zip(c, c[1:]):
            a, b = tuple(a), tuple(b)
            d = km(a, b)
            road[a].append((b, d, d / v, p.get("ref", "")))
            road[b].append((a, d, d / v, p.get("ref", "")))
    elif p.get("railway") in ("rail", "light_rail"):
        n = p.get("name", "")
        for a, b in zip(c, c[1:]):
            a, b = tuple(a), tuple(b)
            s = "T" if p.get("tunnel") else "B" if p.get("bridge") else "S"
            d = km(a, b)
            rail[a].append((b, d, s, n))
            rail[b].append((a, d, s, n))
    else:
        other.append((p.get("railway"), p.get("name"), round(ln(c), 2), c[0], bool(p.get("tunnel")), bool(p.get("bridge"))))
st = json.load(open(ROOT / "tmp/.cache/lost-rail-cities/n02/N02-25_GML/UTF-8/N02-25_Station.geojson"))["features"]
S = {}
for f in st:
    p = f["properties"]
    if any(k in p["N02_003"] for k in ("牟岐", "阿佐", "ごめん", "土讃", "徳島", "高徳")):
        c = f["geometry"]["coordinates"]
        S.setdefault(p["N02_005"], tuple(c[len(c) // 2]))


COMP = {}


def comps(g):
    """つながっている線のまとまりごとに番号を振る (側線だけの切れ端を選ばないため)"""
    m, n = {}, 0
    for u in g:
        if u in m:
            continue
        n += 1
        q = [u]
        m[u] = n
        while q:
            x = q.pop()
            for e in g[x]:
                if e[0] not in m:
                    m[e[0]] = n
                    q.append(e[0])
    return m


def path(g, a, b, w):
    m = COMP.setdefault(id(g), None) or COMP.__setitem__(id(g), comps(g)) or COMP[id(g)]
    na, nb = {}, {}
    for q in g:
        for best, z in ((na, a), (nb, b)):
            d = km(q, z)
            if d < 0.5 and d < best.get(m[q], (9,))[0]:
                best[m[q]] = (d, q)
    k = min(set(na) & set(nb), key=lambda c: na[c][0] + nb[c][0])
    s, t = na[k][1], nb[k][1]
    D, P, h = {s: 0}, {}, [(0, s)]
    while h:
        d, u = heapq.heappop(h)
        if u == t:
            break
        if d > D[u]:
            continue
        for e in g[u]:
            nd = d + e[w]
            if nd < D.get(e[0], 1e9):
                D[e[0]] = nd
                P[e[0]] = (u, e)
                heapq.heappush(h, (nd, e[0]))
    out, u = [], t
    while u != s:
        u, e = P[u]
        out.append(e)
    return out[::-1], s


out = {}
print("== 線路 (OSM の中心線)")
for a, b in [("牟岐", "阿波海南"), ("海部", "甲浦"), ("後免", "安芸"), ("安芸", "奈半利"), ("後免", "奈半利"), ("徳島", "牟岐"), ("徳島", "阿波池田"), ("阿波池田", "高知"), ("後免", "高知")]:
    e, s = path(rail, S[a], S[b], 1)
    t = sum(x[1] for x in e)
    T = sum(x[1] for x in e if x[2] == "T")
    B = sum(x[1] for x in e if x[2] == "B")
    out[a + b] = [s] + [x[0] for x in e]
    print(a, b, f"{t:.1f} km トンネル {T:.1f} ({T/t:.0%}) 橋・高架 {B:.1f} ({B/t:.0%})")
print("== 道")
VIA = {"海岸 (室戸岬まわり、国道55号)": [(134.2870, 33.5060), (134.1770, 33.2500)], "山越え (国道493号)": [(134.2870, 33.5060)]}
for name, via in VIA.items():
    pts = [S["甲浦"]] + via + [S["奈半利"]]
    leg, line = [], []
    for u, v in zip(pts, pts[1:]):
        u, v = (min(road, key=lambda q: km(q, z)) if z in via else z for z in (u, v))
        r, s = path(road, u, v, 2)
        leg += r
        line += [s] + [x[0] for x in r]
        print("   ", round(sum(x[1] for x in r), 1), "km", round(sum(x[2] for x in r) * 60), "分")
    out[name[:2]] = line
    tot = defaultdict(float)
    for x in leg:
        tot[x[3]] += x[1]
    print(name, round(sum(x[1] for x in leg), 1), "km", round(sum(x[2] for x in leg) * 60), "分 (速さは仮)", {k: round(v, 1) for k, v in tot.items() if v > 2})
print("直線", round(km(S["甲浦"], S["奈半利"]), 1))
print("== 使われていない線路など、甲浦の南")
for o in other:
    if 133.95 < o[3][0] < 134.45 and 33.2 < o[3][1] < 33.62:
        print(o)
out["stations"] = {k: S[k] for k in ("甲浦", "奈半利", "海部", "後免", "安芸", "宍喰", "牟岐")}
json.dump(out, open(C / "lines.json", "w"))
