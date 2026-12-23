"""人口 50 万人以上の市と東京 23 区で、地下街の広さを人口で割って比べる。

手順:
  python3 trial/02_cities.py <estat-boundary-2020 の parquet のフォルダ>
入力: trial/malls.csv、2020 年の国勢調査の小地域 (e-Stat、人口の列 JINKO)

比べる条件 (計算の前に決めた):
  1. 対象は、2020 年の国勢調査で人口 50 万人以上の市と、東京 23 区を 1 つにした物
  2. 広さは、国の一覧 (令和5年度末) にある地下街の延べ面積。店の終わった地下街も造った量として入れる
  3. 指標は、人口 1,000 人あたりの延べ面積
  4. 確かめる説は 3 つ。人口が多い街ほど広い。1973 年 7 月の通達の前に、街の中心に地下の駅があった街ほど広い。雪の多い街ほど広い
  5. 雪は、気象庁の平年値 (1991 年から 2020 年) の年の降雪の深さの合計
地下の駅の開業年は findings.md の出典から入れた。
"""
import sys, csv, pathlib, collections, statistics as st
import pyarrow.parquet as pq
H = pathlib.Path(__file__).parent; D = pathlib.Path(sys.argv[1])
P = collections.Counter()
for f in sorted(D.glob("r2ka*.parquet")):
    t = pq.read_table(f, columns=["PREF_NAME", "CITY_NAME", "KEY_CODE", "KIGO_E", "JINKO"]).to_pydict()
    for p, c, j in zip(t["PREF_NAME"], t["CITY_NAME"], t["JINKO"]):
        if not c or not j: continue
        if p == "東京都" and c.endswith("区"): c = "東京23区"
        elif "市" in c and c.endswith("区"): c = c[:c.index("市", 1) + 1]
        P[(p, c)] += int(j)
A = collections.Counter(); N = collections.Counter()
for r in csv.DictReader(open(H / "malls.csv", encoding="utf8")): A[r["city"]] += int(r["area_m2"]); N[r["city"]] += 1
UG = {"東京23区": 1927, "大阪市": 1933, "名古屋市": 1957, "札幌市": 1971, "横浜市": 1972, "神戸市": 1968, "京都市": 1963}
rows = [(c, n, N[c], A[c], A[c] / n * 1000, UG.get(c)) for (p, c), n in P.items() if n >= 500000]
rows.sort(key=lambda r: -r[4])
print("対象", len(rows))
w = csv.writer(open(H / "out" / "cities.csv", "w", encoding="utf8", newline=""))
w.writerow(["city", "pop2020", "malls", "area_m2", "m2_per_1000", "underground_station_before_1973_07"])
for r in rows: print(r[0], r[1], r[2], r[3], round(r[4], 1), r[5]); w.writerow([*r[:4], round(r[4], 1), r[5] or ""])
def rank(v):
    s = sorted(v); return [s.index(x) + (s.count(x) - 1) / 2 for x in v]
print("人口と広さの順位相関", round(st.correlation(rank([r[1] for r in rows]), rank([r[3] for r in rows])), 2))
print("人口と、人口あたりの広さの順位相関", round(st.correlation(rank([r[1] for r in rows]), rank([r[4] for r in rows])), 2))
a = [r for r in rows if r[5]]; b = [r for r in rows if not r[5]]
for n, s in (("前に地下の駅あり", a), ("なし", b)):
    print(n, len(s), "地下街のある街", sum(r[2] > 0 for r in s), "中央値", round(st.median(r[4] for r in s), 1), "最小", round(min(r[4] for r in s), 1), "最大", round(max(r[4] for r in s), 1), "合計", round(sum(r[3] for r in s) / sum(r[1] for r in s) * 1000, 1))
print("地下街の無い街", [(r[0], r[1]) for r in sorted(rows, key=lambda r: -r[1]) if r[2] == 0])
SNOW = {"青森": 567, "旭川": 557, "札幌": 479, "函館": 306, "秋田": 273, "盛岡": 209, "福井": 186, "金沢": 157, "新潟": 139}
for c, s in SNOW.items(): print("雪", c, s, "cm 地下街", N[c + "市"], A[c + "市"])
