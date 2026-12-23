"""N02 の線路と国土地理院の標高で、ふつうの車輪の鉄道の「長く続く坂」を探す。

手順 (リポジトリの根で実行。numpy、shapely、pyproj、Pillow が要る):
  PY=tmp/.cache/lost-rail-cities/venv/bin/python
  RUN="systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% --"
  $RUN $PY projects/_ideas/steepest-railways/trial/01_measure.py coarse   全国をズーム 12 の標高でふるいに掛ける
  $RUN $PY projects/_ideas/steepest-railways/trial/01_measure.py fine     残った所の前後だけをズーム 14 の標高で測り直す

データ: 国土数値情報 N02-25 (CC BY 4.0)、OpenStreetMap の日本の抽出の railway (ODbL)、地理院タイル dem_png。
決まり: 00_method.md。N02 の線を 50 m ごとの点にして、30 m 以内の OSM の線路の上へ移してから標高を読む。
OSM の tunnel、bridge のしるしがある所、OSM の線路が 30 m 以内に無い所は「測れない」とする。
2 km の窓のうち地面の上が 90 % 以上、窓の両端 100 m が全部地面の上の窓だけを残す。
steep200 = 窓の中の 200 m ごとの勾配の最大。ふつうの車輪の線の公式の最大は 80‰ なので、100‰ を超える窓は
標高が線路でなく横の斜面やしるしの無いトンネルの上を読んだと見て、順位に入れない (表には印を付けて残す)。
平均の勾配 = (終わりの 100 m の標高の平均 - 始めの 100 m の標高の平均) / 1,900 m。
"""
import json, math, sys, time, pathlib, urllib.request, collections
import numpy as np, shapely, pyproj
from shapely.ops import linemerge
from PIL import Image
OUT = pathlib.Path("tmp/.cache/steepest-railways"); SHARED = pathlib.Path("tmp/.cache/gsi/dem_png")
N02 = "tmp/.cache/lost-rail-cities/n02/N02-25_GML/UTF-8/N02-25_RailroadSection.geojson"
STA = N02.replace("RailroadSection", "Station")
OSM = "tmp/.cache/towns-without-electric-trains/rail.geojsonl"
STEP = 50; G = pyproj.Geod(ellps="GRS80"); C = {}; NEW = 0

def tile(z, x, y):
    global NEW
    k = (z, x, y)
    if k in C: return C[k]
    if len(C) > 3000: C.clear()
    a = None
    for p in (SHARED / f"{z}/{x}/{y}.png", OUT / f"dem_png/{z}/{x}/{y}.png"):
        if p.exists() and p.stat().st_size: a = p; break
    if a is None and not (OUT / f"dem_png/{z}/{x}/{y}.404").exists():
        a = OUT / f"dem_png/{z}/{x}/{y}.png"; a.parent.mkdir(parents=True, exist_ok=True)
        try: urllib.request.urlretrieve(f"https://cyberjapandata.gsi.go.jp/xyz/dem_png/{z}/{x}/{y}.png", a); NEW += 1
        except urllib.error.HTTPError: a.with_suffix(".404").touch(); a = None
        time.sleep(0.15)
    if a is not None:
        t = np.array(Image.open(a).convert("RGB")).astype(np.int64); v = t[..., 0] * 65536 + t[..., 1] * 256 + t[..., 2]
        a = np.where(v == 2 ** 23, np.nan, np.where(v > 2 ** 23, v - 2 ** 24, v) * 0.01)
    C[k] = a
    return a

def elev(P, z):
    n = 2 ** z; r = np.radians(P[:, 1])
    fx = (P[:, 0] + 180) / 360 * n * 256 - .5; fy = (1 - np.arcsinh(np.tan(r)) / math.pi) / 2 * n * 256 - .5
    out = np.zeros(len(P))
    def px(i, j):
        t = tile(z, i // 256, j // 256); return np.nan if t is None else t[j % 256, i % 256]
    for k in range(len(P)):
        i, j = int(fx[k]), int(fy[k]); a, b = fx[k] - i, fy[k] - j
        out[k] = (px(i, j) * (1 - a) + px(i + 1, j) * a) * (1 - b) + (px(i, j + 1) * (1 - a) + px(i + 1, j + 1) * a) * b
    return out

def lines(kinds=("11", "12", "21")):
    d = json.load(open(N02)); g = collections.defaultdict(list)
    for f in d["features"]:
        p = f["properties"]
        if p["N02_001"] in kinds and p["N02_002"] != "1": g[(p["N02_004"], p["N02_003"])].append(shapely.LineString([c[:2] for c in f["geometry"]["coordinates"]]))
    for k, v in g.items():
        m = linemerge(v)
        for l in ([m] if m.geom_type == "LineString" else m.geoms): yield k, l

def osm():
    L, T = [], []
    for s in open(OSM):
        f = json.loads(s.strip("\x1e"))
        if f["geometry"]["type"] != "LineString": continue
        p = f["properties"]
        if p.get("railway") not in ("rail", "light_rail", "tram", "subway", "narrow_gauge"): continue
        L.append(shapely.LineString(f["geometry"]["coordinates"]))
        T.append(2 if p.get("tunnel", "no") != "no" or p.get("covered", "no") not in ("no",) else 1 if p.get("bridge", "no") != "no" else 0)
    return L, np.array(T), shapely.STRtree(L)

def sample(l):
    c = np.array(l.coords); d = np.r_[0, np.cumsum(G.inv(c[:-1, 0], c[:-1, 1], c[1:, 0], c[1:, 1])[2])]
    s = np.arange(0, d[-1], STEP); return np.column_stack([np.interp(s, d, c[:, 0]), np.interp(s, d, c[:, 1])])

def snap(P, L, T, tree):
    pts = shapely.points(P); st = np.full(len(P), 3); Q = P.copy()
    i, j = tree.query_nearest(pts, max_distance=30 / 95000, all_matches=False)
    for a, b in zip(i, j):
        q = L[b].interpolate(L[b].project(pts[a])); Q[a] = (q.x, q.y); st[a] = T[b]
    return Q, st

def windows(h, ok, km=2.0):
    n = int(km * 1000 / STEP); e = 2; r = []
    for i in range(len(h) - n):
        if not (ok[i:i + e + 1].all() and ok[i + n - e:i + n + 1].all()) or ok[i:i + n + 1].mean() < .9: continue
        g = (h[i + n - e:i + n + 1].mean() - h[i:i + e + 1].mean()) / ((n - e) * STEP) * 1000
        r.append((abs(g), i, g))
    return r

def best(r, n):
    out = []
    for g, i, s in sorted(r, reverse=True):
        if all(abs(i - x[1]) >= n for x in out): out.append((g, i, s))
    return out

def main(mode):
    L, T, tree = osm(); S = [(f["properties"]["N02_005"], f["properties"]["N02_004"], np.mean(f["geometry"]["coordinates"], 0)[:2]) for f in json.load(open(STA))["features"]]
    SP = np.array([x[2] for x in S]); z = 12 if mode == "coarse" else 14; res = []; tot = collections.Counter()
    keep = None
    if mode == "fine":   # ふるいで 2 km 平均が 20‰ 以上だった窓の前後 1.5 km だけを測り直す
        keep = collections.defaultdict(list)
        for x in json.load(open(OUT / "coarse.json")):
            if x["km"] == 2 and x["g"] >= 20: keep[(x["op"], x["line"], x["part"])].append(x["i"])
    for part, (k, l) in enumerate(lines()):
        if keep is not None and (*k, part) not in keep: continue
        P = sample(l)
        if len(P) < 11: continue
        Q, st = snap(P, L, T, tree); 
        for v, c in zip(*np.unique(st, return_counts=True)): tot[int(v)] += int(c)
        use = np.ones(len(P), bool)
        if keep is not None:
            use[:] = False
            for i in keep[(*k, part)]: use[max(0, i - 30):i + 71] = True
        h = np.full(len(P), np.nan); h[use] = elev(Q[use], z); ok = (st == 0) & ~np.isnan(h)
        for km in (2.0, 0.5):
            for g, i, s in best(windows(h, ok, km), int(km * 1000 / STEP)):
                if g < (12 if km == 2 else 25): continue
                n = int(km * 1000 / STEP); a, b = Q[i], Q[i + n]
                nm = lambda q: S[min((m for m in range(len(S)) if S[m][1] == k[0]), key=lambda m: math.hypot((SP[m][0] - q[0]) * .82, SP[m][1] - q[1]))][0]
                res.append(dict(op=k[0], line=k[1], part=part, i=int(i), km=km, g=round(g, 1), h0=round(float(h[i]), 1), h1=round(float(h[i + n]), 1), ground=round(float(ok[i:i + n + 1].mean()), 2),
                                steep200=round(float(np.nanmax(np.abs(np.where(ok[i + 4:i + n + 1] & ok[i:i + n - 3], h[i + 4:i + n + 1] - h[i:i + n - 3], np.nan)))) * 5, 0),
                                a=[round(float(v), 5) for v in a], b=[round(float(v), 5) for v in b], st_a=nm(a), st_b=nm(b)))
    print("点の数 (0 地面 1 橋 2 トンネル 3 不明):", dict(tot), "新しいタイル:", NEW)
    json.dump(res, open(OUT / f"{mode}.json", "w"), ensure_ascii=False)
    for km, top in ((2.0, 70), (0.5, 40)):
        print("== 窓", km, "km")
        for r in sorted((r for r in res if r["km"] == km), key=lambda r: -r["g"])[:top]: print(r["g"], r["op"], r["line"], r["st_a"], r["st_b"], r["h0"], r["h1"], r["ground"], r["steep200"], r["a"])
if __name__ == "__main__": main(sys.argv[1])
