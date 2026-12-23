"""確認用の地図を 3 枚、trial/out/ に PNG で出す。01、04 の profile、05 を先に流しておく。

  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- $PY projects/_ideas/longest-straight-rails/trial/06_map.py <県の面の parquet>

県の面は公開データ yuiseki/jp-admin-2026-09 (CC BY 4.0) の prefectures.parquet。
  japan.png    10 km 以上の直線 29 本。色は、直線がどんな土地にあるか (手で分けた。理由の証明ではない)
  oyama.png    小山から出る 2 本。東北本線はまっすぐ、両毛線は町をつないで曲がる。長さと遠回りの倍率も計算して印字する
  chuo.png     中央線の直線と甲州街道の、平面と縦断
"""
import sys, json, heapq, collections
import numpy as np, geopandas as gpd, shapely, pyproj
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
fm.fontManager.addfont("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc")
plt.rcParams["font.family"] = "Noto Sans CJK JP"
C = "tmp/.cache/longest-straight-rails/"; O = "projects/_ideas/longest-straight-rails/trial/out/"
G = pyproj.Geod(ellps="GRS80")
N02 = "tmp/.cache/lost-rail-cities/n02/N02-25_GML/UTF-8/"
S = sorted([x for x in json.load(open(C + "straights.json")) if x["W"] == 20 and x["kind"] == "conv" and x["km"] >= 10], key=lambda x: -x["km"])
F = json.load(open(N02 + "N02-25_RailroadSection.geojson"))["features"]
ST = json.load(open(N02 + "N02-25_Station.geojson"))["features"]
pref = gpd.read_parquet(sys.argv[1]); pref = pref.set_geometry(pref.geometry.simplify(0.004))
KIND = {0: ("北海道の原野や低地", "#c0392b"), 1: ("台地", "#e08e0b"), 2: ("本州の平野や盆地、海ぞい", "#1f6fb2"), 3: ("トンネルの中", "#222222")}
def kind(x):
    l = x["lines"][0]; m = (x["a"][1] + x["b"][1]) / 2
    if any(k in l for k in ("海峡線", "ほくほく線", "ハピライン", "上越線")): return 3
    if any(k in l for k in ("中央線", "横浜線")): return 1
    return 0 if "北海道旅客" in l else 2
cnt = collections.Counter(kind(x) for x in S); print("本数", len(S), {KIND[k][0]: v for k, v in cnt.items()})

fig, ax = plt.subplots(figsize=(14, 14), dpi=110)
pref.plot(ax=ax, color="#eef0ea", edgecolor="#eef0ea", lw=.6)
for x in S:
    p = np.array(x["pts"]); ax.plot(p[:, 0], p[:, 1], color=KIND[kind(x)][1], lw=5, solid_capstyle="round", zorder=5)
OFF = [(-2.6, -.55), (-2.9, .5), (1.6, .75), (1.0, .35), (-2.6, -1.0), (-2.9, .85), (1.3, -.75), (1.0, .1), (-2.9, .2), (1.3, -.1)]
for i, (x, o) in enumerate(zip(S[:10], OFF)):
    c = ((x["a"][0] + x["b"][0]) / 2, (x["a"][1] + x["b"][1]) / 2)
    nm = lambda s: s.split(" ")[0]
    ax.annotate(f"{i+1} {x['lines'][0].split('/')[0]} {nm(x['st_a'])}、{nm(x['st_b'])}付近 {x['km']:.1f} km", c, (c[0] + o[0], c[1] + o[1]), fontsize=12, va="center", ha="right" if o[0] < 0 else "left",
                arrowprops=dict(arrowstyle="-", color="#555", lw=.8), zorder=6)
for k, (n, c) in KIND.items(): ax.plot([], [], color=c, lw=5, label=f"{n} ({cnt[k]} 本)")
ax.legend(loc="lower right", fontsize=14); ax.set_xlim(131.5, 146.2); ax.set_ylim(33.5, 45.7); ax.set_aspect(1.28); ax.set_axis_off()
ax.set_title("在来線の 10 km 以上の直線 29 本 (片側 20 m までのずれを許す)", fontsize=18)
fig.text(.13, .1, "国土数値情報 鉄道 (N02-25)、県の面 jp-admin-2026-09 を加工", fontsize=10); fig.savefig(O + "japan.png", bbox_inches="tight"); plt.close()

def line_path(name, a, b, op=None):
    E = collections.defaultdict(list)
    for f in F:
        p = f["properties"]
        if p["N02_003"] != name or p["N02_002"] == "1" or (op and op not in p["N02_004"]): continue
        c = [tuple(np.round(q[:2], 5)) for q in f["geometry"]["coordinates"]]
        for u, v in zip(c, c[1:]): w = G.inv(*u, *v)[2]; E[u].append((v, w)); E[v].append((u, w))
    K = list(E); V = np.array(K)
    for u in [k for k in K if len({v for v, _ in E[k]}) == 1]:   # 端の点は、300 m 以内の線へつなぐ (上下線の描き分けの切れ目)
        d = np.hypot((V[:, 0] - u[0]) * 90000, (V[:, 1] - u[1]) * 111000)
        for i in np.flatnonzero((d > 0) & (d < 300)): E[u].append((K[i], d[i])); E[K[i]].append((u, d[i]))
    near = lambda q: K[int(np.argmin(np.hypot((V[:, 0] - q[0]) * .81, V[:, 1] - q[1])))]
    s, t = near(a), near(b); D = {s: 0}; pv = {}; h = [(0, s)]
    while h:
        d, u = heapq.heappop(h)
        if u == t: break
        for v, w in E[u]:
            if d + w < D.get(v, 1e18): D[v] = d + w; pv[v] = u; heapq.heappush(h, (d + w, v))
    p = [t]
    while p[-1] != s: p.append(pv[p[-1]])
    return np.array(p[::-1]), D[t] / 1000
def station(name, line):
    for f in ST:
        p = f["properties"]
        if p["N02_005"] == name and p["N02_003"] == line: return tuple(np.array(f["geometry"]["coordinates"]).mean(0)[:2])
fig, ax = plt.subplots(figsize=(13, 9), dpi=110); pref.plot(ax=ax, color="#f4f5f1", edgecolor="#f4f5f1", lw=1)
for line, stops, col in (("東北線", ["大宮", "久喜", "栗橋", "古河", "小山", "自治医大", "雀宮", "宇都宮"], "#c0392b"), ("両毛線", ["小山", "栃木", "佐野", "足利", "桐生", "伊勢崎", "前橋"], "#1f6fb2")):
    for a, b in ((stops[0], stops[-1]), ("小山", "宇都宮") if line == "東北線" else ("小山", "佐野"), ("小山", "足利") if line == "両毛線" else ("大宮", "小山")):
        qa, qb = station(a, line), station(b, line); p, km = line_path(line, qa, qb); d = G.inv(*qa, *qb)[2] / 1000
        print(line, a, b, f"線路 {km:.1f} km、直線 {d:.1f} km、{km/d:.3f} 倍")
        if a == stops[0] and b == stops[-1]: ax.plot(p[:, 0], p[:, 1], color=col, lw=4, label="東北本線 (1885 年開業、直行を選んだ)" if line == "東北線" else "両毛線 (1888〜89 年開業、町をつないだ)")
    for s in stops:
        q = station(s, line)
        ax.plot(*q, "o", color="white", mec=col, ms=8, mew=2, zorder=5); ax.annotate(s, q, (7, 6), textcoords="offset points", fontsize=14)
ax.set_xlim(139.0, 140.05); ax.set_ylim(35.87, 36.62); ax.set_aspect(1.24); ax.set_axis_off(); ax.legend(loc="lower left", fontsize=14)
ax.set_title("小山駅から出る 2 本の線路", fontsize=18); fig.savefig(O + "oyama.png", bbox_inches="tight"); plt.close()

src = open("projects/_ideas/longest-straight-rails/trial/04_terrain.py").read().split('if sys.argv[1] == "profile"')[0]
exec(src)
OUTP = "projects/_ideas/longest-straight-rails/trial/out/"
fig, (ax, bx) = plt.subplots(2, 1, figsize=(14, 9), dpi=110)
chuo = [x for x in S if "中央線" in x["lines"][0]][0]["pts"]; ko = json.load(open("tmp/.cache/longest-straight-rails/koshu_path.json"))
for p, n, c in ((chuo, "中央線の直線", "#c0392b"), (ko, "甲州街道", "#1f6fb2")):
    p = np.array(p); p = p if p[0, 0] < p[-1, 0] else p[::-1]
    ax.plot(p[:, 0], p[:, 1], color=c, lw=3, label=n)
    s = np.r_[0, np.cumsum(G.inv(p[:-1, 0], p[:-1, 1], p[1:, 0], p[1:, 1])[2])]; t = np.arange(0, s[-1], 100)
    z = np.array([elev(a, b) for a, b in zip(np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1]))]); print(n, f"{s[-1]/1000:.1f} km", "高さ", np.nanmin(z), np.nanmax(z))
    bx.plot(np.interp(t, s, p[:, 0]), z, color=c, lw=1.8, label=n)
ax.set_aspect(1.23); ax.legend(fontsize=13); ax.set_title("中央線の直線と甲州街道 (西が左)", fontsize=17); ax.set_xticks([])
bx.set_ylabel("地面の高さ (m)", fontsize=13); bx.set_xlabel("経度", fontsize=13); bx.set_xlim(ax.get_xlim()); bx.set_ylim(0, 100); bx.legend(fontsize=13)
bx.text(.01, .04, "高さは国土地理院の標高タイル。線路は国土数値情報、甲州街道は OpenStreetMap", transform=bx.transAxes, fontsize=10)
fig.savefig(OUTP + "chuo.png", bbox_inches="tight")
