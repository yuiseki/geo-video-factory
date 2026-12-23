"""何で造った土地かの色分けの地図を描く。先に 01_material_map.py を走らせる。
systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- python3 この file
出力: trial/out/material_map.png
"""
from pathlib import Path
import geopandas as gpd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
plt.rcParams["font.family"] = "Noto Sans CJK JP"
H = Path(__file__).resolve(); REPO = H.parents[4]; C = REPO / "tmp/.cache/garbage-land-tokyo-bay"
g = gpd.read_file(C / "out/material.gpkg")
land = gpd.read_file(REPO / "tmp/.cache/edo-coastline-population/out/reclaimed.gpkg", layer="land_now")
COL = {"ごみ 江戸時代 (図B)": "#f2a6a0", "ごみ 昭和初期まで": "#d9574a", "ごみ 昭和の処分場": "#b3261e",
       "ごみ いまの処分場": "#5e0f0b", "浚渫土 砂が主": "#e8d9a0", "浚渫土 粘土が主": "#a9b88a",
       "浚渫土など 砂と粘土がまじる": "#cfc7a8", "工事の土と浚渫土 (いま埋立中)": "#8f9f9a",
       "分からない": "#9aa0a6", "分からない (明治より前)": "#c3c7cb"}
fig = plt.figure(figsize=(14, 15.6), facecolor="white"); a = fig.add_axes([0, 0, 1, .93]); a.set_facecolor("#d5e6ef")
land.plot(ax=a, color="#efefec")
for k, c in COL.items(): g[g.kind == k].plot(ax=a, color=c)
g[g.kind.str.startswith("廃棄物の予定地")].boundary.plot(ax=a, color="#5e0f0b", lw=1.5, ls="--")
a.set_xlim(-10800, 4200); a.set_ylim(-52300, -34000); a.set_aspect("equal"); a.axis("off")
T = [("富岡八幡宮のあたり\n1655年に始まる", -3300, -36350, -8800, -35000), ("塩浜・枝川・豊洲の一部", -2700, -37900, 1300, -36300),
     ("潮見", -1700, -38150, 1300, -37200), ("夢の島\n1957年から", -500, -38800, 1300, -38350), ("若洲\n1965年から", 350, -41800, 1500, -41800),
     ("中央防波堤 内側\n1973年から", -1900, -43500, 1100, -43300), ("中央防波堤 外側\n1977年から", -1300, -44600, 1100, -44900),
     ("羽田沖\n1984年から1991年", -2900, -51000, -3000, -48300), ("新海面処分場\n1998年から", -900, -45700, 1100, -46500)]
for t, x, y, tx, ty in T:
    a.annotate(t, (x, y), (tx, ty), fontsize=17, weight="bold", va="center", bbox=dict(fc="white", ec="none", alpha=.9), arrowprops=dict(arrowstyle="-", lw=1.5))
for t, x, y in [("お台場", -5100, -41500), ("羽田空港", -5000, -49500), ("大井", -6300, -44500), ("葛西", 2400, -39700), ("新木場", 300, -39700), ("晴海", -4600, -38700), ("東京駅", -6700, -36100)]:
    a.text(x, y, t, fontsize=14, ha="center", color="#333")
a.legend(handles=[Patch(fc=c, label=k) for k, c in COL.items()], loc="lower right", fontsize=14, framealpha=.95, title="おもに何で造ったか", title_fontsize=15)
fig.text(.02, .955, "東京都の埋立地は、おもに何で造られたか", fontsize=30, weight="bold")
fig.text(.02, .937, "境はおよその位置。ごみの土地にも、覆いの土や浚渫土が入る。越中島は資料が分かれる (港湾局の図では砂の浚渫土)", fontsize=13)
a.text(-10700, -52200, "出典: 国土交通省国土調査 (土地履歴調査)、東京都港湾局「新版 東京港地盤図」の区分、\n東京二十三区清掃一部事務組合の冊子 (2025)、遠藤 (2004) の区分、\n© OpenStreetMap contributors を加工して作成", fontsize=11, va="bottom", bbox=dict(fc="white", ec="none", alpha=.8))
fig.savefig(H.parent / "out/material_map.png", dpi=80)
