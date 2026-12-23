"""上位の直線の下の土地の高さと、甲州街道との比べ、平らなのに曲がる線路を探す。

  $PY projects/_ideas/longest-straight-rails/trial/04_terrain.py profile   直線の縦断と甲州街道 (標高タイル ズーム 14)
  $PY projects/_ideas/longest-straight-rails/trial/04_terrain.py winding   平らなのに曲がる 20 km (標高タイル ズーム 9)
  $PY projects/_ideas/longest-straight-rails/trial/04_terrain.py photo     空中写真に両端を結ぶ線を重ねる (ズーム 17)
標高は地面の高さで、線路の高さではない。トンネルや高架は分からない。
地理院タイルは 1 枚ずつ、間を空けて取る。
甲州街道の線は、OSM の日本の抽出から name=甲州街道 の道を取り出した koshu.geojsonl。
"""
import json, math, sys, time, pathlib, urllib.request, importlib.util
import numpy as np, pyproj
from PIL import Image, ImageDraw
OUT = pathlib.Path("tmp/.cache/longest-straight-rails"); G = pyproj.Geod(ellps="GRS80"); C = {}
def tile(kind, z, x, y, ext="png"):
    k = (kind, z, x, y)
    if k not in C:
        p = OUT / kind / f"{z}_{x}_{y}.{ext}"; p.parent.mkdir(parents=True, exist_ok=True)
        if not p.exists():
            try: urllib.request.urlretrieve(f"https://cyberjapandata.gsi.go.jp/xyz/{kind}/{z}/{x}/{y}.{ext}", p)
            except urllib.error.HTTPError: p.with_suffix(".404").touch(); C[k] = None; return None
            time.sleep(0.25)
        C[k] = np.array(Image.open(p).convert("RGB")).astype(np.int64)
    return C[k]
def xy(lon, lat, z):
    n = 2 ** z; return (lon + 180) / 360 * n, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n
def elev(lon, lat, z=14):
    fx, fy = xy(lon, lat, z); t = tile("dem_png", z, int(fx), int(fy))
    if t is None: return np.nan
    r, g, b = t[int(fy % 1 * 256), int(fx % 1 * 256)]; v = r * 65536 + g * 256 + b
    return np.nan if v == 2 ** 23 else (v - 2 ** 24 if v > 2 ** 23 else v) * 0.01
def prof(P, name, step=200):
    P = np.array(P); d = np.r_[0, np.cumsum(G.inv(P[:-1, 0], P[:-1, 1], P[1:, 0], P[1:, 1])[2])]
    s = np.arange(0, d[-1], step); h = np.array([elev(np.interp(k, d, P[:, 0]), np.interp(k, d, P[:, 1])) for k in s])
    ok = ~np.isnan(h)
    if ok.sum() < 6: print(name, "標高なし"); return
    h = np.interp(s, s[ok], h[ok]); m = np.convolve(h, np.ones(5) / 5, "valid")  # 1 km のならし
    g = (m[5:] - m[:-5]) / (5 * step) * 1000
    print(f"{name} {d[-1]/1000:.1f}km 標高 {h.min():.0f}〜{h.max():.0f}m 1kmの勾配の最大 {abs(g).max():.1f}‰ 上り計 {np.clip(np.diff(m),0,None).sum():.0f}m 下り計 {-np.clip(np.diff(m),None,0).sum():.0f}m 海の割合 {1-ok.mean():.2f}")
    print("   ", [round(float(v)) for v in h[::5]])
S = [x for x in json.load(open(OUT / "straights.json")) if x["W"] == 20 and x["pts"] and x["kind"] == "conv"]
if sys.argv[1] == "profile":
    for x in S[:32]: prof(x["pts"], x["lines"][0] + " " + x["st_a"] + "-" + x["st_b"])
    # 甲州街道: 経度ごとに真ん中を取ってつなぐ (中央線の直線と同じ東中野と立川の経度の間)
    q = []
    for l in open(OUT / "koshu.geojsonl"):
        c = np.array(json.loads(l.strip("\x1e"))["geometry"]["coordinates"], float)
        if c.ndim == 2:
            for a, b in zip(c, c[1:]): q += [a + (b - a) * t for t in np.linspace(0, 1, 6)]
    q = np.array(q); e = np.arange(139.41, 139.685, 0.0025)
    r = [np.median(q[(q[:, 0] >= k) & (q[:, 0] < k + .0025)], 0) for k in e if ((q[:, 0] >= k) & (q[:, 0] < k + .0025)).any()]
    prof(r, "甲州街道"); print([[round(float(v), 4) for v in p] for p in r[::12]])
elif sys.argv[1] == "winding":
    sp = importlib.util.spec_from_file_location("m", pathlib.Path(__file__).with_name("01_measure.py")); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    res = []
    for pts, names in m.chains(m.load()["conv"]):
        P, N = m.densify(pts, names, 200)
        s = np.r_[0, np.cumsum(G.inv(P[:-1, 0], P[:-1, 1], P[1:, 0], P[1:, 1])[2])]
        for a in np.arange(0, s[-1] - 20000, 4000):
            i, j = np.searchsorted(s, [a, a + 20000]); L = G.inv(*P[i], *P[j])[2]
            t = np.linspace(0, 1, 41); cl = P[i] + (P[j] - P[i]) * t[:, None]
            h = [elev(*p, 9) for p in P[i:j:5]]; hc = [elev(*p, 9) for p in cl]
            H = np.array(h + hc); H = H[~np.isnan(H)]
            if len(H) < 60: continue
            r = np.percentile(H, 97) - np.percentile(H, 3)
            res.append(((s[j] - s[i]) / L, r, N[(i + j) // 2], P[i].round(3).tolist(), P[(i+j)//2].round(3).tolist(), P[j].round(3).tolist()))
    F = [x for x in res if x[1] < 20]; print("20 km の窓", len(res), "高低差 20 m 未満", len(F), "その倍率の中央値", np.median([x[0] for x in F]), "ほか", np.median([x[0] for x in res if x[1] >= 60]))
    seen = {}
    for x in sorted(F, reverse=True):
        if x[2] not in seen: seen[x[2]] = 1; print(f"{x[0]:.2f}倍 高低差{x[1]:.0f}m", *x[2:])
        if len(seen) > 40: break
else:
    W = 640; z = 17
    for n, name in ((0, "muroran"), (1, "hakodate"), (2, "chuo")):
        x = S[n]; a, b = x["a"], x["b"]; sheet = Image.new("RGB", (W * 3, W * 2))
        for k, f in enumerate((.05, .25, .45, .65, .8, .95)):
            az, _, L = G.inv(*a, *b); lon, lat, _ = G.fwd(*a, az, L * f); fx, fy = xy(lon, lat, z)
            im = Image.new("RGB", (W, W)); ox, oy = fx * 256 - W / 2, fy * 256 - W / 2
            for tx in range(int(ox // 256), int((ox + W) // 256) + 1):
                for ty in range(int(oy // 256), int((oy + W) // 256) + 1):
                    t = tile("seamlessphoto", z, tx, ty, "jpg")
                    if t is not None: im.paste(Image.fromarray(t.astype("uint8")), (int(tx * 256 - ox), int(ty * 256 - oy)))
            dr = ImageDraw.Draw(im); pr = 156543.03392 * math.cos(math.radians(lat)) / 2 ** z
            q = [G.fwd(*a, az, L * f + s)[:2] for s in (-600, 600)]; q = [xy(*p, z) for p in q]; q = [(p[0] * 256 - ox, p[1] * 256 - oy) for p in q]
            dr.line(q, fill=(255, 0, 0), width=1); dr.line([(20, W - 20), (20 + 100 / pr, W - 20)], fill="white", width=5); dr.text((20, W - 40), f"{f:.2f} 100m", fill="white")
            sheet.paste(im, (k % 3 * W, k // 3 * W))
        sheet.save(OUT / f"photo_{name}.png")
