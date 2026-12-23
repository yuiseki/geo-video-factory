"""書き写した 2 つの表の検算と、湯沢町の建った年の集計、熱海市との下限の比べ。外の部品は要らない。

research/yuzawa-1998.csv: 湯沢町の郷土の読本「大好き湯沢」の「湯沢町リゾートマンション等の建築状況図」(平成 10 年 4 月 1 日現在) を画像から書き写した。
    棟の名前は載せない。文字の小さい 2 か所 (岩原の 282 と 108) は、小計 4,506 に合う読みを採った。
research/towns-1989.csv: 瀬口 (1995) の表 1 (1989 年末、500 戸以上の 21 市町村) を画像から書き写した。経度と緯度は目安。
実行 (リポジトリの根で):
    systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
      python3 -I projects/_ideas/resort-condo-towns/trial/03_tables.py
"""
import csv
from collections import Counter
from pathlib import Path

R = Path(__file__).resolve().parents[1] / "research"
y = list(csv.DictReader(open(R / "yuzawa-1998.csv")))
t = list(csv.DictReader(open(R / "towns-1989.csv")))
sub, n = Counter(), Counter()
for r in y: sub[r["地区"]] += int(r["戸数"]); n[r["地区"]] += 1
assert sub == {"苗場": 4395, "岩原": 4506, "湯沢・神立": 3649, "中里": 2145}, sub
assert n == {"苗場": 19, "岩原": 19, "湯沢・神立": 14, "中里": 6}, n
total = sum(sub.values()); assert (total, len(y)) == (14695, 58)
assert (sum(int(r["戸数"]) for r in t), sum(int(r["棟数"]) for r in t)) == (41837, 342)
print("2 つの表の合計は、元の合計の欄と一致した")
yr, yb = Counter(), Counter()
for r in y: yr[int(r["完成年"])] += int(r["戸数"]); yb[int(r["完成年"])] += 1
c = 0
for k in sorted(yr): c += yr[k]; print(k, yb[k], "棟", yr[k], "戸 累計", c, f"{c/total:.1%}")
for a, b in ((1975, 1981), (1982, 1985), (1986, 1987), (1988, 1993), (1989, 1990), (1989, 1993)):
    s = sum(v for k, v in yr.items() if a <= k <= b); print(a, b, sum(v for k, v in yb.items() if a <= k <= b), "棟", s, "戸", f"{s/total:.1%}")
print("20 階以上", sum(int(r["階数"]) >= 20 for r in y), "10 階以上", sum(int(r["階数"]) >= 10 for r in y), "1 棟の平均", round(total / 58))
hotel = sum(int(r["戸数"]) for r in y if r["種別"] != "分譲") + 394
low = total - hotel - 1740
print("湯沢町の下限 = 総数 - ホテルとして使う部屋", hotel, "- マンションの住民 1,740 人 (1 人 1 戸とみなす) =", low, "/ 熱海市 住民登録の無い部屋 9707、二次的住宅の共同など 10850")
print("湯沢町の部屋 / 2020 年の世帯", round(total / 3583, 2), " 草津町", round(5500 / 3229, 2))
print("上位 2 つの割合", round((9498 + 8481) / 41837, 3), "全国の 1996 年末での割合", round(12982 / 93810, 3), round((12982 + 10681) / 93810, 3))
