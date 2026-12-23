"""確かめ用の図 5 枚を trial/out/ に作る。

再現の手順: 01〜03 の後に、同じ systemd-run の囲みで実行する。引数は地球地図日本 vector-2.2 のフォルダ (polbnda.parquet がある所)。
same-scale.png 同じ縮尺の輪 / japan.png 全国の地図 / plans.png 計画だけの輪 / density.png 輪の中と外 / largest.png 乗り継ぎの最大と最小の輪
計画の輪は、書類に書かれた経由地に近い、いまの駅を直線で結んだ概略で、計画の線の形ではない。
"""
import json, math, sys
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, numpy as np, pandas as pd, shapely
from PIL import Image
ROOT = Path(__file__).resolve().parents[4]; C = ROOT / "tmp/.cache/loop-railways"; O = Path(__file__).resolve().parent / "out"; O.mkdir(exist_ok=True)
BG, LAND, FG, RAIL, CH, GR = "#16161D", "#3A3A44", "#F2F2F2", "#FFB000", "#5BC8FF", "#8E8E9A"
plt.rcParams.update({"font.family": "Noto Sans CJK JP", "text.color": FG, "figure.facecolor": BG, "axes.facecolor": BG, "savefig.facecolor": BG})
SRC = "出典: 国土数値情報 鉄道データ 2025 年 (国土交通省)"
R = {r["name"]: r for r in json.load(open(C / "loops.json"))}
G = {f["properties"]["name"]: np.array(f["geometry"]["coordinates"][0]) for f in json.load(open(C / "loops.geojson"))["features"]}
P = json.load(open(C / "plans.json")); F = json.load(open(C / "outer.geojson"))["features"]
d = pd.read_parquet(Path(sys.argv[1]) / "polbnda.parquet"); col = next(c for c in ("geometry", "wkb", "geom") if c in d); full = shapely.from_wkb(d[col].values); land = shapely.simplify(full, .003)


def save(fig, n):
    f = O / n; fig.savefig(f, dpi=100); plt.close(fig); im = Image.open(f).convert("RGB")
    if f.stat().st_size > 9e5: im.quantize(200, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).save(f, optimize=True)
    print(n, im.size, f.stat().st_size // 1024, "KB")


def km(a, c=None):
    a = np.asarray(a, float); c = a.mean(0) if c is None else c
    return np.c_[(a[:, 0] - c[0]) * 111.32 * math.cos(math.radians(c[1])), (a[:, 1] - c[1]) * 110.95]


def draw_land(ax, lw=0):
    for g in land:
        for p in shapely.get_parts(g): a = np.asarray(p.exterior.coords); ax.fill(a[:, 0], a[:, 1], fc=LAND, ec="#55555F", lw=lw)


# 同じ縮尺の輪
fig = plt.figure(figsize=(19.2, 10.8)); ax = fig.add_axes([0, 0, 1, 1]); W = 45; H = W * 9 / 16; ax.set_xlim(0, W); ax.set_ylim(0, H); ax.set_aspect("equal"); ax.axis("off")
def put(n, x, y, title, col=RAIL, ls="-", dy=None):
    a = km(G[n]); a = np.r_[a, a[:1]]; a -= (a.max(0) + a.min(0)) / 2; ax.fill(a[:, 0] + x, a[:, 1] + y, color=col, alpha=.13, lw=0); ax.plot(a[:, 0] + x, a[:, 1] + y, color=col, lw=4, ls=ls)
    big = np.ptp(a[:, 1]) > 4.5; r = R[n]; body = f"{title}\n{r['official_km'] or r['measured_km']:.1f} km"
    ax.text(x, y if big else y - np.ptp(a[:, 1]) / 2 - .35, body, ha="center", va="center" if big else "top", fontsize=20 if big else 16, linespacing=1.3)
put("山手線", 5.6, 14.6, "山手線"); put("名城線", 15.6, 15.8, "名城線"); put("大阪環状線", 25.6, 16.2, "大阪環状線"); put("大江戸線の輪", 37.4, 16, "大江戸線の輪の部分\n(乗り換えが要る)", GR, "--")
for n, x, t in (("札幌市電", 3.4, "札幌市電"), ("広島電鉄 循環線", 10.2, "広島電鉄 循環線"), ("松山 環状線", 17.2, "松山 環状線"), ("ディズニーリゾートライン", 24.4, "ディズニー\nリゾートライン"), ("ポートライナー", 30.6, "ポートライナー"), ("富山 環状線", 36.4, "富山 環状線"), ("ユーカリが丘線", 41.8, "ユーカリが丘線")): put(n, x, 5.6, t)
ax.text(W / 2, H - 1.1, "乗り換えずに 1 周できる鉄道は 10 本 (同じ縮尺)", ha="center", va="center", fontsize=32)
ax.plot([.8, 5.8], [.75, .75], color=FG, lw=4); ax.text(6.1, .75, "5 km", va="center", fontsize=17); ax.text(W - .5, .75, SRC + "。1 周の長さは会社の値か測った値", ha="right", va="center", fontsize=14); save(fig, "same-scale.png")

# 全国の地図
fig, ax = plt.subplots(figsize=(14, 14)); fig.subplots_adjust(0, .03, 1, .93); draw_land(ax)
L = [("札幌市電", "札幌市電\n2015 年に輪になる", 137.6, 43.6), ("富山 環状線", "富山 環状線\n2009 年に輪が復活", 136.2, 39.2), ("ユーカリが丘線", "ユーカリが丘線\n1983 年", 143.6, 37.2), ("山手線", "山手線\n1925 年", 143.6, 36.1), ("ディズニーリゾートライン", "ディズニーリゾートライン\n2001 年", 143.6, 35.0), ("名城線", "名城線\n2004 年", 138.6, 32.8), ("大阪環状線", "大阪環状線\n1964 年", 136.2, 31.9), ("ポートライナー", "ポートライナー\n1981 年", 133.8, 36.9), ("広島電鉄 循環線", "広島電鉄 循環線\n2026 年 3 月", 130.7, 36.2), ("松山 環状線", "松山 環状線\n(年は確認中)", 134.0, 31.6)]
for n, t, x, y in L:
    c = R[n]["center"]; ax.annotate(t, c, (x, y), fontsize=17, ha="center", va="center", arrowprops=dict(arrowstyle="-", color="#CCCCD2", lw=1), bbox=dict(fc=BG, ec="none", alpha=.85, pad=3)); ax.plot(*c, "o", ms=13, mfc="none", mec=RAIL, mew=4)
ax.set_xlim(128.6, 146.4); ax.set_ylim(30.6, 45.8); ax.set_aspect(1 / math.cos(math.radians(38))); ax.axis("off"); fig.text(.5, .955, "乗り換えずに 1 周できる鉄道の場所と、1 周できるようになった年", ha="center", fontsize=25)
fig.text(.98, .012, SRC + "、地球地図日本 (国土地理院)。沖縄県は図の外", ha="right", fontsize=13); save(fig, "japan.png")

# 計画だけの輪
fig, axs = plt.subplots(2, 3, figsize=(19.2, 10.8)); fig.subplots_adjust(.01, .05, .99, .87, wspace=.03, hspace=.2)
def panel(ax, title, rings, half, bar):
    c = np.mean(np.array(rings[0][0]), 0); ax.set_xlim(-half * 1.5, half * 1.5); ax.set_ylim(-half, half); ax.set_aspect("equal"); ax.axis("off"); ax.set_facecolor(BG)
    lo = [c[0] - half * 1.6 / 90, c[1] - half * 1.1 / 111, c[0] + half * 1.6 / 90, c[1] + half * 1.1 / 111]
    for g in shapely.intersection(full, shapely.box(*lo)):
        for p in shapely.get_parts(g):
            if p.geom_type == "Polygon": a = km(p.exterior.coords, c); ax.fill(a[:, 0], a[:, 1], color=LAND, lw=0)
    for pts, col, ls, lw, close in rings: a = km(list(pts) + ([pts[0]] if close else []), c); ax.plot(a[:, 0], a[:, 1], color=col, ls=ls, lw=lw, solid_capstyle="round")
    ax.set_title(title, fontsize=18, linespacing=1.35); ax.plot([-half * 1.45, -half * 1.45 + bar], [-half * .92] * 2, color=FG, lw=3); ax.text(-half * 1.45 + bar + half * .04, -half * .92, f"{bar} km" if bar >= 1 else f"{int(bar * 1000)} m", va="center", fontsize=14)
q = lambda k: P[k]["ring"]
panel(axs[0, 0], "東京 エイトライナーとメトロセブン\n73.3 km、約 1.6 兆円 (2000 年の答弁)", [(q("エイトライナーとメトロセブン"), RAIL, "--", 4, 0), (G["山手線"], CH, "-", 3, 1)], 17, 10)
panel(axs[0, 1], "横浜環状鉄道 (鶴見〜元町・中華街)\n中山〜日吉だけ 2008 年に開業", [(q("横浜環状鉄道"), RAIL, "--", 4, 0), (q("横浜環状鉄道")[1:3], CH, "-", 5, 0)], 10, 5)
panel(axs[0, 2], "京都 LRT の大環状線\n22.2 km、約 598 億円 (2005 年の調査)", [(q("京都 LRT 大環状線"), RAIL, "--", 4, 1)], 6, 2)
kb = q("神戸 市営地下鉄"); kk = np.array(kb); i = P["神戸 市営地下鉄"]["split"]
panel(axs[1, 0], "神戸 山手線と海岸線\n2 本ともできたが、輪にはならなかった", [(kb[:i], CH, "-", 4, 0), (kb[i:], "#7BE0A4", "-", 4, 0)], 4.2, 2)
ok = q("岡山 ハレノワ線"); panel(axs[1, 1], "岡山 路面電車のハレノワ線\n新しく約 0.6 km、2029 年度中の開業目標", [(ok, CH, "-", 4, 0), ([ok[-1], ok[0]], RAIL, "--", 5, 0)], .8, .5)
axs[1, 2].axis("off"); axs[1, 2].text(.04, .5, "点線 = まだ無い線\n(経由地に近い、いまの駅や停留場を\n直線で結んだ概略)\n\n実線 = いま走っている線\n(東京の青い輪は山手線)\n\n図ごとに縮尺が違う", transform=axs[1, 2].transAxes, fontsize=19, va="center", linespacing=1.5)
fig.suptitle("計画に書かれた輪", fontsize=30, y=.975); fig.text(.99, .012, SRC + "、地球地図日本 (国土地理院)", ha="right", fontsize=13); save(fig, "plans.png")

# 中と外
fig, ax = plt.subplots(figsize=(16, 9)); fig.subplots_adjust(.03, .2, .98, .86); N = [("山手線", "山手線"), ("大阪環状線", "大阪環状線"), ("名城線", "名城線"), ("大江戸線の輪", "大江戸線の輪の部分")]
for i, (n, t) in enumerate(N):
    for j, v in enumerate([R[n]["density"]] + [R[n]["bands"][f"out{k}"]["density"] for k in (1, 2, 3)]):
        ax.bar(i * 5 + j, v, color=RAIL if j == 0 else CH, alpha=1 - .22 * max(0, j - 1), width=.86); ax.text(i * 5 + j, v + 250, f"{v / 1e4:.2f}万", ha="center", fontsize=15); ax.text(i * 5 + j, -250, ["中", "外\n1 km", "外\n2 km", "外\n3 km"][j], ha="center", va="top", fontsize=14, linespacing=1.15)
    ax.text(i * 5 + 1.5, -2150, t, ha="center", va="top", fontsize=20)
ax.set_xlim(-.8, 18.8); ax.set_ylim(0, 21000); ax.axis("off"); fig.text(.5, .92, "輪の中と、輪の外 1、2、3 km までの帯の人口密度 (1 km² あたりの人、2020 年)", ha="center", fontsize=24)
fig.text(.99, .012, "出典: 2020 年国勢調査 250 m メッシュ (総務省統計局)、国土数値情報 鉄道データ。海や川も面積に入れた", ha="right", fontsize=13); save(fig, "density.png")

# 最大の輪
fig, ax = plt.subplots(figsize=(14, 14)); fig.subplots_adjust(0, .03, 1, .93); draw_land(ax)
for f in [f for f in F if f["properties"]["tag"] == "在来線だけ"][:4]:
    a = np.array(f["geometry"]["coordinates"][0]); b = f["properties"]["km2"] > 1e5; ax.fill(a[:, 0], a[:, 1], color=RAIL if b else CH, alpha=.13, lw=0); ax.plot(a[:, 0], a[:, 1], color=RAIL if b else CH, lw=3)
for t, x, y in (("本州の輪\n約 4,400 km\n国民の約 7 割が中に住む", 134.2, 39.0), ("北海道の輪\n約 1,200 km", 139.3, 43.6), ("四国の輪\n約 680 km", 134.9, 32.4), ("九州の輪\n約 1,100 km", 129.9, 30.9)): ax.text(x, y, t, ha="center", va="center", fontsize=22, linespacing=1.3)
ax.set_xlim(128.6, 146.4); ax.set_ylim(30.2, 45.8); ax.set_aspect(1 / math.cos(math.radians(38))); ax.axis("off"); fig.text(.5, .955, "乗り換えてよいなら、日本でいちばん大きい輪 (在来線だけ)", ha="center", fontsize=26)
fig.text(.98, .012, SRC + "、2020 年国勢調査、地球地図日本 (国土地理院)", ha="right", fontsize=13); save(fig, "largest.png")
