"""確認用の図を 3 枚書く。使い方: python3 09_figures.py <jp-admin の prefectures.parquet があるフォルダ> <出力フォルダ>
offices.png: 四国をまとめる局のある街、1943 年末、1945 年 6 月末、2026 年
population.png: 四国の 4 つの県都の人口 1920 から 2025 年 (国勢調査、1945 年は人口調査。その時の市の範囲)
regions.png: 地方ごとの、人口 1 位の街とほかの街の局の数 (07_regions.py と条文から。そろえるため、警察と公正取引委員会、県ごとの労働局と運輸支局は除き、運輸局を足した)"""
import sys, pandas as pd, geopandas as gpd, shapely, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams["font.family"] = "Noto Sans CJK JP"; BG = "#10131a"; AD, OUT = sys.argv[1:]
geo = gpd.GeoSeries(shapely.from_wkb(pd.read_parquet(f"{AD}/prefectures.parquet").geometry)).simplify(.003)
C = {"高松": (134.047, 34.343, "#36d1ff"), "松山": (132.766, 33.839, "#ffa94d"), "徳島": (134.555, 34.070, "#9be37a"), "高知": (133.531, 33.559, "#d59bff")}
NOTE = {"松山": (0, -24), "高松": (0, 20), "高知": (0, -20)}
P = [("1943年12月", {"松山": ["地方行政協議会", "財務局", "逓信局"]}),
     ("1945年6月", {"高松": ["地方総監府", "財務局", "海運局", "鉄道局"], "松山": ["逓信局"]}),
     ("2026年", {"高松": ["四国を受け持つ局と支局 13"], "松山": ["総合通信局"], "高知": ["森林管理局"]})]
f, ax = plt.subplots(1, 3, figsize=(19.2, 9.4), facecolor=BG)
for a, (t, d) in zip(ax, P):
    geo.plot(ax=a, color="#2a3242", edgecolor="#5a6a80", lw=.7); a.set_xlim(131.9, 134.95); a.set_ylim(32.6, 35.4); a.set_aspect(1.2); a.axis("off")
    a.set_title(t, color="w", fontsize=34, fontweight="bold")
    for k, (x, y, c) in C.items():
        v = d.get(k, []); a.plot(x, y, "o", ms=26 if v else 8, color=c if v else "#8894a6", mec="w")
        up = k == "高松"
        a.annotate(k, (x, y), xytext=(0, 20 if up else -22), textcoords="offset points", color="w", ha="center", va="bottom" if up else "top", fontsize=22, fontweight="bold")
        if v: a.annotate("\n".join(v), (x, y), xytext=(0, 52 if up else -54), textcoords="offset points", color=c, ha="center", va="bottom" if up else "top", fontsize=17, fontweight="bold")
plt.figtext(.99, .02, "境界: デジタル庁 アドレス・ベース・レジストリほか  年表: 愛媛県史、香川県立図書館、四国運輸局  現在: e-Gov 法令", color="#aaa", ha="right", fontsize=13)
plt.tight_layout(rect=(0, .05, 1, .97)); plt.savefig(f"{OUT}/offices.png", dpi=100, facecolor=BG); plt.close()
Y = [1920, 1925, 1930, 1935, 1940, 1945, 1947, 1950, 1955, 1960, 1965, 1970, 1975, 1980, 1985, 1990, 1995, 2000, 2005, 2010, 2015, 2020, 2025]
N = {"松山": [51250, 58292, 82477, 81940, 117534, 117396, 147967, 163859, 213457, 238604, 282651, 322902, 367323, 401703, 426658, 443322, 460968, 473379, 514937, 517231, 514865, 511192, 497067],
     "高松": [46550, 71897, 79906, 86840, 111207, 72656, 101403, 124545, 144812, 228172, 243444, 274367, 298999, 316661, 326999, 329684, 331004, 332865, 337902, 419429, 420748, 417496, 406893],
     "高知": [49329, 65723, 96988, 103405, 106644, 111630, 147120, 161640, 180146, 196288, 217889, 240481, 280962, 300822, 312241, 317069, 321999, 330654, 333484, 343393, 337190, 326545, 309085],
     "徳島": [68457, 74545, 90634, 97021, 119581, 80681, 103320, 121416, 171419, 182782, 193233, 223451, 239281, 249343, 257884, 263356, 268706, 268218, 267833, 264548, 258554, 252391, 240957]}
pd.DataFrame(N, index=Y).rename_axis("年").to_csv(f"{OUT}/population.csv")
f, ax = plt.subplots(1, 2, figsize=(19.2, 9), facecolor=BG, gridspec_kw=dict(width_ratios=[1, 1.4]))
for a, r in zip(ax, (range(0, 9), range(0, 23))):
    a.set_facecolor(BG); e = []
    for k, v in N.items():
        a.plot([Y[i] for i in r], [v[i] / 1e4 for i in r], color=C[k][2], lw=4, marker="o", ms=6); e.append([v[r[-1]] / 1e4, k])
    e.sort(); gap = 1.0 if len(r) < 10 else 2.2; y = -99
    for v, k in e: y = max(v, y + gap); a.text(Y[r[-1]] + (0.8 if len(r) < 10 else 2), y, f"{k} {v:.1f}", color=C[k][2], fontsize=20, fontweight="bold", va="center")
    a.tick_params(colors="w", labelsize=16); [s.set_visible(False) for s in a.spines.values()]; a.grid(color="#333c4c"); a.set_xlim(1918, Y[r[-1]] + (9 if len(r) < 10 else 22))
ax[0].set_title("1920年から1955年 (万人)", color="w", fontsize=26, fontweight="bold"); ax[1].set_title("1920年から2025年 (万人)", color="w", fontsize=26, fontweight="bold")
for x, t in ((1943, "協議会が\n松山に"), (1945, "\n\n高松へ")): ax[0].axvline(x, color="#888", ls=":"); ax[0].text(x + .3 if x == 1945 else x - .3, 21, t, color="w", fontsize=16, va="top", ha="left" if x == 1945 else "right")
plt.figtext(.99, .01, "国勢調査 (1945年は人口調査)。その時の市の範囲", color="#aaa", ha="right", fontsize=13); plt.tight_layout(rect=(0, .03, 1, 1)); plt.savefig(f"{OUT}/population.png", dpi=100, facecolor=BG); plt.close()
G = [("東北", [("仙台", 16, 1), ("秋田", 1, 0)]), ("中部", [("名古屋", 15, 1), ("長野", 1, 0)]), ("中国", [("広島", 14, 1), ("岡山", 2, 0)]), ("四国", [("松山", 1, 1), ("高松", 12, 0), ("高知", 1, 0)]), ("九州", [("福岡", 13, 1), ("熊本", 6, 0)]), ("北陸", [("新潟", 2, 1), ("金沢", 4, 0)])]
f, a = plt.subplots(figsize=(19.2, 9), facecolor=BG); a.set_facecolor(BG)
for i, (g, v) in enumerate(G[::-1]):
    x = 0
    for n, k, top in v:
        a.barh(i, k, left=x, color="#ffa94d" if top else "#36d1ff", edgecolor=BG, lw=3); a.text(x + k / 2, i + (0 if k > 1 else .5), f"{n} {k}", color="#10131a" if k > 1 else "w", ha="center", va="center", fontsize=20, fontweight="bold"); x += k
a.set_yticks(range(len(G)), [g for g, _ in G[::-1]], color="w", fontsize=26, fontweight="bold"); a.set_xticks([]); [s.set_visible(False) for s in a.spines.values()]
a.set_title("地方をまとめる国の局は、どの街にある？ (橙: 人口1位の街  青: ほかの街)", color="w", fontsize=28, fontweight="bold")
plt.tight_layout(); plt.savefig(f"{OUT}/regions.png", dpi=100, facecolor=BG)
