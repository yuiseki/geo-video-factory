"""戸数の記録が塗り替わる順番の図。再現: python3 projects/_ideas/largest-in-the-orient-danchi/trial/03_timeline.py

横は入居が始まった年、縦は完成時の戸数。数字の出典は research/findings.md の 4 節と 7 節。
"""
from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib import font_manager

for w in ("Regular", "Bold"):
    font_manager.fontManager.addfont(f"/usr/share/fonts/opentype/noto/NotoSansCJK-{w}.ttc")
plt.rcParams["font.family"] = "Noto Sans CJK JP"
R = [("香里", 1958.9, 4881, (-.2, 420, "center")), ("草加松原", 1962.9, 5926, (-.3, 420, "right")),
     ("武里", 1966.3, 6119, (-.2, 450, "center")), ("花見川", 1968.7, 7081, (0, 450, "center")), ("高島平", 1972, 10170, (.2, 430, "left"))]
C = [("常盤平", 1960.3, 4839, (.05, -480, "center")), ("高根台", 1961.6, 4870, (.0, -900, "center"))]
N = [("多摩平", 1958, 2792, (-.1, 330, "center")), ("ひばりが丘", 1959.3, 2714, (.3, -260, "left")),
     ("赤羽台", 1962.1, 3373, (.3, -120, "left")), ("村山 (都営)", 1966, 5260, (.3, -200, "left")), ("みさと", 1973.3, 9867, (.35, -250, "left"))]
H = [("香港 彩虹邨", 1962, 7435, (.0, 330, "center"))]
fig, ax = plt.subplots(figsize=(19.2, 10.8), facecolor="#f4f1ea"); ax.set_facecolor("#f4f1ea")
xs, ys = [r[1] for r in R] + [1980], [r[2] for r in R] + [10170]
ax.step(xs, ys, where="post", color="#c8321e", lw=5, zorder=2)
for L, c, z in ((R, "#c8321e", 5), (N, "#2c4f73", 4), (H, "#2e7d4f", 4), (C, "#d98324", 6)):
    for n, x, y, (dx, dy, ha) in L:
        ax.scatter(x, y, s=260, color=c, edgecolor="white", linewidth=2, zorder=z)
        ax.text(x + dx, y + dy, f"{n}  {y:,}戸", ha=ha, va="center", fontsize=22, color=c, weight="bold")
ax.text(1980, 9350, "この後の更新は\n見つかっていない", ha="right", va="center", fontsize=22, color="#c8321e")
ax.set_xlim(1957, 1980.2); ax.set_ylim(0, 11400); ax.set_xticks(range(1958, 1981, 2))
ax.set_xticklabels([f"{y}年" for y in range(1958, 1981, 2)], fontsize=19); ax.set_yticks(range(0, 12000, 2000))
ax.set_yticklabels([f"{y:,}戸" if y else "0" for y in range(0, 12000, 2000)], fontsize=19)
ax.grid(axis="y", color="#d5cfc0"); [ax.spines[s].set_visible(False) for s in ("top", "right", "left")]
ax.set_title("日本でいちばん大きい団地は、約 10 年で 2 倍の戸数になった", fontsize=30, weight="bold", loc="left", pad=18)
fig.text(.99, .012, "横は入居開始の年、縦は完成時の戸数。だいだい: 香里と競り、数え方で首位が入れ替わる団地", ha="right", fontsize=15, color="#555")
fig.subplots_adjust(.075, .09, .985, .91); fig.savefig(Path(__file__).parent / "out/timeline.png", dpi=100)
