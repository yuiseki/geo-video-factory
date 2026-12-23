"""無人になった島の全国地図と、島の大きさごとの割合の図を PNG にする。

使い方 (リポジトリの根で):
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
    uv run --no-project --with 'numpy<2' --with pandas --with pyarrow --with shapely --with matplotlib \
    python -I projects/_ideas/islands-now-uninhabited/trial/06_map.py <bridged_cache> <一覧 CSV> <出力フォルダ>
入力: <bridged_cache>/{islands,natural}.parquet、research/islands.csv
海岸線: OpenStreetMap (© OpenStreetMap contributors、ODbL)。人口: 令和 2 年国勢調査 (総務省)
"""
import sys
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd
import shapely

matplotlib.use("Agg")
import matplotlib.pyplot as plt

BR, CSV, OUT = map(Path, sys.argv[1:4])
plt.rcParams["font.family"] = ["Noto Sans CJK JP", "IPAexGothic", "sans-serif"]
e = pd.read_csv(CSV)
g = e[e.status == "count"].copy()
g.loc[g.name == "頭切島", ["lon", "lat"]] = [129.35, 34.25]  # 面が無いので、対馬の市の位置で代える
K = [("1959年まで", "#7b3294"), ("1960年代", "#2166ac"), ("1970年代", "#e08214"), ("1980年以降", "#b2182b"), ("幅が10年以上か不明", "#666666")]


def cls(r):
    if pd.isna(r.year_to) or r.year_to - r.year_from >= 10:
        return 4
    return 0 if r.year_to < 1960 else 1 if r.year_to < 1970 else 2 if r.year_to < 1980 else 3


g["k"] = g.apply(cls, axis=1)
print(g.k.value_counts().sort_index().tolist())
R = 6378137.0


def xy(lon, lat):
    return np.radians(lon) * R, np.log(np.tan(np.pi / 4 + np.radians(lat) / 2)) * R


a = pd.read_parquet(BR / "islands.parquet", columns=["wkb", "area_km2"])
a = a[a.area_km2 >= 3]
geo = shapely.simplify(shapely.from_wkb(a.wkb.to_numpy()), 400)


def land(ax, box):
    x0, y0 = xy(*box[:2])
    x1, y1 = xy(*box[2:])
    for p in geo[shapely.intersects(geo, shapely.box(x0, y0, x1, y1))]:
        for q in shapely.get_parts(p):
            ax.fill(*shapely.get_coordinates(shapely.get_exterior_ring(q)).T, fc="#e9e4d8", ec="#b9b19c", lw=.4)
    ax.set(xlim=(x0, x1), ylim=(y0, y1), xticks=[], yticks=[], facecolor="#dfeaf2", aspect="equal")


def dots(ax, s):
    for i, (_, c) in enumerate(K):
        q = g[g.k == i]
        ax.scatter(*xy(q.lon.to_numpy(), q.lat.to_numpy()), s=s, c=c, ec="white", lw=.7, zorder=5)


def label(ax, names, fs):
    for n, (dx, dy) in names.items():
        nm, _, pref = n.partition("/")
        r = g[(g.name == nm) & (g.pref.str.startswith(pref))].iloc[0]
        ax.annotate(nm.split(" (")[0], xy(r.lon, r.lat), xytext=(dx, dy), textcoords="offset points", fontsize=fs, zorder=6, ha="left" if dx > 0 else "right", va="center",
                    arrowprops=dict(arrowstyle="-", lw=.6, color="#555"), bbox=dict(fc="white", ec="none", alpha=.75, pad=.8))


f = plt.figure(figsize=(19.2, 10.8), dpi=100, facecolor="white")
m = f.add_axes([.01, .02, .60, .86])
MB = (128.2, 29.3, 141.2, 36.6)
land(m, MB), dots(m, 60)
label(m, {"八丈小島/": (22, 14), "高島/島根": (-20, 24), "臥蛇島/": (26, 0), "尾島/山口": (-24, 22), "御五神島/": (30, -26)}, 15)
j = f.add_axes([.012, .665, .135, .212])
land(j, (122.5, 23.5, 146.5, 46)), dots(j, 7)
j.set_title("全国", fontsize=14, loc="left", pad=3)
s = f.add_axes([.625, .47, .365, .41])
land(s, (132.1, 33.75, 134.5, 34.85)), dots(s, 70)
s.set_title("瀬戸内海 (拡大)", fontsize=17, loc="left")
label(s, {"四阪島 (家ノ島と美濃島)/": (26, -26), "大黒神島/": (-6, -26), "豊島/愛媛": (24, 20)}, 14)
w = f.add_axes([.625, .02, .19, .40])
land(w, (128.4, 32.05, 130.7, 34.4)), dots(w, 60)
w.set_title("九州の西 (拡大)", fontsize=17, loc="left")
label(w, {"端島/": (-16, -22), "葛島/": (-14, -26)}, 13)
o = f.add_axes([.825, .02, .165, .40])
land(o, (123.4, 23.9, 129.0, 28.6)), dots(o, 60)
o.set_title("沖縄 (拡大)", fontsize=17, loc="left")
label(o, {"硫黄鳥島/": (-14, 14), "具志川島/": (-14, -16)}, 13)
f.text(.01, .945, f"昔は人が住んでいた、いまの無人島 {len(g)} 島", fontsize=31, weight="bold")
f.text(.01, .905, "戦後に人が暮らした記録があり、2020年の国勢調査で0人の自然の島。色は無人になった時期。北海道と東北では、数に入る島を見つけられていない", fontsize=14)
h = [plt.Line2D([], [], marker="o", ls="", ms=11, mfc=c, mec="white", label=f"{n} {int((g.k == i).sum())}島") for i, (n, c) in enumerate(K)]
m.legend(handles=h, loc="lower right", fontsize=16, framealpha=.95)
f.text(.99, .003, "海岸線 © OpenStreetMap contributors", fontsize=9, ha="right")
f.savefig(OUT / "map_gone_islands.png")

# 大きさごとの割合: 橋で本土や大きな島とつながらない自然の島のうち、戦後に無人になった島
n = pd.read_parquet(BR / "natural.parquet")
al = pd.read_parquet(BR / "islands.parquet", columns=["area_km2", "comp_car"])
big = set(al.comp_car[al.area_km2 >= 20])
st = n[(n.cls == "no_bridge") & (n["pop"] >= 1) & ~n.poly.isin(set(e.poly.dropna().astype(int))) & ~n.comp_car.isin(big)]
B, L = [.1, .3, .5, 1, 2, 10], ["0.1〜0.3", "0.3〜0.5", "0.5〜1", "1〜2", "2〜10"]
ga, sa = (np.histogram(x, B)[0] for x in (al.area_km2[g.poly.dropna().astype(int)], st.area_km2))
print("無人", ga.tolist(), "有人", sa.tolist())
f, ax = plt.subplots(figsize=(16, 9), dpi=100, facecolor="white")
p = ga / (ga + sa) * 100
ax.bar(L, p, color="#e08214", width=.66)
for i, v in enumerate(p):
    ax.text(i, v + 1.2, f"{v:.0f}%\n({ga[i]} / {ga[i] + sa[i]}島)", ha="center", fontsize=19)
ax.set_title("小さい島ほど、無人になった割合が大きい", fontsize=28, loc="left", pad=18)
ax.set_xlabel("島の面積 (平方キロメートル)", fontsize=19)
ax.set_ylabel("戦後に無人になった島の割合 (%)", fontsize=17)
ax.set_ylim(0, 75)
ax.tick_params(labelsize=18)
ax.spines[["top", "right"]].set_visible(False)
f.tight_layout()
f.savefig(OUT / "share_by_size.png")
