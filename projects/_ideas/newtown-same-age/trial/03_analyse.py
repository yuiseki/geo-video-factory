"""入居開始の年と、いまの年齢の関係を測る。手順は 01_download.py の冒頭。

使う団地: 「(一部)」の付かない町丁字の 2025 年の人口が 500 人以上、入居開始が 1955 から 2019 年。
世代の山: 団地の年齢別の割合を、全国の割合で割った比が、いちばん大きい 10 歳幅の中央の年齢。
  全国でも多い団塊の世代 (75 から 79 歳) と団塊ジュニア (50 から 54 歳) に引きずられないようにするため。
出力: tmp/.cache/newtown-same-age/{result.parquet, 03_out.txt} (画面にも出す)
"""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[4]
C = ROOT / "tmp/.cache/newtown-same-age"
F = [f"a{i:02d}_2025" for i in range(0, 105, 5)]
FO = [f"a{i:02d}" for i in range(0, 75, 5)] + ["o75"]
MID = np.array([2.5 + 5 * i for i in range(15)] + [82])
pd.set_option("display.width", 220, "display.max_columns", 40, "display.max_rows", 200)


def rate(d, y):
    return 100 * d[f"o65_{y}"] / (d[f"u15_{y}"] + d[f"w_{y}"] + d[f"o65_{y}"])


def mean_old(d, y):
    v = d[[f"{c}_{y}" for c in FO]]
    return (v * MID).sum(axis=1, min_count=16) / v.sum(axis=1, min_count=16)


def spear(a, b):
    k = a.notna() & b.notna()
    return a[k].rank().corr(b[k].rank())


r = pd.read_parquet(C / "danchi.parquet")
t = pd.read_parquet(C / "towns.parquet")
t = t[~t.x]
t.columns = [c + "_2025" if c in ["n", "u15", "w", "o65", "o75", "o85", "sumage", "unk"] + [f[:-5] for f in F] else c for c in t.columns]
nat = t[F].sum()
nat_rate = 100 * t.o65_2025.sum() / t[["u15_2025", "w_2025", "o65_2025"]].sum().sum()
known = lambda d: d.u15_2025 + d.w_2025 + d.o65_2025
print("全国 2025 (葉の町丁字の合計): 65 歳以上 %.1f %%、平均年齢 %.2f" % (nat_rate, t.sumage_2025.sum() / known(t).sum()))

s = r[(r.n_2025 >= 500) & r.open.between(1955, 2019)].copy()
s["yrs"] = 2025 - s.open
s["rate"], s["mean"] = rate(s, 2025), s.sumage_2025 / known(s)
rest = t[~t.danchi].groupby("city5")[["u15_2025", "w_2025", "o65_2025", "sumage_2025"] + [f"{c}_{y}" for y in (2000, 2005, 2010, 2015, 2020) for c in ("u15", "w", "o65", "a00")]].sum()
rr = 100 * rest.o65_2025 / (rest.u15_2025 + rest.w_2025 + rest.o65_2025)
s["rest"] = rr.reindex(s.city5).values
s["rest_mean"] = (rest.sumage_2025 / (rest.u15_2025 + rest.w_2025 + rest.o65_2025)).reindex(s.city5).values
S = s[F].div(s[F].sum(axis=1), axis=0).values
N = (nat / nat.sum()).values
two = lambda a: a[..., :-1] + a[..., 1:]
lq = two(S)[:, :18] / two(N)[:18]          # 95 歳以上は人数が少なく揺れるので使わない
s["peak"] = 5 + 5 * lq.argmax(1)
adult = lq.copy(); adult[:, :5] = 0         # 25 歳以上だけで見た山
s["peak_ad"] = 5 + 5 * adult.argmax(1)
s["peak_lq"] = adult.max(1)
s["mode"] = 2 + 5 * S.argmax(1)
s["born"] = 2025 - s.peak_ad
s["in_age"] = s.peak_ad - s.yrs             # 山の人が、入居開始の年に何歳だったか
s["own"], s["pubr"], s["privr"] = (100 * s[c] / (s[["owned", "pub", "priv", "comp", "room"]].sum(axis=1)) for c in ("owned", "pub", "priv"))

print("\n使う団地", len(s), "人口", int(s.n_2025.sum()), "入居開始の年が分からない団地 (500 人以上)", int(((r.n_2025 >= 500) & r.open.isna()).sum()))
s["g"] = (s.open // 5 * 5).astype(int)
g = s.groupby("g")
tab = pd.DataFrame({"団地": g.size(), "人口": g.n_2025.sum(), "高齢化率_合計": g.apply(lambda d: rate(d.sum(numeric_only=True), 2025)), "中央値": g.rate.median(), "下1/4": g.rate.quantile(.25), "上1/4": g.rate.quantile(.75),
                    "平均年齢": g["mean"].median(), "同じ市の残り": g.rest.median(), "残りより高い割合": g.apply(lambda d: 100 * (d.rate > d.rest).mean()), "山の年齢": g.peak_ad.median(), "入居時の年齢": g.in_age.median(), "最多の階級": g["mode"].median()})
print(tab.round(1).to_string())
pooled = pd.DataFrame({c: two(g[F].sum().div(g[F].sum().sum(axis=1), axis=0).values)[:, i] / two(N)[i] for i, c in enumerate(range(5, 95, 5))}, index=tab.index)
print("\n入居開始の年代ごとの、全国を 1 とした比 (10 歳幅、列は中央の年齢)")
print(pooled.round(2).to_string())
print("年代をまとめた山の年齢 (25 歳以上):", {k: int(pooled.columns[5:][np.argmax(v[5:])]) for k, v in zip(pooled.index, pooled.values)})

print("\n入居開始の年と: 高齢化率 順位相関 %.2f r2 %.2f、平均年齢 %.2f r2 %.2f、山の年齢 %.2f" % (spear(s.open, s.rate), s.open.corr(s.rate) ** 2, spear(s.open, s["mean"]), s.open.corr(s["mean"]) ** 2, spear(s.open, s.peak_ad)))
print("同じ年に開いた団地だけの違い (年の平均からの標準偏差) %.1f、全体の標準偏差 %.1f ポイント" % ((s.rate - s.groupby("open").rate.transform("mean")).std(), s.rate.std()))
k = np.polyfit(s.yrs, s["mean"], 1); print("平均年齢の傾き: 1 年古いと %.2f 歳" % k[0])

for lo, hi in ((20, 30), (25, 45), (22, 40)):
    print(f"山の人が入居開始の年に {lo}〜{hi} 歳だった団地 {100 * s.in_age.between(lo, hi).mean():.0f} %")
q = s[s.yrs.between(5, 55)]
print("入居 5〜55 年の団地: 山が入居時 22〜42 歳 %.0f %% (%d 団地)" % (100 * q.in_age.between(22, 42).mean(), len(q)))
rng = np.random.default_rng(0)
sh = [np.mean(((q.peak_ad.values - rng.permutation(q.yrs.values)) >= 22) & ((q.peak_ad.values - rng.permutation(q.yrs.values)) <= 42)) for _ in range(5)]
pr = []
for _ in range(200):
    d = q.peak_ad.values - rng.permutation(q.yrs.values); pr.append(np.mean((d >= 22) & (d <= 42)))
print("  年を入れ替えた偶然の値 %.0f %%" % (100 * np.mean(pr)))

print("\n40 年以上たった団地 (1985 年までに入居開始)")
o = s[s.open <= 1985].copy()
print(len(o), "高齢化率が全国より低い %.0f %%、同じ市の残りより低い %.0f %%、40 %% 以上 %.0f %%、50 %% 以上 %.0f %%" % (100 * (o.rate < nat_rate).mean(), 100 * (o.rate < o.rest).mean(), 100 * (o.rate >= 40).mean(), 100 * (o.rate >= 50).mean()))

print("\n年のとり方 (2000 年と 2025 年の両方がある団地)")
for y in (2000, 2005, 2010, 2015, 2020):
    s[f"r{y}"], s[f"m{y}"] = rate(s, y), mean_old(s, y)
v = s[[c for c in F]]
s["m2025o"] = (s[F[:15]].values * MID[:15]).sum(1) + s[F[15:]].sum(axis=1) * 82
s["m2025o"] /= s[F].sum(axis=1)
z = s[s.m2000.notna() & (s.n_2000 >= 500)].copy(); z["d"] = z.m2025o - z.m2000
res = t[~t.danchi & t.n_2000.notna()].sum(numeric_only=True)
alln = t.sum(numeric_only=True)
print("団地", len(z), "平均年齢の伸び 中央値 %.1f 歳" % z.d.median(), z.groupby("g").d.agg(["size", "median"]).round(1).T.to_string())
print("伸びが 20 歳以上の団地", int((z.d >= 20).sum()), "0 歳以下", int((z.d <= 0).sum()))
def mo(x, y):
    return sum(x[f"{c}_{y}"] * m for c, m in zip(FO, MID)) / sum(x[f"{c}_{y}"] for c in FO)
m25 = (sum(res[f] * m for f, m in zip(F, list(MID[:15]) + [82] * 6))) / res[F].sum()
print("団地でない町丁字: 2000 年 %.1f 歳 → 2025 年 %.1f 歳、高齢化率 %.1f → %.1f" % (mo(res, 2000), m25, rate(res, 2000), rate(res, 2025)))

print("\n経過年数ごとの高齢化率 (5 回の国勢調査と 2025 年を重ねる、中央値)")
cur = []
for y in (2000, 2005, 2010, 2015, 2020, 2025):
    rc = s.rate if y == 2025 else s[f"r{y}"]
    k = rc.notna() & (s[f"n_{y}"] >= 500)
    cur.append(pd.DataFrame({"y": y, "age": (y - s.open[k]) // 5 * 5, "r": rc[k], "no": s.no[k]}))
cur = pd.concat(cur); print(cur[cur.age.between(0, 65)].pivot_table(index="age", columns="y", values="r", aggfunc="median").round(1).to_string())

print("\n若返った団地: 入居 30 年以上、2010 年か 2015 年より高齢化率が下がった")
w = s[(s.yrs >= 30) & (s.n_2025 >= 1000)].copy()
for y in (2005, 2010, 2015, 2020):
    a = w[w[f"r{y}"].notna()]
    print(y, "年より下がった団地 %d / %d (%.1f %%)" % ((a.rate < a[f"r{y}"]).sum(), len(a), 100 * (a.rate < a[f"r{y}"]).mean()))
w["d10"] = w.rate - w.r2010
cols = ["pref", "city", "name", "open", "ha", "by", "how", "n_2010", "n_2025", "r2000", "r2010", "r2020", "rate", "rest", "mean", "own", "pubr", "privr", "peak_ad"]
print(w[w.n_2010 >= 1000].sort_values("d10")[["d10"] + cols].head(45).round(1).to_string())
print("\n古いのに若い団地 (1980 年までに入居開始、2000 人以上、平均年齢が若い順)")
print(w[(w.open <= 1980) & (w.n_2025 >= 2000)].sort_values("mean")[cols].head(40).round(1).to_string())
print("\n年をとった団地 (2000 人以上)")
print(s[s.n_2025 >= 2000].sort_values("mean", ascending=False)[cols[:7] + ["n_2025", "r2000", "rate", "rest", "mean", "own", "pubr", "peak_ad"]].head(25).round(1).to_string())
print("\n若い団地 (2000 人以上)")
print(s[s.n_2025 >= 2000].sort_values("mean")[cols[:7] + ["n_2025", "rate", "rest", "mean", "own", "peak_ad"]].head(12).round(1).to_string())
print("\n有名な所")
f = r.name.fillna("").str.contains("千里|多摩ニュー|港北ニュー|泉北|高蔵寺|千葉ニュー|ユーカリ|明舞|高島平|光が丘|成田ニュー|竜ヶ崎|北摂|洛西|須磨|西神|松原団地|草加松原|常盤平|真駒内|大麻|泉パーク|つくば|筑波|武蔵野緑町|ひばり") | r.group.fillna("").str.contains("千里|多摩ニュー|港北ニュー|ユーカリ")
x = r[f].merge(s[["no", "rate", "rest", "mean", "peak_ad", "r2000", "r2010", "r2015", "r2020", "own", "pubr", "privr"]], on="no", how="left")
print(x[["pref", "city", "name", "open", "ha", "n_all", "n_full", "n_2000", "n_2025", "r2000", "r2010", "r2020", "rate", "rest", "mean", "own", "pubr", "peak_ad"]].round(1).to_string())
s.to_parquet(C / "result.parquet")

print("\n何が効くか: 1965〜1984 年に入居開始の団地")
b = pd.read_parquet(C / "station.parquet") if (C / "station.parquet").exists() else None
q = s[s.open.between(1965, 1984)].copy()
if b is not None:
    q = q.merge(b, on="no", how="left")
q["lha"] = np.log2(q.ha)
X = ["open", "own", "pubr", "privr", "lha", "rest"] + (["km"] if b is not None else [])
for c in X:
    print(c, "順位相関 %.2f" % spear(q[c], q.rate), "三等分の中央値", q.groupby(pd.qcut(q[c], 3, duplicates="drop"), observed=True).rate.median().round(1).to_dict())
Z = q[["open", "privr", "pubr", "lha", "rest"] + (["km"] if b is not None else [])].copy(); k = Z.notna().all(axis=1) & q.rate.notna()
A = (Z[k] - Z[k].mean()) / Z[k].std(); A["c"] = 1
co, *_ = np.linalg.lstsq(A.values, q.rate[k].values, rcond=None)
pred = A.values @ co
print("重回帰 (標準化した係数、ポイント)", dict(zip(A.columns, co.round(1))), "R2 %.2f" % (1 - ((q.rate[k] - pred) ** 2).sum() / ((q.rate[k] - q.rate[k].mean()) ** 2).sum()), int(k.sum()))
