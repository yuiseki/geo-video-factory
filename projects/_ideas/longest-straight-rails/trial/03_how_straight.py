"""上位の直線が、本当はどれだけ曲がっているかを測る。

  $PY projects/_ideas/longest-straight-rails/trial/03_how_straight.py   (systemd-run で囲む)

1. N02 の直線 (片側 20 m) の両端を最短の線 (測地線) で結び、線路が横に何 m ずれるかを 1 km ごとに出す。
2. OpenStreetMap の線路でも同じことをして、N02 の描き方の癖でないかを見る。
3. ずれを 2 次の曲線に当てて「弓なり」の大きさを出す。測地線に対して 0 に近ければ、線路は地球の上の最短の線に沿う。
   メルカトルの地図の上の直線 (方位が一定の線) に対する弓なりとも比べる。
"""
import json, math, sys
import numpy as np, pyproj
G = pyproj.Geod(ellps="GRS80"); OUT = "tmp/.cache/longest-straight-rails/"
d = [x for x in json.load(open(OUT + "straights.json")) if x["W"] == 20 and x["pts"]]
top = [x for x in d if x["kind"] == "conv"][:20] + [x for x in d if x["kind"] == "shin"][:3]
osm = []
for l in open(OUT + "rail.geojsonl"):
    f = json.loads(l.strip("\x1e")); p = f["properties"]
    if p.get("service") or f["geometry"]["type"] != "LineString": continue
    osm.append((np.array(f["geometry"]["coordinates"]), p))
bb = np.array([(*c.min(0), *c.max(0)) for c, _ in osm])
def loc(P, a, b, proj):
    """a から b への線に沿った距離 t と横のずれ y (m)"""
    if proj == "geod":
        lon0, lat0 = (a + b) / 2
        T = pyproj.Transformer.from_crs("EPSG:6668", f"+proj=gnom +lat_0={lat0} +lon_0={lon0} +ellps=GRS80", always_xy=True); k = 1
    else:
        T = pyproj.Transformer.from_crs("EPSG:6668", "+proj=merc +ellps=GRS80", always_xy=True); k = math.cos(math.radians((a[1] + b[1]) / 2))
    q = np.column_stack(T.transform(P[:, 0], P[:, 1])) * k
    u = np.array(T.transform(*a)) * k; v = np.array(T.transform(*b)) * k
    e = (v - u) / np.hypot(*(v - u)); r = q - u
    return r @ e, r[:, 0] * -e[1] + r[:, 1] * e[0], np.hypot(*(v - u))
def bow(t, y, L):
    x = t / L * 2 - 1; A = np.column_stack([np.ones_like(x), x, 1 - x * x]); c = np.linalg.lstsq(A, y, rcond=None)[0]
    return c[2]
for x in top:
    P = np.array(x["pts"]); a, b = np.array(x["a"]), np.array(x["b"])
    az = G.inv(*a, *b)[0]
    t, y, L = loc(P, a, b, "geod"); t2, y2, L2 = loc(P, a, b, "merc")
    print(f"== {x['lines'][0]} {x['km']:.2f}km 方位{az:.1f} N02: 端どうしの線からのずれ {y.min():.0f}〜{y.max():.0f}m 弓なり 測地線 {bow(t,y,L):.1f} メルカトル {bow(t2,y2,L2):.1f}")
    ks = np.arange(0, L, 1000); print("  N02 1kmごと", [round(float(np.interp(k, t, y))) for k in ks])
    lo, hi = np.minimum(a, b) - .002, np.maximum(a, b) + .002
    hit = np.flatnonzero((bb[:, 2] > lo[0]) & (bb[:, 0] < hi[0]) & (bb[:, 3] > lo[1]) & (bb[:, 1] < hi[1]))
    tt, yy = [], []
    for h in hit:
        c = osm[h][0]; # 25 m ごとに点を足す
        Q = [c[0]]
        for p, q in zip(c, c[1:]):
            n = max(1, int(G.inv(*p, *q)[2] // 25)); Q += [p + (q - p) * s / n for s in range(1, n + 1)]
        s, o, _ = loc(np.array(Q), a, b, "geod"); k = (s > 0) & (s < L) & (abs(o) < 60)
        if k.sum() > 1 and abs(np.polyfit(s[k], o[k], 1)[0]) < 0.02: tt += list(s[k]); yy += list(o[k])
    if tt:
        tt, yy = np.array(tt), np.array(yy)
        bins = [yy[(tt >= k) & (tt < k + 1000)] for k in ks]
        med = np.array([np.median(z) if len(z) else np.nan for z in bins]); ok = ~np.isnan(med)
        print("  OSM 1kmごと(線路の真ん中)", [None if np.isnan(m) else round(m) for m in med], f"弓なり {bow(ks[ok] + 500, med[ok], L):.1f}")
