"""見る図を 4 枚、trial/out/ に描く。引数は小地域の境界 parquet のフォルダ (背景の点に使う)。03b_types.py のあとに流す。"""
import glob, sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[4]
C = ROOT / "tmp/.cache/newtown-same-age"
OUT = Path(__file__).parent / "out"
OUT.mkdir(exist_ok=True)
plt.rcParams.update({"font.family": "Noto Sans CJK JP", "font.size": 20, "axes.spines.top": False, "axes.spines.right": False})
CREDIT = "国土交通省「全国の住宅団地リスト」、総務省統計局「国勢調査」小地域集計 (e-Stat) を加工して作成"
s = pd.read_parquet(C / "result.parquet").merge(pd.read_parquet(C / "station.parquet"), on="no", how="left")
t = pd.read_parquet(C / "towns.parquet"); t = t[~t.x]
F = [f"a{i:02d}" for i in range(0, 95, 5)]
nat = t[F].sum(); nat = nat / nat.sum()


def save(fig, name):
    fig.text(.99, .01, CREDIT, ha="right", fontsize=11, color="#555")
    fig.savefig(OUT / name, dpi=100); plt.close(fig)


# 1. 入居開始の年 × 年齢の、全国に対する倍率
def heat(ax, d, title):
    m = []
    for y in range(1960, 2015, 5):
        v = d[d.open.between(y, y + 4)][[f + "_2025" for f in F]].sum().values
        m.append(v / v.sum() / nat.values)
    im = ax.imshow(np.log2(np.array(m)).T, origin="lower", aspect="auto", cmap="RdBu_r", vmin=-1.3, vmax=1.3)
    ax.set_xticks(range(0, 11, 2), [f"{y}年〜" for y in range(1960, 2015, 10)], fontsize=15); ax.set_yticks(range(0, 19, 2), [f"{i}歳〜" for i in range(0, 95, 10)])
    ax.set_title(title); ax.set_xlabel("入居が始まった年"); return im
fig, ax = plt.subplots(1, 2, figsize=(19.2, 10.8), sharey=True)
heat(ax[0], s[s.privr <= 5], "民営借家が 5% 以下の団地 (428)")
im = heat(ax[1], s[s.privr > 20], "民営借家が 20% より多い団地 (402)")
cb = fig.colorbar(im, ax=ax, ticks=[-1, 0, 1]); cb.ax.set_yticklabels(["全国の半分", "全国と同じ", "全国の 2 倍"])
save(fig, "cohort_line.png")

# 2. 入居からの年数と高齢化率
fig, ax = plt.subplots(figsize=(19.2, 10.8))
for lab, d, c in (("民営借家 5% 以下", s[s.privr <= 5], "#c0392b"), ("民営借家 20% より多い", s[s.privr > 20], "#2471a3")):
    k = []
    for b in (2000, 2005, 2010, 2015, 2020, 2025):
        k.append(pd.DataFrame({"e": (b - d.open) // 5 * 5, "r": d.rate if b == 2025 else d[f"r{b}"]}))
    k = pd.concat(k).dropna(); q = k.groupby("e").r.agg(["median", "size", lambda v: v.quantile(.25), lambda v: v.quantile(.75)]); q = q[(q["size"] >= 10) & (q.index >= 0)]
    ax.plot(q.index + 2, q["median"], lw=5, color=c, label=lab); ax.fill_between(q.index + 2, q.iloc[:, 2], q.iloc[:, 3], color=c, alpha=.15)
    print(lab); print(q.round(1).T.to_string())
ax.axhline(29.5, color="#888", ls="--"); ax.text(1, 30, "2025 年の全国 29.5%", color="#666")
ax.set_xlabel("入居開始からの年数"); ax.set_ylabel("65 歳以上の割合 (%)、線は中央値、帯は真ん中の半分"); ax.legend(frameon=False); save(fig, "aging_curve.png")

# 3. 全国の地図。1965-1984 年に入居が始まった団地を高齢化率で塗る
fig, ax = plt.subplots(1, 3, figsize=(19.2, 10.8)); fig.subplots_adjust(left=.02, right=.98, wspace=.04, top=.9)
g = pd.concat([pd.read_parquet(f, columns=["X_CODE", "Y_CODE"]) for f in sorted(glob.glob(sys.argv[1] + "/*.parquet"))]).astype(float)
z = s[s.open.between(1965, 1984) & s.lon.notna()].sort_values("rate")
for a, (n, x0, x1, y0, y1, m) in zip(ax, (("全国", 128.5, 146, 30.5, 45.7, 18), ("首都圏", 139.0, 140.4, 35.2, 36.15, 60), ("京阪神", 134.9, 136.0, 34.35, 35.1, 70))):
    k = g[g.X_CODE.between(x0, x1) & g.Y_CODE.between(y0, y1)]
    a.scatter(k.X_CODE, k.Y_CODE, s=.4, color="#d5d5d5", lw=0)
    im = a.scatter(z.lon, z.lat, c=z.rate, cmap="RdYlBu_r", vmin=10, vmax=50, s=m, edgecolor="k", lw=.3)
    a.set_xlim(x0, x1); a.set_ylim(y0, y1); a.set_aspect(1.22); a.set_title(n); a.axis("off")
fig.suptitle("1965〜1984 年に入居が始まった団地の、2025 年の 65 歳以上の割合"); fig.colorbar(im, ax=ax, orientation="horizontal", fraction=.04, pad=.04, label="%")
save(fig, "map_same_age.png")

# 4. 同じ市で、ほぼ同じころに始まった 2 つの団地
fig, ax = plt.subplots(figsize=(19.2, 10.8))
for no, lab, c in ((r"^山陽$", "山陽団地", "#c0392b"), ("岡山東ネオポリス", "桜が丘西", "#e59866"), ("桜ヶ丘東", "桜が丘東", "#2471a3")):
    x = s[s.city.str.contains("赤磐") & s.name.str.contains(no)].iloc[0]; Y = [2000, 2005, 2010, 2015, 2020, 2025]
    ax.plot(Y, [x[f"r{y}"] if y < 2025 else x.rate for y in Y], "o-", lw=5, ms=12, color=c, label=lab)
ax.set_ylim(0, 60); ax.set_ylabel("65 歳以上の割合 (%)"); ax.set_title("岡山県赤磐市の 3 つの団地"); ax.legend(frameon=False); save(fig, "akaiwa.png")
