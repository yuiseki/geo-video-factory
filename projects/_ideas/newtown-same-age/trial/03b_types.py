"""年をとる街、年をとらない街、若返る街を分ける。03_analyse.py のあとに流す。

出力は画面。作り方の分類:
  まとめて造成して売った団地 = 開発許可、旧住造法、公的一般、新住、一団地
  区画整理 = 地主の土地を整え直し、地主がそれぞれの時期に家や賃貸を建てる
"""
from pathlib import Path
import re
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[4]
C = ROOT / "tmp/.cache/newtown-same-age"
pd.set_option("display.width", 220, "display.max_columns", 40, "display.max_rows", 200)
s = pd.read_parquet(C / "result.parquet").merge(pd.read_parquet(C / "station.parquet"), on="no", how="left")
t = pd.read_parquet(C / "towns.parquet").set_index("key")
t = t[~t.x]
r = pd.read_parquet(C / "danchi.parquet")
FO = [f"a{i:02d}" for i in range(0, 75, 5)]
F = [f"a{i:02d}" for i in range(0, 105, 5)]

d = t[t.danchi]
o = t[~t.danchi]
rt = lambda x: 100 * x.o65.sum() / (x.u15 + x.w + x.o65).sum()
print("1. リストに載る町丁字 (一部を含む) %d 人、高齢化率 %.1f。載らない町丁字 %d 人、%.1f" % (d.n.sum(), rt(d), o.n.sum(), rt(o)))
full = set(k for ks in r["keys"].dropna() for k in ks.split(","))
f = t[t.index.isin(full)]
print("   全体が団地の町丁字だけ %d 人、%.1f" % (f.n.sum(), rt(f)))

s["lot"] = np.where(s.how.fillna("").str.contains("区画整理"), "区画整理", np.where(s.how.fillna("").str.contains("開発許可|旧住造法|公的一般|新住|一団地"), "まとめて造成", "不明ほか"))
print("\n2. 作り方と、入居開始の年との関係 (1955-2019 年)")
for k, g in s.groupby("lot"):
    c = np.corrcoef(g.open, g.rate)[0, 1] ** 2
    q = g[g.yrs.between(5, 55)]
    print(k, len(g), "r2 %.2f" % c, "順位相関 %.2f" % g.open.rank().corr(g.rate.rank()), "山が入居時 22-42 歳 %.0f%%" % (100 * q.in_age.between(22, 42).mean()), "民営借家の中央値 %.0f%%" % g.privr.median())
s["pt"] = pd.cut(s.privr, [-1, 5, 20, 101], labels=["民営借家 5% 以下", "5-20%", "20% より多い"])
for k, g in s.groupby("pt", observed=True):
    q = g[g.yrs.between(5, 55)]
    print(k, len(g), "r2 %.2f" % np.corrcoef(g.open, g.rate)[0, 1] ** 2, "山が入居時 22-42 歳 %.0f%% (%d)" % (100 * q.in_age.between(22, 42).mean(), len(q)))
print(s.pivot_table(index="g", columns="pt", values="rate", aggfunc=["median", "size"], observed=True).round(1).to_string())
print("山の年齢の中央値", s.pivot_table(index="g", columns="pt", values="peak_ad", aggfunc="median", observed=True).to_string())

print("\n3. 5 年間の高齢化率の増え方 (ポイント、中央値と、下がった割合)。入居からの年数は期間の始め")
p = []
for a, b in ((2000, 2005), (2005, 2010), (2010, 2015), (2015, 2020), (2020, 2025)):
    rb = s.rate if b == 2025 else s[f"r{b}"]
    p.append(pd.DataFrame({"no": s.no, "a": a, "age": (a - s.open) // 5 * 5, "d": rb - s[f"r{a}"], "pt": s["pt"], "r0": s[f"r{a}"]}))
p = pd.concat(p).dropna(subset=["d"])
p = p[p.age.between(0, 60)]
print(p.groupby("age").d.agg(["size", "median", lambda x: 100 * (x < 0).mean()]).round(1).to_string())
q = p[p.pt == "民営借家 5% 以下"]
print("持ち家か公的な借家が中心の団地だけ"); print(q.groupby("age").d.agg(["size", "median", lambda x: 100 * (x < 0).mean()]).round(1).to_string())

print("\n4. 2020 → 2025 年に高齢化率が下がった割合 (入居の年代ごと、2 ポイント以上の低下も)")
s["d5"] = s.rate - s.r2020
x = s[s.d5.notna()]
print(x.groupby("g").d5.agg(["size", "median", lambda v: 100 * (v < 0).mean(), lambda v: 100 * (v <= -2).mean()]).round(1).to_string())
x = s[(s.open <= 1975) & s.d5.notna()]
print("1975 年までの団地", len(x), "下がった %.0f %%" % (100 * (x.d5 < 0).mean()), "平均年齢の概算も下がった %.0f %%" % (100 * (x.m2025o < x.m2020).mean()))

print("\n5. 戸建ての持ち家が中心 (持ち家 85% 以上) なのに若返った団地: 2010 年から 2025 年。25-44 歳の出入りも")
y = s[(s.own >= 85) & (s.open <= 1985) & (s.n_2010 >= 1000)].copy()
y["d15"] = y.rate - y.r2010
y["net"] = 100 * (y[["a25_2025", "a30_2025", "a35_2025", "a40_2025"]].sum(axis=1) / y[["a10_2010", "a15_2010", "a20_2010", "a25_2010"]].sum(axis=1) - 1)
y["kids"] = 100 * y.u15_2025 / (y.u15_2025 + y.w_2025 + y.o65_2025); y["kids10"] = 100 * y.u15_2010 / (y.u15_2010 + y.w_2010 + y.o65_2010)
print("対象", len(y), "下がった", int((y.d15 < 0).sum()), "5 ポイント以上上がった", int((y.d15 > 5).sum()))
print(y.sort_values("d15")[["pref", "city", "name", "open", "ha", "n_2000", "n_2010", "n_2025", "r2000", "r2010", "r2015", "r2020", "rate", "kids10", "kids", "net", "own", "km", "d15"]].head(24).round(1).to_string())

print("\n6. 駅までの距離 (1965-1984 年に入居開始)")
z = s[s.open.between(1965, 1984) & s.km.notna()]
print(z.groupby(pd.cut(z.km, [0, 1, 2, 3, 5, 50])).agg(n=("no", "size"), rate=("rate", "median"), priv=("privr", "median")).round(1).to_string())
z = z[z.privr <= 5]; print("民営借家 5% 以下だけ"); print(z.groupby(pd.cut(z.km, [0, 1, 2, 3, 5, 50])).agg(n=("no", "size"), rate=("rate", "median")).round(1).to_string())
A = s[s.open.between(1965, 1984)][["privr", "km", "rate", "pubr", "open"]].dropna()
M = np.c_[(A[["privr", "km", "pubr", "open"]] - A[["privr", "km", "pubr", "open"]].mean()) / A[["privr", "km", "pubr", "open"]].std(), np.ones(len(A))]
co, *_ = np.linalg.lstsq(M, A.rate, rcond=None); print("重回帰 privr, km, pubr, open:", co.round(1), "R2 %.2f" % (1 - ((A.rate - M @ co) ** 2).sum() / ((A.rate - A.rate.mean()) ** 2).sum()))

print("\n7. 町丁字ごと")
def show(pref, pat, city=None, n=60):
    g = t[(t.pref == pref) & t.town.str.contains(pat) & (t.city.str.contains(city) if city else True) & (t.n > 0)]
    print(pd.DataFrame({"町": g.city + g.town, "人口": g.n, "2000": (100 * g.o65_2000 / (g.u15_2000 + g.w_2000 + g.o65_2000)).round(1), "2010": (100 * g.o65_2010 / (g.u15_2010 + g.w_2010 + g.o65_2010)).round(1), "2020": (100 * g.o65_2020 / (g.u15_2020 + g.w_2020 + g.o65_2020)).round(1), "2025": (100 * g.o65 / (g.u15 + g.w + g.o65)).round(1), "平均年齢": g["mean"].round(1)}).head(n).to_string(index=False))
    print("計 %d 人 %.1f %% 平均 %.1f 歳" % (g.n.sum(), rt(g), g.sumage.sum() / (g.u15 + g.w + g.o65).sum()))
show(12, "ユーカリが丘|宮ノ台|宮の台|青菅|井野|上座|小竹|西ユーカリ", "佐倉")
show(13, "^諏訪|^永山|^聖ヶ丘|^馬引沢", "多摩市")
show(27, "佐竹台|高野台|津雲台|古江台|藤白台|青山台|桃山台|竹見台", "吹田")
show(27, "新千里", "豊中")
show(13, "高島平", "板橋")
show(13, "ひばりが丘|ひばりヶ丘", None)

print("\n8. 同じ団地の中の町丁字の平均年齢の差 (それぞれ 500 人以上)")
out = []
for q in r.dropna(subset=["keys"]).itertuples():
    g = t.reindex(q.keys.split(",")).dropna(subset=["n"]); g = g[g.n >= 500]
    if len(g) >= 2:
        a, b = g["mean"].idxmax(), g["mean"].idxmin()
        out.append((g["mean"].max() - g["mean"].min(), q.pref, q.name, q.open, g.town[a], g["mean"][a], g.town[b], g["mean"][b]))
print(pd.DataFrame(out, columns=["差", "県", "団地", "年", "年上", "歳", "若い", "歳2"]).sort_values("差", ascending=False).head(20).round(1).to_string())

print("\n9. 民営借家の割合で分けた 3 つの群")
rng = np.random.default_rng(0)
for k, g in s.groupby("pt", observed=True):
    q = g[g.yrs.between(5, 55)]
    ch = np.mean([((q.peak_ad.values - rng.permutation(q.yrs.values) >= 22) & (q.peak_ad.values - rng.permutation(q.yrs.values) <= 42)).mean() if False else (lambda v: ((v >= 22) & (v <= 42)).mean())(q.peak_ad.values - rng.permutation(q.yrs.values)) for _ in range(300)])
    old = g[g.open.between(1960, 1984)]
    z = g[g.m2000.notna() & (g.n_2000 >= 500)]
    print(k, "偶然なら %.0f%%" % (100 * ch), "| 1960-84 年の団地 %d、高齢化率の中央値 %.1f、同じ市の残りより高い %.0f%%、全国より低い %.0f%%" % (len(old), old.rate.median(), 100 * (old.rate > old.rest).mean(), 100 * (old.rate < 29.5).mean()),
          "| 2000→2025 年の平均年齢の伸び (概算)", (z.m2025o - z.m2000).groupby(z.g).median().round(1).to_dict())
q = s[(s.pt == "民営借家 5% 以下")]
print("入居時の年齢 (山の中央) の中央値", q.groupby("g").in_age.median().to_dict())
B = q[q.open.between(1970, 1984)]
import itertools
sh = B[F_ := [f"a{i:02d}_2025" for i in range(0, 105, 5)]].sum(); sh = 100 * sh / sh.sum(); nt = t[F].sum(); nt = 100 * nt / nt.sum()
print("1970-84 年、民営借家 5% 以下の団地の年齢の割合と全国 (%)"); print(pd.DataFrame({"団地": sh.values, "全国": nt.values, "比": sh.values / nt.values}, index=F).round(2).T.to_string())
print("\n10. あとから埋まった街: 1985 年までに入居開始、2000 年の人口が 2025 年の 7 割より少ない (2000 年に 100 人以上)")
v = s[(s.open <= 1985) & (s.n_2000 >= 100) & (s.n_2000 < .7 * s.n_2025) & (s.n_2025 >= 1000)]
print(len(v), "中央値 %.1f" % v.rate.median()); print(v.sort_values("rate")[["pref", "city", "name", "open", "how", "n_2000", "n_2010", "n_2025", "r2000", "rate", "rest", "own", "privr"]].head(16).round(1).to_string())
g = t[(t.pref == 1) & t.city.str.contains("南幌") & (t.n > 0)]
print(pd.DataFrame({"町": g.town, "人口": g.n, "2000人口": g.n_2000, "2020人口": g.n_2020, "率": 100 * g.o65 / (g.u15 + g.w + g.o65), "平均": g["mean"], "団地": g.danchi}).round(1).to_string(index=False))
print("\n11. 5 年間の人口の変化が 10 % 以内の団地だけで見た、高齢化率の増え方 (大きな建て替えや増築を除く)")
p2 = []
for a, b in ((2000, 2005), (2005, 2010), (2010, 2015), (2015, 2020), (2020, 2025)):
    rb = s.rate if b == 2025 else s[f"r{b}"]
    k = (s[f"n_{b}"] / s[f"n_{a}"] - 1).abs() <= .1
    p2.append(pd.DataFrame({"age": (a - s.open[k]) // 5 * 5, "d": rb[k] - s[f"r{a}"][k], "pt": s["pt"][k]}))
p2 = pd.concat(p2).dropna(); p2 = p2[p2.age.between(0, 60)]
print(p2[p2.pt == "民営借家 5% 以下"].groupby("age").d.agg(["size", "median", lambda x: 100 * (x < 0).mean()]).round(1).T.to_string())

print("\n12. 赤磐市の 2 つの団地と、ユーカリが丘の内訳")
cols = ["pref", "city", "name", "open", "by", "n_2000", "n_2010", "n_2025", "r2000", "r2010", "rate", "rest", "mean", "own", "privr", "pubr"]
print(s[s.city.str.contains("赤磐")][[c for c in cols if c in s]].round(1).to_string())
show(33, "山陽|桜が丘", "赤磐")
show(12, "ユーカリが丘|宮ノ台", "佐倉"); show(12, "^ユーカリが丘", "佐倉"); show(12, "西ユーカリが丘", "佐倉")
print("\n13. 同じ年に入居が始まった団地どうしの差 (1000 人以上、全国の高齢化率 29.5)")
for y in (1970, 1972, 1975, 1980):
    g = s[(s.open == y) & (s.n_2025 >= 1000)].sort_values("rate")
    print(y, len(g), "最小", round(g.rate.min(), 1), "最大", round(g.rate.max(), 1), "| 若い", ", ".join(f"{a}{b} {c:.0f}% 民借{d:.0f}" for a, b, c, d in g[["city", "name", "rate", "privr"]].head(4).values), "| 高い", ", ".join(f"{a}{b} {c:.0f}% 民借{d:.0f}" for a, b, c, d in g[["city", "name", "rate", "privr"]].tail(4).values))
