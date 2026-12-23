"""N02-25 の線路から、まっすぐな区間を測って順位にする。

手順 (リポジトリの根で実行。shapely、pyproj、numpy が要る):
  PY=tmp/.cache/lost-rail-cities/venv/bin/python
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- $PY projects/_ideas/longest-straight-rails/trial/01_measure.py

定義: 線路の一続きが、幅 2W の平行な帯に全部入るとき「まっすぐ」とする (帯の真ん中の線から片側 W m)。
帯は心射図法 (地球の上の最短の線が直線になる図法) の上で当てるので、地球の丸みの影響は入らない。
帯の幅は点を減らすと必ず狭くなるので、両端を動かす尺取り法で、見落とし無しに最長を出せる。
分かれ道では、いちばんまっすぐ続く線どうしをつなぐ。路線名が変わっても続ける。
"""
import json, sys, math, collections
import numpy as np, pyproj, shapely
SRC = "tmp/.cache/lost-rail-cities/n02/N02-25_GML/UTF-8/"
OUT = "tmp/.cache/longest-straight-rails/"
WS = [5, 10, 20, 40, 80]
GEOD = pyproj.Geod(ellps="GRS80")
R = 6371000.0

def load():
    d = json.load(open(SRC + "N02-25_RailroadSection.geojson"))
    out = {"conv": [], "shin": []}
    for f in d["features"]:
        p = f["properties"]; g = f["geometry"]
        parts = [g["coordinates"]] if g["type"] == "LineString" else g["coordinates"]
        # N02_002: 1 新幹線 2 JR在来線 3 公営 4 民営 5 第三セクター。N02_001: 11 普通JR 12 普通 ほか
        k = "shin" if p["N02_002"] == "1" else "conv"
        for c in parts:
            c = [(round(x, 5), round(y, 5)) for x, y, *_ in c]
            c = [c[0]] + [b for a, b in zip(c, c[1:]) if a != b]
            if len(c) > 1:
                out[k].append((c, p["N02_003"] + "/" + p["N02_004"], p["N02_001"]))
    return out

def az(a, b):
    k = math.cos(math.radians(a[1]))
    return math.atan2((b[0] - a[0]) * k, b[1] - a[1])

def far(c, rev):
    """端から 60 m 以上離れた点までの向き (外向き)"""
    c = c[::-1] if rev else c
    k = math.cos(math.radians(c[0][1])) * 111320
    for q in c[1:]:
        if math.hypot((q[0] - c[0][0]) * k, (q[1] - c[0][1]) * 111320) > 60:
            break
    return az(c[0], q)

def chains(secs):
    seen = {}
    es = []
    for c, n, t in secs:
        key = min(tuple(c), tuple(c[::-1]))
        if key in seen: continue
        seen[key] = 1; es.append((c, n, t))
    # 途中の頂点で分岐することもあるので、他の区間の端がある頂点で切る
    ends = {c[0] for c, _, _ in es} | {c[-1] for c, _, _ in es}
    cut = []
    for c, n, t in es:
        s = 0
        for i in range(1, len(c)):
            if i == len(c) - 1 or c[i] in ends:
                cut.append((c[s:i + 1], n, t)); s = i
    es = cut
    node = collections.defaultdict(list)
    for i, (c, _, _) in enumerate(es):
        node[c[0]].append((i, 0)); node[c[-1]].append((i, 1))
    nxt = {}
    for v, inc in node.items():
        cand = []
        for x in range(len(inc)):
            for y in range(x + 1, len(inc)):
                a, b = inc[x], inc[y]
                if a[0] == b[0]: continue
                da = far(es[a[0]][0], a[1]); db = far(es[b[0]][0], b[1])
                dev = abs((da - db + 2 * math.pi) % (2 * math.pi) - math.pi)
                same = es[a[0]][1] == es[b[0]][1]
                cand.append((dev - (0.02 if same else 0), a, b))
        used = set()
        for dev, a, b in sorted(cand):
            if a in used or b in used or dev > 0.7: continue
            used |= {a, b}; nxt[a] = b; nxt[b] = a
    done = set(); res = []
    def walk(i, enter):
        pts = []; names = []
        while i not in done:
            done.add(i); c, n, t = es[i]
            c = c if enter == 0 else c[::-1]
            if pts: c = c[1:]
            pts += c; names += [n] * len(c)
            ex = (i, 1 - enter)
            if ex not in nxt: break
            i, enter = nxt[ex]
        return pts, names
    for i in range(len(es)):
        for e in (0, 1):
            if (i, e) not in nxt and i not in done: res.append(walk(i, e))
    for i in range(len(es)):
        if i not in done: res.append(walk(i, 0))
    return [r for r in res if len(r[0]) > 1]

def densify(pts, names, step=50):
    P = [pts[0]]; N = [names[0]]
    for a, b, n in zip(pts, pts[1:], names[1:]):
        k = math.cos(math.radians(a[1])) * 111320
        m = max(1, math.ceil(math.hypot((b[0] - a[0]) * k, (b[1] - a[1]) * 111320) / step))
        for s in range(1, m + 1):
            P.append((a[0] + (b[0] - a[0]) * s / m, a[1] + (b[1] - a[1]) * s / m)); N.append(n)
    return np.array(P), N

def width(xy):
    h = shapely.convex_hull(shapely.multipoints(xy))
    if h.geom_type != "Polygon": return 0.0
    v = shapely.get_coordinates(h)[:-1]
    e = np.roll(v, -1, 0) - v
    l = np.hypot(e[:, 0], e[:, 1]); ok = l > 1e-9
    e = e[ok] / l[ok, None]; o = v[ok]
    d = np.abs(e[:, None, 0] * (v[None, :, 1] - o[:, None, 1]) - e[:, None, 1] * (v[None, :, 0] - o[:, None, 0]))
    return d.max(1).min()

def windows(xy, s, W, lo=5000):
    """極大な窓 (i, j) のうち長さ lo m 以上のもの"""
    n = len(xy); j = 0; out = []
    # 下ごしらえ: lo 以上の窓は、500 m おきの点から始まる lo - 500 m の窓を必ず含む。
    # その窓が帯に入る所の近くだけを調べる (見落としは無い)
    go = np.zeros(n, bool)
    for a in np.arange(s[0], s[-1] - lo + 500, 500):
        p, q = np.searchsorted(s, a), np.searchsorted(s, a + lo - 600)
        if q < n and width(xy[p:q + 1]) <= 2 * W:
            go[np.searchsorted(s, a - 600):p + 1] = True
    for i in np.flatnonzero(go):
        if j < i: j = i
        # 指数で伸ばしてから二分探索。幅は単調
        step = 1; good = j
        while good + step < n and width(xy[i:good + step + 1]) <= 2 * W:
            good += step; step *= 2
        while step:
            if good + step < n and width(xy[i:good + step + 1]) <= 2 * W: good += step
            step //= 2
        if (not out or good > out[-1][1]) and s[good] - s[i] >= lo: out.append((i, good))
        j = good
    return out

def gnom(P):
    lon, lat = P[len(P) // 2]
    return np.column_stack(pyproj.Transformer.from_crs("EPSG:6668", f"+proj=gnom +lat_0={lat} +lon_0={lon} +ellps=GRS80", always_xy=True).transform(P[:, 0], P[:, 1]))

def main():
    st = json.load(open(SRC + "N02-25_Station.geojson"))["features"]
    S = [(f["properties"]["N02_005"], f["properties"]["N02_003"], np.mean(f["geometry"]["coordinates"], 0), f["properties"]["N02_002"] == "1") for f in st]
    SP = np.array([x[2] for x in S])
    res = []
    for kind, secs in load().items():
        ch = chains(secs)
        print(kind, len(secs), "chains", len(ch), flush=True)
        for ci, (pts, names) in enumerate(ch):
            P, N = densify(pts, names)
            _, _, d = GEOD.inv(P[:-1, 0], P[:-1, 1], P[1:, 0], P[1:, 1])
            s = np.r_[0, np.cumsum(d)]
            if s[-1] < 5000: continue
            # 80 km の塊を 40 km ずつずらす (直線は 40 km より短い)
            a = 0.0
            while True:
                i0, i1 = np.searchsorted(s, [a, a + 80000])
                Q = P[i0:i1]
                if len(Q) > 2:
                    xy = gnom(Q); ss = s[i0:i1]
                    for W in WS:
                        w = windows(xy, ss, W)
                        # 重ならない物を長い順に取る
                        w.sort(key=lambda t: ss[t[0]] - ss[t[1]])
                        kept = []
                        for i, j in w:
                            if all(min(j, y) - max(i, x) < 0.2 * (j - i) for x, y in kept):
                                kept.append((i, j))
                        for i, j in kept:
                            res.append(dict(kind=kind, W=W, km=GEOD.inv(*Q[i], *Q[j])[2] / 1000, c=ci, s0=ss[i], s1=ss[j], a=Q[i].tolist(), b=Q[j].tolist(),
                                            lines=[k for k, _ in collections.Counter(N[i0 + i + 1:i0 + j + 1]).most_common()], pts=Q[i:j + 1:2].round(6).tolist() if ss[j] - ss[i] > 7000 else None))
                if a + 80000 >= s[-1]: break
                a += 40000
    # 塊の重なりでの重複を外す
    fin = []
    for W in WS:
        for kind in ("conv", "shin"):
            r = sorted([x for x in res if x["W"] == W and x["kind"] == kind], key=lambda x: -x["km"])
            by = collections.defaultdict(list)
            for x in r:
                if all(min(x["s1"], y["s1"]) - max(x["s0"], y["s0"]) < 0.2 * (x["s1"] - x["s0"]) for y in by[x["c"]]):
                    by[x["c"]].append(x); fin.append(x)
    for x in fin:
        if x["km"] < 5: continue
        for e in "ab":
            nm = [i for i, q in enumerate(S) if q[3] == (x["kind"] == "shin") and any(l.startswith(q[1] + "/") for l in x["lines"])] or range(len(S))
            nm = list(nm); q = np.array(x[e])
            dd = GEOD.inv(np.full(len(nm), q[0]), np.full(len(nm), q[1]), SP[nm, 0], SP[nm, 1])[2]
            k = int(np.argmin(dd)); x["st_" + e] = f"{S[nm[k]][0]} {dd[k]/1000:.1f}km"
    json.dump(fin, open(OUT + "straights.json", "w"), ensure_ascii=False)
    for kind, top in (("conv", 40), ("shin", 15)):
        for W in WS:
            print(f"== {kind} W={W}")
            for k, x in enumerate([x for x in fin if x["W"] == W and x["kind"] == kind][:top if W == 20 else 15], 1):
                print(k, f"{x['km']:.2f}", x["lines"][:3], x.get("st_a"), "-", x.get("st_b"), [round(v, 3) for v in x["a"] + x["b"]])
if __name__ == "__main__": main()
