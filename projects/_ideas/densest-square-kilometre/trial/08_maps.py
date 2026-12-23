"""確認用の地図 PNG を trial/out/ に出す。

再現の手順: 01、03、07 を流したあと、CACHE、PAST1KM、BND を入れて python3 08_maps.py
  01_national.png    全国の 1 km 升と、都道府県ごとの 1 位 (250 m ずらし)
  02_top_tokyo.png   東京の 250 m 升と、固定の 1 位と、ずらした 1 位から 4 位
  03_moving_top.png  1995〜2020 年の 1 位 (500 m ずらし、どの年も同じ物差し)
  04_two_times.png   勝どき・晴海・月島の同じ場所の、1995 年と 2020 年 (500 m 升)
出典: 総務省統計局「国勢調査」地域メッシュ統計と町丁・字等の境界 (e-Stat) を加工。
"""
import os, re, importlib.util, numpy as np, pandas as pd, geopandas as gpd, duckdb, shapely
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from pathlib import Path
T = Path(__file__).parent; O = T / "out"; O.mkdir(exist_ok=True)
def mod(n):
    s = importlib.util.spec_from_file_location("m" + n[:2], T / n); x = importlib.util.module_from_spec(s); s.loader.exec_module(x); return x
a, h = mod("01_rank2020.py"), mod("07_history.py"); C = os.environ["CACHE"]
plt.rcParams.update({"font.family": "Noto Sans CJK JP", "font.size": 15})
z = np.load(C + "/grid2020.npz"); G = z["G"]; r0, c0 = int(z["r0"]), int(z["c0"])
def towns(p, bb):
    d = duckdb.sql(f"select geometry g from '{os.environ['BND']}/r2ka{p}.parquet' where HCODE='8101'").df()
    g = gpd.GeoSeries(shapely.from_wkb([bytes(x) for x in d.g]), crs=6668); return g.cx[bb[0]:bb[2], bb[1]:bb[3]]
def rect(ax, r, c, n=4, **k): ax.add_patch(Rectangle((100 + c / 320, r / 480), n / 320, n / 480, fill=False, **k))
def frame(ax, bb): ax.set(xlim=(bb[0], bb[2]), ylim=(bb[1], bb[3]), aspect=1 / np.cos(np.radians((bb[1] + bb[3]) / 2)), xticks=[], yticks=[])
def grid(ax, d, n, vmax, alpha=.85):
    k = np.array([(100 + c / 320, r / 480, p) for (r, c), p in d.items()]); o = [shapely.box(x, y, x + n / 320, y + n / 480) for x, y, _ in k]
    gpd.GeoDataFrame({"p": k[:, 2]}, geometry=o).plot("p", ax=ax, cmap="YlOrRd", vmin=0, vmax=vmax, alpha=alpha, lw=0, aspect=None)
SRC = "出典: 国勢調査 地域メッシュ統計 (e-Stat) を加工"
def national():
    m = (-r0) % 4; k = (-c0) % 4; H = G[m:, k:]; H = H[:H.shape[0] // 4 * 4, :H.shape[1] // 4 * 4]; K = H.reshape(H.shape[0] // 4, 4, -1, 4).sum((1, 3))
    i, j = np.nonzero(K); v = K[i, j]; s = np.argsort(v); la = (i[s] * 4 + m + r0 + 2) / 480; lo = 100 + (j[s] * 4 + k + c0 + 2) / 320
    fig, ax = plt.subplots(figsize=(16, 15)); ax.scatter(lo, la, c=np.log10(v[s]), s=.6, cmap="Greys", vmin=-1, vmax=5, lw=0)
    p = pd.read_csv(C + "/pref2020.csv")
    pos = {10: (134.6, 38.6), 7: (142.2, 37.9), 8: (142.2, 37.0), 11: (142.2, 36.3), 12: (142.2, 35.6), 13: (142.2, 34.9), 14: (142.2, 34.2), 24: (138.0, 32.6), 25: (133.0, 37.6), 26: (133.0, 36.9), 27: (136.0, 31.9), 28: (134.2, 31.2), 35: (129.0, 35.6), 40: (127.2, 34.6)}
    capital = dict(enumerate("札幌 青森 盛岡 仙台 秋田 山形 福島 水戸 宇都宮 前橋 さいたま 千葉 区 横浜 新潟 富山 金沢 福井 甲府 長野 岐阜 静岡 名古屋 津市 大津 京都 大阪 神戸 奈良 和歌山 鳥取 松江 岡山 広島 山口 徳島 高松 松山 高知 福岡 佐賀 長崎 熊本 大分 宮崎 鹿児島 那覇".split(), 1))
    other = 0
    for q in p.itertuples():
        x, y = 100 + (q.s_c + 2) / 320, (q.s_r + 2) / 480; non = capital[q.pref] not in q.s_city; other += non
        ax.scatter(x, y, s=q.s_pop / 45, color="#d1495b" if non else "#2b6cb0", alpha=.75, lw=.8, ec="white", zorder=5)
        if q.pref in pos: ax.annotate(f"{re.sub('(?<=市)[^市]+区$', '', q.s_city)} {q.s_pop:,} 人", (x, y), xytext=pos[q.pref], fontsize=15, zorder=6, color="#b02a40" if non else "#1b4f9c", arrowprops=dict(arrowstyle="-", color="#777", lw=.8), bbox=dict(fc="white", ec="none", alpha=.85, pad=1))
    ax.set(xlim=(126.8, 146), ylim=(25.8, 45.7), aspect=1.25, xticks=[], yticks=[]); print("県庁所在地以外", other)
    ax.set_title("都道府県ごとの、人がいちばん多い 1 km 四方 (2020 年)\n赤は県庁所在地でない街", loc="left", fontsize=24); ax.text(.99, .01, SRC, transform=ax.transAxes, ha="right", fontsize=11); fig.savefig(O / "01_national.png", dpi=100, bbox_inches="tight"); plt.close()
def tokyo():
    bb = (139.63, 35.555, 139.90, 35.765); fig, ax = plt.subplots(figsize=(16, 14.5)); r1, r2 = int(bb[1] * 480) - 1, int(bb[3] * 480) + 1; c1, c2 = int((bb[0] - 100) * 320) - 1, int((bb[2] - 100) * 320) + 1
    grid(ax, {(r, c): G[r - r0, c - c0] for r in range(r1, r2) for c in range(c1, c2) if G[r - r0, c - c0] > 0}, 1, 4000)
    for p in ("13", "14"): towns(p, bb).boundary.plot(ax=ax, color="#555", lw=.25, aspect=None)
    f = pd.read_csv(C + "/fixed2020.csv").iloc[0]; s = pd.read_csv(C + "/slide2020.csv")
    rect(ax, f.r, f.c, ec="#1b4f9c", lw=4); ax.annotate(f"区切りを動かさない 1 位\n大森・南大井 {f['pop']:,.0f} 人", (100 + f.c / 320, f.r / 480), xytext=(10, -44), textcoords="offset points", color="#1b4f9c", bbox=dict(fc="white", ec="none", alpha=.8))
    for q, n in zip(s.head(4).itertuples(), ("勝どき・晴海・月島", "西葛西", "千束・入谷", "武蔵小杉")):
        rect(ax, q.r, q.c, ec="black", lw=4); ax.annotate(f"{q.rank} 位 {n}\n{q.pop:,} 人", (100 + q.c / 320, (q.r + 4) / 480), xytext=(-10, 8), textcoords="offset points", bbox=dict(fc="white", ec="none", alpha=.8))
    frame(ax, bb); ax.set_title("区切りを 250 m ずつ動かすと、1 位は大森から勝どきへ (2020 年)", loc="left", fontsize=24); ax.text(.99, .01, SRC, transform=ax.transAxes, ha="right", fontsize=11); fig.savefig(O / "02_top_tokyo.png", dpi=90, bbox_inches="tight"); plt.close()
def moving():
    Y = [("1995", "T000752", 34.6458, 135.5, "大阪市 花園北・萩之茶屋・山王", 34100), ("2000", "T000386", 34.6458, 135.5, "同じ場所", 34193), ("2005", "T000387", 34.6458, 135.5, "同じ場所", 34924),
         ("2010", "T000609", 35.6667, 139.8625, "江戸川区 西葛西", 32292), ("2015", "T000847", 35.7208, 139.7875, "台東区 千束・下谷・入谷", 33289), ("2020", None, 35.7208, 139.7875, "同じ場所", 35498)]
    fig, axs = plt.subplots(2, 3, figsize=(18, 13.4)); b = {}
    for ax, (y, t, la, lo, n, p) in zip(axs.flat, Y):
        bb = (lo - .025, la - .019, lo + .025, la + .019); r, c = round(la * 480) - 2, round((lo - 100) * 320) - 2; P = "27" if lo < 136 else "13"
        if t:
            d = {}
            for q in (("5135", "5235") if P == "27" else ("5339",)) if y != "2015" else (P,):
                for k, v in h.read(f"{C}/estat/{t}/{q}.zip").items(): d[h.rc(k)[:2]] = v
        else: d = {(u, w): int(G[u - r0:u - r0 + 2, w - c0:w - c0 + 2].sum()) for u in range(r - 20, r + 20, 2) for w in range(c - 20, c + 20, 2)}
        assert sum(d.get((r + u, c + w), 0) for u in (0, 2) for w in (0, 2)) == p, (y, p)
        grid(ax, {k: v for k, v in d.items() if abs(k[0] - r) < 24 and abs(k[1] - c) < 24}, 2, 14000)
        if P not in b: b[P] = 1
        towns(P, bb).boundary.plot(ax=ax, color="#555", lw=.4, aspect=None); rect(ax, r, c, ec="black", lw=4); frame(ax, bb); ax.set_title(f"{y} 年  {n}\n{p:,} 人", loc="left", fontsize=17)
    fig.suptitle("1 位の 1 km 四方は、大阪から東京へ、そして東京の中でも動いた", fontsize=26, x=.02, ha="left"); fig.text(.99, .005, SRC + "。どの年も 500 m ずつ動かして探した。町の線は 2020 年", ha="right", fontsize=11)
    fig.subplots_adjust(left=.01, right=.99, top=.88, bottom=.03, hspace=.2, wspace=.04); fig.savefig(O / "03_moving_top.png", dpi=80); plt.close()
def two():
    r, c = 17114, 12726; la, lo = (r + 2) / 480, 100 + (c + 2) / 320; bb = (lo - .021, la - .016, lo + .021, la + .016); fig, axs = plt.subplots(1, 2, figsize=(18, 9.6))
    D = [{h.rc(k)[:2]: v for k, v in h.read(f"{C}/estat/T000752/5339.zip").items()}, {(u, w): int(G[u - r0:u - r0 + 2, w - c0:w - c0 + 2].sum()) for u in range(r - 20, r + 20, 2) for w in range(c - 20, c + 20, 2)}]
    for ax, d, y in zip(axs, D, (1995, 2020)):
        d = {k: v for k, v in d.items() if abs(k[0] - r) < 18 and abs(k[1] - c) < 18 and v > 0}; n = sum(d.get((r + u, c + w), 0) for u in (0, 2) for w in (0, 2)); grid(ax, d, 2, 14000)
        towns("13", bb).boundary.plot(ax=ax, color="#555", lw=.5, aspect=None); rect(ax, r, c, ec="black", lw=4); frame(ax, bb); ax.set_title(f"{y} 年  {n:,} 人", loc="left", fontsize=22)
    fig.suptitle("勝どき・晴海・月島の同じ 1 km 四方は、25 年で約 3 倍になった", fontsize=26, x=.02, ha="left"); fig.text(.99, .005, SRC + "。町の線は 2020 年", ha="right", fontsize=11); fig.tight_layout(rect=(0, .02, 1, .96)); fig.savefig(O / "04_two_times.png", dpi=80); plt.close()
if __name__ == "__main__": national(); tokyo(); moving(); two()
