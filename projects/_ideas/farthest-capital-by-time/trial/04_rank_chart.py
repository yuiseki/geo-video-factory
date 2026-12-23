"""那覇を除く上位候補 4 県の時間の移り変わりを、1 位を赤で描く。再現手順は 01_make_tables.py の冒頭。"""
import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).parent
plt.rcParams["font.family"] = "Noto Sans CJK JP"
YEARS = [1925, 1937, 1961, 1978, 2026]
COL = {"宮崎": "#c8372d", "鹿児島": "#d99a2b", "札幌": "#2f6f9f", "長崎": "#7a7a7a"}
T = {(int(r["year"]), r["capital"]): int(r["minutes"]) for r in csv.DictReader(open(HERE / "times.csv"))}
fig, axs = plt.subplots(1, len(YEARS), figsize=(19, 7), sharex=True)
for ax, y in zip(axs, YEARS):
    v = sorted(((T[y, c], c) for c in COL if (y, c) in T))
    ax.barh([c for _, c in v], [m / 60 for m, _ in v], color=[COL[c] for _, c in v])
    for i, (m, c) in enumerate(v):
        ax.text(m / 60 + 0.5, i, f"{m // 60}:{m % 60:02d}", va="center", fontsize=15)
    ax.set_title("いま" if y == 2026 else f"{y}年", fontsize=22)
    ax.tick_params(axis="y", labelsize=17, length=0)
    ax.set_xlim(0, 46)
    ax.set_xticks([])
    for s in ax.spines.values():
        s.set_visible(False)
fig.suptitle("東京から鉄道と船でかかる時間 (那覇を除く上位の候補、上が長い)", fontsize=22, x=0.02, ha="left")
fig.text(0.02, 0.02, "1978年の札幌と宮崎は、前後の年の時刻を足した見込みを含む。長崎の1978年は調べていない。1937年の宮崎と鹿児島は、資料によって順位が逆になる。", fontsize=13)
fig.tight_layout(rect=(0, 0.05, 1, 0.95))
fig.savefig(HERE / "out" / "rank-years.png", dpi=80)
