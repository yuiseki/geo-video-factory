"""橋のある島と無い島を分けるものを比べ、2000 年から 2020 年の人口の変化を島ごとに出す。

データ: 03 の classified.parquet、01 の alloc.parquet、平成12年国勢調査 500 m メッシュ (e-Stat 統計GIS T000386、
        1 次メッシュ 151 個の zip を <cache_dir>/mesh2000/ に 1 秒おきに取得)
方法:
  - 比べる島: 自然の島で、橋の有無が分かるもの。橋の無い側は 0.03 km2 以上で人口 1 人以上。
  - 海の幅: gap_km (本土までの直線) と hop_km (島づたいに渡るときに、いちばん広い海)。
  - 2000 年の人口: 500 m メッシュを、2020 年の 250 m メッシュの割り当てと同じ比で面へ分ける。2020 年に人が
    いなくなったメッシュは、同じ 1 km の中で人口がいちばん多い面へ入れ、それも無ければ数えない (数えなかった人数を出す)。
  - 2 つの年のメッシュは按分の誤差を含むので、2000 年に 50 人以上の島だけで変化を比べる。
使い方: 01 と同じ囲みで  python -I trial/04_compare.py <cache_dir> <out_dir>
出力: <out_dir>/scatter.png、<out_dir>/../../research/change_2000_2020.csv
"""
import io
import sys
import zipfile
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score

plt.rcParams["font.family"] = ["Noto Sans CJK JP"]
CACHE, OUT = Path(sys.argv[1]), Path(sys.argv[2])
d = pd.read_parquet(CACHE / "classified.parquet").set_index("poly")
al = pd.read_parquet(CACHE / "alloc.parquet"); al["k5"] = al.k.str[:9]; al["k1"] = al.k.str[:8]
w5 = al.groupby(["k5", "poly"]).p.sum().reset_index(); w5["w"] = w5.p / w5.groupby("k5").p.transform("sum")
w1 = al.groupby(["k1", "poly"]).p.sum().reset_index().sort_values("p").groupby("k1").last().poly
rows = []
for z in sorted((CACHE / "mesh2000").glob("*.zip")):
    with zipfile.ZipFile(z) as f:
        t = pd.read_csv(io.BytesIO(f.read(f.namelist()[0])), encoding="cp932", dtype=str, skiprows=[1])
    rows.append(t.iloc[:, :2].set_axis(["k5", "p0"], axis=1))
m = pd.concat(rows); m["p0"] = pd.to_numeric(m.p0, errors="coerce").fillna(0)
print("2000 年の合計", int(m.p0.sum()))
a = m.merge(w5[["k5", "poly", "w"]], on="k5", how="left")
hit = a[a.poly.notna()]; miss = a[a.poly.isna()].copy(); miss["poly"] = miss.k5.str[:8].map(w1)
p0 = (hit.p0 * hit.w).groupby(hit.poly).sum().add(miss.groupby("poly").p0.sum(), fill_value=0)
print("置き場の無い人口", int(miss[miss.poly.isna()].p0.sum()))
d["pop2000"] = p0.reindex(d.index).fillna(0)
n = d[(d.cls == "bridged") | ((d.cls == "no_bridge") & (d.area_km2 >= .03) & (d["pop"] >= 1))].copy()
n["b"] = n.cls == "bridged"
far = n.hop_km.isna(); n["hop"] = n.hop_km.fillna(99); n["gap"] = n.gap_km.fillna(99)
print("比べる島", len(n), "橋あり", int(n.b.sum()), "人口", n.groupby("b")["pop"].sum().round().to_dict())
print("橋ありの hop の最大", n[n.b].hop.max(), "中央値", n[n.b].hop.median(), "橋なしの中央値", n[~n.b].hop.median())
for lo, hi in ((0, .1), (.1, .3), (.3, .5), (.5, 1), (1, 1.5), (1.5, 5), (5, 100)):
    q = n[(n.hop >= lo) & (n.hop < hi)]; print(f"hop {lo}-{hi} km: 島 {len(q)}, 橋あり {int(q.b.sum())}, 割合 {q.b.mean():.2f}")
q = n[n.hop < 1.5]
for lo, hi in ((1, 30), (30, 100), (100, 300), (300, 1000), (1000, 3000), (3000, 1e6)):
    r = q[(q["pop"] >= lo) & (q["pop"] < hi)]; print(f"hop<1.5 で人口 {lo}-{hi}: 島 {len(r)}, 橋あり {int(r.b.sum())}, 割合 {r.b.mean():.2f}")
X = np.c_[np.log10(q.hop.clip(.003)), np.log10(q["pop"]), np.log10(q.area_km2)]
for nm, c in (("hop", [0]), ("人口", [1]), ("面積", [2]), ("hop+人口", [0, 1]), ("全部", [0, 1, 2])):
    M = LogisticRegression(C=100).fit(X[:, c], q.b); print("AUC (hop<1.5)", nm, round(roc_auc_score(q.b, M.decision_function(X[:, c])), 3), M.coef_.round(2))
M = LogisticRegression(C=100).fit(X[:, :2], q.b); q = q.assign(prob=M.predict_proba(X[:, :2])[:, 1])
cols = ["name", "muni", "pop", "hop", "gap", "prob"]
print("橋があってもよさそうなのに無い"); print(q[~q.b].sort_values("prob", ascending=False)[cols].head(25).round(3).to_string(index=False))
print("橋があるのが意外"); print(q[q.b].sort_values("prob")[cols].head(25).round(3).to_string(index=False))
# 変化
c = n[n.pop2000 >= 50].copy(); c["chg"] = c["pop"] / c.pop2000 - 1
near = c[c.hop < 1.5]
for t, g in (("全部", c), ("hop<1.5", near)):
    s = g.groupby("b")[["pop", "pop2000"]].sum(); s["chg"] = s["pop"] / s["pop2000"] - 1
    print(t, s.round(3).to_dict("index"), "中央値", g.groupby("b").chg.median().round(3).to_dict(), "数", g.b.value_counts().to_dict())
for lo, hi in ((50, 300), (300, 1000), (1000, 1e6)):
    g = near[(near.pop2000 >= lo) & (near.pop2000 < hi)]; print("hop<1.5 2000年人口", lo, hi, g.groupby("b").chg.agg(["median", "size"]).round(3).to_dict("index"))
c[["name", "muni", "b", "pop2000", "pop", "chg", "hop_km", "area_km2"]].sort_values("chg").round(3).to_csv(OUT.parent.parent / "research/change_2000_2020.csv", index=False)
NEW = "気仙沼大島 九島 頭島 鷹島 伊王島 沖之島 古宇利島 豊島(呉市) 角島 下蒲刈島 上蒲刈島 大崎下島 伊良部島 出島 紀伊大島 浜比嘉島".split()
print(c[c.name.isin(NEW)][["name", "pop2000", "pop", "chg"]].round(3).to_string(index=False))
print("増えた橋の島"); print(c[c.b & (c.chg > 0)][["name", "muni", "pop2000", "pop", "chg"]].round(2).to_string(index=False))
# 図
fig, ax = plt.subplots(figsize=(13, 8))
for b, col, lb in ((False, "#888888", "橋の無い島"), (True, "#d62728", "橋で本土とつながった島")):
    g = n[(n.b == b) & (n.hop < 60)]; ax.scatter(g.hop.clip(.005), g["pop"], s=26, c=col, label=f"{lb}", alpha=.75)
for nm in ["淡路島", "天草下島", "大崎上島", "小豆島", "佐渡島", "厳島", "保戸島", "大芝島", "出島", "与島", "九島", "大入島", "古宇利島", "気仙沼大島", "壱岐島", "彦島", "直島", "答志島", "興居島"]:
    g = n[n.name == nm].sort_values("pop").tail(1)
    for _, r in g.iterrows():
        ax.annotate(nm, (max(r.hop, .005), r["pop"]), fontsize=11, xytext=(5, 4), textcoords="offset points")
ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlabel("島づたいに本土へ渡るとき、いちばん広い海 (km)"); ax.set_ylabel("人口 (2020年、人)"); ax.legend(); ax.grid(alpha=.3)
fig.text(.01, .01, "出典: 令和2年国勢調査 (総務省統計局) を加工、© OpenStreetMap contributors", fontsize=9); fig.savefig(OUT / "scatter.png", dpi=90, bbox_inches="tight")
n.reset_index().to_parquet(CACHE / "natural.parquet")
