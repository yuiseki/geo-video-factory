"""確かめ用の図 5 枚を trial/out/ に作る。

再現の手順: 01〜04 の後に、systemd-run の囲みで実行する。引数は 02_rank.py と同じ地球地図の vector-2.2 のフォルダ。
map.png 全国の地図 / rank.png 順位 / zoom.png 直線と線路を重ねた 6 か所 / profile.png 直線の断面 / towns.png 1920 年から 2020 年の人口
地図は正距円筒図法 (図の中央の緯度で縦横を合わせる)、北は上。陰影は地理院タイル dem_png ズーム 11 か 9。
"""
import io, json, math, pickle, sys, time, urllib.request
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
from matplotlib.collections import LineCollection
import matplotlib.pyplot as plt, networkx as nx, numpy as np, pandas as pd, shapely
from PIL import Image
C = Path("tmp/.cache/longest-rail-detours"); O = Path(__file__).resolve().parent/"out"; O.mkdir(exist_ok=True)
BG, LAND, FG, RAIL, CH = "#16161D", "#3A3A44", "#F2F2F2", "#FFB000", "#5BC8FF"
plt.rcParams.update({"font.family": "Noto Sans CJK JP", "text.color": FG, "axes.labelcolor": FG, "xtick.color": FG, "ytick.color": FG, "axes.edgecolor": "#77777F", "figure.facecolor": BG, "axes.facecolor": BG, "savefig.facecolor": BG})
geo = pickle.load(open(C/"lines.pkl", "rb")); R = json.load(open(C/"rank.json")); T = json.load(open(C/"terrain.json")); POP = json.load(open(C/"pop.json"))
SRC = "出典: 国土数値情報 鉄道データ 2025 年 (国土交通省)、"
def save(fig, n):
    f = O/n; fig.savefig(f, dpi=100); plt.close(fig); im = Image.open(f).convert("RGB")
    if f.stat().st_size > 9e5: im.quantize(200, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).save(f, optimize=True)
    print(n, im.size, f.stat().st_size//1024, "KB")
def path(co, line, a, b):
    g, S = geo[co, line]; near = lambda p: min(g, key=lambda v: (v[0]-p[0])**2+(v[1]-p[1])**2)
    p = nx.dijkstra_path(g, near(S[a]), near(S[b]), weight="w"); return np.array(p), sum(g[u][v]["w"] for u, v in zip(p, p[1:]))
KY, JE, JH = "九州旅客鉄道", "東日本旅客鉄道", "北海道旅客鉄道"
# 全国の地図
d = pd.read_parquet(Path(sys.argv[1])/"polbnda.parquet"); col = next(c for c in ("geometry", "wkb", "geom") if c in d); land = shapely.simplify(shapely.from_wkb(d[col].values), .004)
M = [("松浦鉄道", "西九州線", "佐世保", "伊万里", "松浦鉄道 佐世保と伊万里\n直線 18.5 km を 81.1 km", (-1.0, 2.1)), (KY, "久大線", "湯平", "野矢", "久大本線 由布院のまわり\n直線 1.6 km を 10 km", (2.6, -1.25)),
     ("西日本旅客鉄道", "紀勢線", "和歌山市", "新宮", "紀勢本線 和歌山市と新宮\n直線 95.2 km を 201.3 km", (2.6, -1.5)), (JE, "中央線", "岡谷", "小野", "中央本線 岡谷と小野\n直線 6.6 km を 17.9 km", (2.4, -2.6)),
     (JE, "大船渡線", "陸中門崎", "千厩", "大船渡線 陸中門崎と千厩\n直線 8.1 km を 26.1 km", (2.3, -1.1)), (JH, "石勝線", "トマム", "新得", "石勝線 トマムと新得\n直線 18.3 km を 33.8 km", (1.0, -1.7)),
     (JE, "五能線", "東能代", "川部", "五能線 東能代と川部\n直線 63.7 km を 147.0 km", (-2.9, .5)), (KY, "指宿枕崎線", "喜入", "石垣", "指宿枕崎線 喜入と石垣\n直線 15.3 km を 46.1 km", (2.9, -.35)),
     (JE, "内房線", "蘇我", "安房鴨川", "内房線 蘇我と安房鴨川\n直線 52.7 km を 119.5 km", (2.6, -.9))]
fig, ax = plt.subplots(figsize=(16, 16)); fig.subplots_adjust(0, .02, 1, .95)
for g in land:
    for p in shapely.get_parts(g):
        a = np.asarray(p.exterior.coords); ax.fill(a[:, 0], a[:, 1], color=LAND, lw=0)
for g, _ in geo.values():
    ax.add_collection(LineCollection([(u, v) for u, v in g.edges], colors="#8E8E9A", linewidths=.9))
for co, l, a, b, t, (dx, dy) in M:
    p, _ = path(co, l, a, b); ax.plot(*p.T, color=RAIL, lw=4, solid_capstyle="round"); c = p.mean(0)
    ax.annotate(t, c, (c[0]+dx, c[1]+dy), fontsize=17, ha="center", va="center", arrowprops=dict(arrowstyle="-", color="#CCCCD2", lw=1), bbox=dict(fc=BG, ec="none", alpha=.85, pad=3))
ax.set_xlim(126.4, 149); ax.set_ylim(30.2, 45.7); ax.set_aspect(1/math.cos(math.radians(38))); ax.axis("off"); fig.text(.5, .965, "直線で行けば近いのに、線路が大きく遠回りする所", ha="center", fontsize=30)
fig.text(.98, .008, SRC+"地球地図日本 (国土地理院)。距離は測った値。沖縄県は図の外", ha="right", fontsize=14); save(fig, "map.png")
# 順位
fig, axs = plt.subplots(1, 3, figsize=(19.2, 10.8)); fig.subplots_adjust(.13, .09, .98, .84, wspace=.75)
def bars(ax, rows, title, unit):
    ax.barh(range(len(rows)), [r[1] for r in rows], color=[RAIL if i == 0 else "#7C7C88" for i in range(len(rows))]); ax.invert_yaxis(); ax.set_yticks(range(len(rows)), [r[0] for r in rows], fontsize=14)
    for i, r in enumerate(rows): ax.text(r[1], i, " "+r[2], va="center", fontsize=14)
    ax.set_xlim(0, max(r[1] for r in rows)*1.4); ax.set_xticks([]); ax.set_title(title, fontsize=19, pad=12); [s.set_visible(False) for s in ax.spines.values()]
J = lambda s: s.split("+")[0]
def win(k, n=10):
    o, seen = [], set()
    for w in R[k]:
        if "丸ノ内" in w["line"]: continue
        a, b = map(J, w["near"]); o.append((f"{w['line']}\n{a}"+(f"〜{b}" if a != b else " の近く"), w["ratio"], f"{w['ratio']:.1f} 倍"))
        if len(o) == n: break
    return o
bars(axs[0], win("win10"), "線路 10 km のうちで\n何倍まわるか", ""); bars(axs[1], win("win50"), "線路 50 km のうちで\n何倍まわるか", "")
bars(axs[2], [(f"{w['line']}\n{w['near'][0]}〜{w['near'][1]}", w["diff"], f"+{w['diff']:.0f} km") for w in R["pair2"][:10]], "2 倍以上まわる 2 駅で\n何 km 余分に走るか", "")
fig.suptitle("測り方を変えると、いちばん遠回りの線路は変わる", fontsize=30, y=.965); fig.text(.98, .02, SRC+"測った値。地下鉄は除く。函館線は直線の 27% が海の上", ha="right", fontsize=14); save(fig, "rank.png")
# 拡大図
_c = {}
def dem(z, x, y):
    f = C/f"dem_png/{z}/{x}/{y}.png"
    if not f.exists():
        f.parent.mkdir(parents=True, exist_ok=True)
        try: f.write_bytes(urllib.request.urlopen(urllib.request.Request(f"https://cyberjapandata.gsi.go.jp/xyz/dem_png/{z}/{x}/{y}.png", headers={"User-Agent": "terrain-study"}), timeout=30).read())
        except urllib.error.HTTPError as e:
            if e.code != 404: raise
            f.write_bytes(b"")
        time.sleep(.1)
    if not f.stat().st_size: return np.full((256, 256), np.nan)
    a = np.asarray(Image.open(f).convert("RGB")).astype(int); v = a[..., 0]*65536+a[..., 1]*256+a[..., 2]; return np.where(v == 8388608, np.nan, np.where(v < 8388608, v, v-16777216)*.01)
def shade(ax, x0, x1, y0, y1, z):
    s = 2**z; X = lambda lo: (lo+180)/360*s; Y = lambda la: (1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*s
    a, b, c, e = int(X(x0)), int(X(x1)), int(Y(y1)), int(Y(y0)); m = np.vstack([np.hstack([dem(z, x, y) for x in range(a, b+1)]) for y in range(c, e+1)])
    px = 40075016*math.cos(math.radians((y0+y1)/2))/s/256; sea = np.isnan(m); h = np.where(sea, 0, m); gy, gx = np.gradient(h, px); g = np.round(np.clip(.5+(gx+gy)*1.1, 0, 1)*20)/20
    im = np.stack([.12+.33*g, .13+.33*g, .16+.33*g], -1); im[sea] = (.05, .11, .19)
    lat = lambda t: math.degrees(math.atan(math.sinh(math.pi*(1-2*t/s)))); ax.imshow(im, extent=(a/s*360-180, (b+1)/s*360-180, lat(e+1), lat(c)), aspect="auto", interpolation="nearest")
Zs = [("松浦鉄道", "西九州線", "佐世保", "伊万里", "松浦鉄道 西九州線", ["松浦", "たびら平戸口"], 10), (JE, "大船渡線", "陸中門崎", "千厩", "大船渡線", ["摺沢", "猊鼻渓"], 11), (KY, "久大線", "野矢", "湯平", "久大本線", ["由布院", "南由布"], 11),
      (JH, "石勝線", "トマム", "新得", "石勝線", [], 10), (JE, "中央線", "岡谷", "塩尻", "中央本線", ["辰野", "小野", "みどり湖"], 11), ("西日本旅客鉄道", "紀勢線", "和歌山市", "新宮", "紀勢本線", ["白浜", "串本"], 9)]
fig, axs = plt.subplots(2, 3, figsize=(19.2, 12.6)); fig.subplots_adjust(.01, .035, .99, .87, wspace=.03, hspace=.17)
for ax, (co, l, a, b, t, mid, z) in zip(axs.flat, Zs):
    S = geo[co, l][1]
    if t == "中央本線":       # 岡谷〜塩尻は辰野を通る元の道と、塩嶺トンネルの道を分けて描く
        p1, l1 = path(co, l, a, "小野"); p2, l2 = path(co, l, "小野", b); p, L = np.vstack([p1, p2]), l1+l2; q, L2 = path(co, l, a, b)
    else: p, L = path(co, l, a, b); q = None
    from pyproj import Geod
    D = Geod(ellps="GRS80").inv(*S[a], *S[b])[2]/1000; x0, y0 = p.min(0); x1, y1 = p.max(0); k = math.cos(math.radians((y0+y1)/2)); w, h = (x1-x0)*k*1.25, (y1-y0)*1.25; r = 1.16; h = max(h, w/r); w = h*r; cx, cy = (x0+x1)/2, (y0+y1)/2
    B = (cx-w/k/2, cx+w/k/2, cy-h/2, cy+h/2); shade(ax, *B, z); ax.plot(*p.T, color=RAIL, lw=5, solid_capstyle="round"); ax.plot(*zip(S[a], S[b]), color=CH, lw=3.5, ls=(0, (3, 1.5)))
    if q is not None: ax.plot(*q.T, color="#7CE38B", lw=4)
    for n in [a, b]+mid:
        if n not in S: print("駅が無い", n); continue
        x, y = S[n]; big = n in (a, b); right = x < cx+w/k*.22; ax.plot(x, y, "o", color="white", ms=11 if big else 7)
        ax.annotate(n, (x, y), (10 if right else -10, 8), textcoords="offset points", ha="left" if right else "right", fontsize=20 if big else 16, bbox=dict(fc=BG, ec="none", alpha=.7, pad=1.5))
    ax.set_xlim(B[0], B[1]); ax.set_ylim(B[2], B[3]); ax.set_aspect(1/k); ax.set_xticks([]); ax.set_yticks([])
    if q is not None: ax.set_title(f"{t}  直線 {D:.1f} km\n辰野まわり {L:.1f} km、トンネルの道 {L2:.1f} km", fontsize=20)
    else: ax.set_title(f"{t}\n直線 {D:.1f} km、線路 {L:.1f} km、{L/D:.1f} 倍", fontsize=20)
    m = 10**math.floor(math.log10(w*111/4)); m *= 5 if w*111/4 > 5*m else 2 if w*111/4 > 2*m else 1; xa = B[0]+w/k*.04; ya = B[2]+h*.04; ax.plot([xa, xa+m/111.3/k], [ya, ya], color=FG, lw=4); ax.text(xa, ya+h*.02, f"{m} km", fontsize=15)
fig.suptitle("線路 (黄色) と、2 つの駅を結ぶ直線 (水色の点線)", fontsize=30, y=.975); fig.text(.99, .008, SRC+"地理院タイル 標高 (国土地理院)。緑は 1983 年に開いた塩嶺トンネルの道", ha="right", fontsize=14); save(fig, "zoom.png")
# 断面
fig, axs = plt.subplots(3, 1, figsize=(19.2, 12.6)); fig.subplots_adjust(.06, .07, .98, .89, hspace=.42)
for ax, (a, b, t) in zip(axs, [("佐世保", "伊万里", "松浦鉄道 佐世保から伊万里"), ("陸中門崎", "千厩", "大船渡線 陸中門崎から千厩"), ("トマム", "新得", "石勝線 トマムから新得")]):
    r = next(x for x in T if x["a"] == a and x["b"] == b); z = np.array(r["chord"]); x = np.arange(len(z))*.1; h = np.array(r["t25"]["rail"]); ax.fill_between(x, min(0, z.min()), z, color="#55555F"); ax.plot(x, h, color=CH, lw=4)
    tn = z-h > 20; ax.fill_between(x, h-1, h+1, where=tn, color="white"); ax.plot(np.where(tn, x, np.nan), h, color="#FF6B6B", lw=6)
    ax.set_xlim(0, x[-1]); ax.set_ylim(0, z.max()*1.12); ax.set_title(f"{t}  直線 {r['D']:.1f} km のうちトンネル 約 {r['t25']['tunnel']:.0f} km", fontsize=21); ax.set_ylabel("高さ (m)", fontsize=15); ax.tick_params(labelsize=14); [ax.spines[s].set_visible(False) for s in ("top", "right")]
axs[-1].set_xlabel("直線の上の距離 (km)", fontsize=16); fig.suptitle("もしまっすぐ通すなら、赤い所がトンネルになる", fontsize=30, y=.97)
fig.text(.98, .012, "出典: 地理院タイル 標高 (国土地理院)。坂を 25‰ までとした目安。縦と横の縮尺は違う", ha="right", fontsize=14); save(fig, "profile.png")
# 町の人口
fig, ax = plt.subplots(figsize=(19.2, 10.8)); fig.subplots_adjust(.05, .1, .98, .85); ln = ["大船渡線", "中央線", "紀勢線", "米坂線", "福知山線", "磐越西線"]
for i, l in enumerate(ln):
    o = next(q for q in POP if q["line"] == l)
    for key, c, dx in (("arc", RAIL, -.18), ("chord", CH, .18)):
        for n, a, b, v, _ in o[key]:
            ax.plot(i+dx, v*100, "o", color=c, ms=14); left = key == "arc"; ax.annotate(n.split("郡")[-1], (i+dx, v*100), (-12 if left else 12, 0), textcoords="offset points", ha="right" if left else "left", va="center", fontsize=14)
ax.axhline(100, color="#AAAAB2", lw=1); ax.text(5.62, 102, "1920 年と同じ", ha="right", fontsize=14); ax.set_xticks(range(6), ln, fontsize=18); ax.set_xlim(-.62, 5.65); ax.set_ylim(0, 170); ax.set_ylabel("2020 年の人口 (1920 年を 100 とする)", fontsize=16); ax.tick_params(axis="y", labelsize=14); [ax.spines[s].set_visible(False) for s in ("top", "right")]
fig.suptitle("線路が回った側の町村 (黄色) と、直線の上で駅の無い村 (水色)", fontsize=28, y=.96); fig.text(.98, .015, "出典: 国勢調査 1920 年 第 33 表、2020 年 500 m メッシュ (総務省)、国土数値情報 行政区域 1920 年", ha="right", fontsize=14); save(fig, "towns.png")
