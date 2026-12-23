"""1976 年度と 2021 年度の土地利用を並べた絵 (駅を中心に 4km 四方)。02_change.py と同じデータを使う。"""
import re
from pathlib import Path
import matplotlib, numpy as np, pandas as pd
matplotlib.use("Agg")
import matplotlib.pyplot as plt
HERE = Path(__file__).resolve().parent
src = (HERE / "02_change.py").read_text().split("def key500")[0]
g = {"__file__": str(HERE / "02_change.py")}; exec(src, g)
plt.rcParams["font.family"] = ["Noto Sans CJK JP"]
t = g["t"].set_index("station")
col = {"田畑": "#e8d98a", "建物": "#c9483b", "森": "#5f8f5a", "水": "#6fa8d6", "ほか": "#cfcfcf"}
def cls(q, y):
    k = {"田畑": list("1234"), "建物": ["7", "8"], "森": ["5"], "水": list("BCDEF")} if y == "76" else {"田畑": ["0100", "0200"], "建物": ["0700"], "森": ["0500"], "水": ["1100", "1400", "1500"]}
    out = np.zeros(len(q) , int) + 4
    for i, n in enumerate(["田畑", "建物", "森", "水"]): out[np.isin(q, k[n])] = i
    return out
names = ["新横浜", "岐阜羽島", "三河安城", "佐久平", "くりこま高原", "新函館北斗"]
fig, ax = plt.subplots(2, 6, figsize=(19.2, 7.2), dpi=100)
a = np.linspace(-2, 2, 160); u, v = np.meshgrid(a, a[::-1])
cm = matplotlib.colors.ListedColormap(list(col.values()))
for i, n in enumerate(names):
    r = t.loc[n]; x = (r.x + u / (111.32 * np.cos(np.radians(r.y)))).ravel(); y = (r.y + v / 110.95).ravel()
    tx, ty = map(np.asarray, g["to_tokyo"].transform(x, y))
    for j, (yr, q) in enumerate((("76", g["landuse"]("76", tx, ty)), ("21", g["landuse"]("21", x, y)))):
        p = ax[j, i]; p.imshow(cls(q, yr).reshape(160, 160), cmap=cm, vmin=-.5, vmax=4.5, extent=[-2, 2, -2, 2])
        p.plot(0, 0, "o", ms=11, mfc="white", mec="black", mew=2); p.axis("off")
        p.set_title(f"{n} ({r.opened} 年開業)\n1976 年度" if j == 0 else "2021 年度", fontsize=15)
fig.legend([plt.Rectangle((0, 0), 1, 1, color=c) for c in col.values()], col, ncol=5, loc="lower center", fontsize=15)
fig.subplots_adjust(.01, .08, .99, .9, .04, .14); fig.savefig(HERE / "out/landuse-1976-2021.png")
