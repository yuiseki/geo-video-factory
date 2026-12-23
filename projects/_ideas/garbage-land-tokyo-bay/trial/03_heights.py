"""ごみの土地の標高と断面 (国土地理院 標高タイル DEM5A、無い所は DEM5B、DEM5C)。
先に 01_material_map.py を走らせる。地理院タイルは 1 枚ずつ、間を空けて取る。
systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- python3 この file
出力: 標準出力 (標高の分布)、trial/out/sections.png
"""
import math, time, urllib.request, urllib.error
from pathlib import Path
import numpy as np, geopandas as gpd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from PIL import Image
from pyproj import Transformer
import shapely
plt.rcParams["font.family"] = "Noto Sans CJK JP"
H = Path(__file__).resolve(); REPO = H.parents[4]; C = REPO / "tmp/.cache/garbage-land-tokyo-bay"
TD = C / "tiles"
def tile(layer, x, y):
    p = TD / layer / "15" / str(x) / f"{y}.png"
    if not p.exists():
        p.parent.mkdir(parents=True, exist_ok=True)
        try: b = urllib.request.urlopen(f"https://cyberjapandata.gsi.go.jp/xyz/{layer}/15/{x}/{y}.png", timeout=30).read()
        except urllib.error.HTTPError as e:
            if e.code != 404: raise
            b = b""
        p.write_bytes(b); time.sleep(.12)
    if not p.stat().st_size: return np.full((256, 256), np.nan)
    a = np.asarray(Image.open(p).convert("RGB")).astype(int); v = a[..., 0]*65536 + a[..., 1]*256 + a[..., 2]
    return np.where(v == 2**23, np.nan, np.where(v > 2**23, v - 2**24, v) * .01)
tr = Transformer.from_crs(6677, 4326, always_xy=True); N = 2**15
def frac(lon, lat): return (lon+180)/360*N, (1-np.arcsinh(np.tan(np.radians(lat)))/np.pi)/2*N
lo, la = tr.transform([-4300, 1200], [-34300, -51900]); fx, fy = frac(np.array(lo), np.array(la))
X0, X1, Y0, Y1 = int(fx.min()), int(fx.max()), int(fy.min()), int(fy.max())
D = np.full(((Y1-Y0+1)*256, (X1-X0+1)*256), np.nan); SRC = np.zeros(D.shape, int)
for x in range(X0, X1+1):
    for y in range(Y0, Y1+1):
        s = np.s_[(y-Y0)*256:(y-Y0+1)*256, (x-X0)*256:(x-X0+1)*256]
        for i, l in enumerate(["dem5a_png", "dem5b_png", "dem5c_png"], 1):
            if np.isnan(D[s]).any():
                t = tile(l, x, y); k = np.isnan(D[s]) & ~np.isnan(t); D[s][k] = t[k]; SRC[s][k] = i
def at(E, Nn):
    lon, lat = tr.transform(E, Nn); a, b = frac(np.asarray(lon), np.asarray(lat))
    c = ((a-X0)*256).astype(int); r = ((b-Y0)*256).astype(int); ok = (r >= 0)&(c >= 0)&(r < D.shape[0])&(c < D.shape[1])
    out = np.full(np.shape(E), np.nan); s = np.zeros(np.shape(E), int); out[ok] = D[r[ok], c[ok]]; s[ok] = SRC[r[ok], c[ok]]; return out, s
g = gpd.read_file(C / "out/material.gpkg").set_index("name").geometry
def stat(n, geom):
    b = geom.bounds; E, Nn = np.meshgrid(np.arange(b[0], b[2], 5), np.arange(b[1], b[3], 5)); k = shapely.contains_xy(geom, E, Nn)
    v, s = at(E[k], Nn[k]); ok = ~np.isnan(v); v = v[ok]
    if not len(v): return print(n, "標高なし")
    i = np.argmax(v); print(f"{n}: 平均 {v.mean():.1f} 中央 {np.median(v):.1f} 上位5% {np.percentile(v,95):.1f} 最高 {v.max():.1f} m (E{E[k][ok][i]:.0f} N{Nn[k][ok][i]:.0f}) 値のある割合 {ok.mean():.2f} 5A/B/C {[(s==j).sum() for j in (1,2,3)]}")
for n in ["8号地 潮見","14号地 夢の島","15号地 若洲","中央防波堤内側","中央防波堤外側 その2","新海面 A","新海面 B","羽田沖","昭和初期まで 塩浜西 枝川 豊洲東","江戸時代 図B"]: stat(n, g[n].buffer(-15))
from shapely.geometry import box
sand = g["浚渫土 砂が主"]; clay = g["浚渫土 粘土が主"]
stat("比べ 新木場", sand.intersection(box(-1200,-40700,800,-39100)).buffer(-15)); stat("比べ 若洲の西 (浚渫土)", sand.intersection(box(-900,-43200,300,-40900)).buffer(-15)); stat("比べ 中防内側の西 (浚渫土)", clay.intersection(box(-4000,-45100,-2000,-43300)).buffer(-15)); stat("比べ 中防外側の西 (浚渫土)", clay.intersection(box(-3700,-46100,-1500,-44400)).buffer(-15))
stat("比べ 辰巳", sand.intersection(box(-2600,-39900,-1000,-38300)).buffer(-15))
S = [("夢の島から新木場へ (北から南)", (-650,-38300), (-450,-40550)), ("若洲 (西から東)", (-560,-41750), (560,-41750)),
     ("中央防波堤 内側から新海面へ (北西から南東)", (-2620,-43300), (-900,-46000))]
fig, ax = plt.subplots(3, 1, figsize=(14, 13)); garb = shapely.union_all([g[n] for n in g.index if n.startswith(("8号","14号","15号","中央","新海面 A","新海面 B"))])
for a, (t, p, q) in zip(ax, S):
    L = math.dist(p, q); d = np.arange(0, L, 5.); E = p[0]+(q[0]-p[0])*d/L; Nn = p[1]+(q[1]-p[1])*d/L; z, _ = at(E, Nn); ig = shapely.contains_xy(garb, E, Nn)
    a.fill_between(d, 0, z, where=~ig, color="#cbb96a", step="mid", label="おもに浚渫土の土地"); a.fill_between(d, 0, z, where=ig, color="#b3261e", step="mid", label="ごみの処分場だった所、いまの処分場")
    a.set_title(t, loc="left", fontsize=20, weight="bold"); a.set_ylim(0, 42); a.set_xlim(0, L); a.tick_params(labelsize=14); a.set_ylabel("標高 (m)", fontsize=15); a.grid(alpha=.3)
    a.spines[["top","right"]].set_visible(False); print(t, "長さ", round(L), "最高", np.nanmax(z))
ax[0].legend(fontsize=15, loc="upper right"); ax[2].set_xlabel("端からの長さ (m)。高さは横より大きく見せている", fontsize=15)
fig.text(.01, .005, "出典: 国土地理院 標高タイル (DEM5A など) を加工して作成。値の無い所は水面など", fontsize=12); fig.tight_layout(rect=(0, .02, 1, 1)); fig.savefig(H.parent/"out/sections.png", dpi=80)
