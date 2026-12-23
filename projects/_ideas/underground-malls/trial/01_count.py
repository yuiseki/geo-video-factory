"""日本の地下街を、国土交通省の一覧の行をそのまま 1 か所として数える。

手順:
  python3 trial/01_count.py
入力: trial/malls.csv (国土交通省「地下街の耐震対策状況について」令和5年度末の 77 行。
  開業年月は国土交通省の 2013 年 3 月の一覧、無い物は二次資料。面積は出典の列に書いた)
出力: trial/out/opening_years.png と、標準出力の集計

数え方 (計算の前に決めた):
  1. 国の一覧の 1 行を 1 か所とする。つながっていても行が分かれていれば別に数える
  2. 開業年は最初に開いた年。増築と再開は新しい開業に数えない
  3. 大きい地下街は延べ面積 10,000 平方メートル以上とする
  4. 面積は今の延べ面積で、駐車場と通路を含む。増築した分も最初の年に入る
"""
import csv, collections, pathlib
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
H = pathlib.Path(__file__).parent
plt.rcParams["font.family"] = "Noto Sans CJK JP"
R = list(csv.DictReader(open(H / "malls.csv", encoding="utf8")))
for r in R:
    r["y"] = int(r["open_ym"][:4]); r["a"] = int(r["area_m2"]); r["ym"] = r["open_ym"]
print("一覧の行", len(R), "面積の合計", sum(r["a"] for r in R))
g = collections.Counter(); 
for r in R: g[r["grade"]] += r["a"]
print("面積の出典の確かさ", dict(g))
print("状態", collections.Counter(r["status"] for r in R))
def per(lo, hi, f=lambda r: True):
    s = [r for r in R if lo <= r["ym"] < hi and f(r)]
    return len(s), sum(r["a"] for r in s), sum(r["a"] >= 10000 for r in s)
for lo, hi, n in [("1950","1973-08","通達より前"),("1973-08","2001-06","通達から廃止まで"),("2001-06","2027","廃止の後")]:
    c = per(lo, hi); print(n, "か所", c[0], "面積", c[1], "平均", round(c[1]/c[0]), "1万平方メートル以上", c[2])
for d in range(1950, 2020, 10):
    c = per(str(d), str(d+10)); print(d, "年代", c)
for d in range(1955, 2020, 5):
    print(d, "から5年", per(str(d), str(d+5)))
print("1年でいちばん多い", collections.Counter(r["y"] for r in R).most_common(5))
big = sorted((r for r in R if r["a"] >= 10000), key=lambda r: r["ym"])
print("1万以上", len(big), "いちばん新しい", [(r["name"], r["ym"], r["a"]) for r in big[-6:]])
print("面積の上位", [(r["name"], r["a"]) for r in sorted(R, key=lambda r: -r["a"])[:8]])
print("新しい順", [(r["name"], r["ym"], r["a"]) for r in sorted(R, key=lambda r: r["ym"])[-14:]])
print("1973-08 から 2001-05", [(r["name"], r["ym"], r["a"]) for r in sorted(R, key=lambda r: r["ym"]) if "1973-08" <= r["ym"] < "2001-06"])
for k, n in [("parking","駐車場"),("subway","地下鉄か地下の駅"),("stall","露店"),("traffic","混雑")]:
    s = [r for r in R if r[k] == "1"]; print("きっかけ", n, len(s), sum(r["a"] for r in s))
s = [r for r in R if all(r[k] == "0" for k in ("parking","subway","stall","traffic"))]; print("きっかけを確かめていない", len(s))
C = collections.defaultdict(lambda: [0, 0])
for r in R: C[r["city"]][0] += 1; C[r["city"]][1] += r["a"]
print("街の数", len(C)); 
for c, v in sorted(C.items(), key=lambda x: -x[1][1]): print(" ", c, v)
t = sum(r["a"] for r in R); print("上位3つの割合", sum(C[c][1] for c in ("東京23区","大阪市","名古屋市"))/t, sum(C[c][0] for c in ("東京23区","大阪市","名古屋市")))
snow = ("札幌市","盛岡市","新潟市","高岡市"); print("豪雪地帯の市の割合", sum(C[c][1] for c in snow)/t, sum(C[c][0] for c in snow))

fig, ax = plt.subplots(2, 1, figsize=(16, 9), sharex=True, dpi=110)
Y = range(1955, 2027)
B = [sum(1 for r in R if r["y"] == y and r["a"] >= 10000) for y in Y]; S = [sum(1 for r in R if r["y"] == y and r["a"] < 10000) for y in Y]
ax[0].bar(Y, B, color="#c2410c", label="1万平方メートル以上"); ax[0].bar(Y, S, bottom=B, color="#94a3b8", label="1万平方メートル未満")
ax[0].set_ylabel("開業した数 (か所)", fontsize=15); ax[0].legend(fontsize=14, loc="upper right", frameon=False)
ax[0].set_ylim(0, 11)
ax[1].bar(Y, [sum(r["a"] for r in R if r["y"] == y)/10000 for y in Y], color="#c2410c")
ax[1].set_ylabel("開業した地下街の今の広さ\n(万平方メートル)", fontsize=15)
for a in ax:
    a.tick_params(labelsize=14); a.spines[["top","right"]].set_visible(False)
    for x in (1973.58, 2001.42): a.axvline(x, color="#1e293b", lw=1.5, ls="--")
ax[0].text(1973.9, 9.7, "1973年7月 国の通達", fontsize=14); ax[0].text(2001.7, 7.2, "2001年6月 通達を廃止", fontsize=14)
fig.suptitle("日本の地下街77か所は、いつ開業したか", fontsize=22)
fig.text(0.01, 0.01, "出典: 国土交通省の地下街の一覧 (2013年3月、令和5年度末)、東京都、名古屋市、大阪市、新潟市、ほかの面積は二次資料。増築と再開は最初の開業年に入れた", fontsize=11)
fig.tight_layout(rect=(0, .03, 1, .97)); (H/"out").mkdir(exist_ok=True); fig.savefig(H/"out"/"opening_years.png")
