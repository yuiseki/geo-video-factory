"""都市ごとに、ほかの都道府県に本社がある支店の数と働く人 (経済センサス 2021 の第 20 表)、
高松市と松山市へ通う人の住む県 (国勢調査 2020 の第 4 表) を出す。

再現の手順 (tmp/.cache/takamatsu-matsuyama/estat/ で)
1. e-Stat から statInfId=000040067923 (第 20 表)、000032214438 (香川県)、000032214441 (愛媛県) を取る
   https://www.e-stat.go.jp/stat-search/file-download?statInfId=<番号>&fileKind=0
2. 03_xlsx_filter.py で econ20.tsv、od_kagawa.tsv、od_ehime.tsv を作る
3. リポジトリの根で python3 projects/_ideas/takamatsu-matsuyama/trial/05_branches_and_commute.py
"""
import csv, re
from collections import defaultdict
from pathlib import Path
ROOT = Path.cwd(); E = ROOT / "tmp/.cache/takamatsu-matsuyama/estat"; O = ROOT / "projects/_ideas/takamatsu-matsuyama/trial/out"
num = lambda s: int(s) if re.fullmatch(r"\d+", s) else 0
D = defaultdict(dict)
for l in open(E / "econ20.tsv"):
    c = l.rstrip("\n").split("\t")
    if len(c) < 8 or c[3] != "AR" : continue
    D[c[1].split("_")[1]][c[5]] = (num(c[6]), num(c[7]))
rows = []
for city in "札幌市 仙台市 新潟市 金沢市 富山市 福井市 名古屋市 岡山市 広島市 徳島市 高松市 松山市 高知市 福岡市 熊本市".split():
    d = D.get(city)
    if not d: print("無い", city); continue
    g = lambda k: next((v for kk, v in d.items() if kk.startswith(k + "_")), (0, 0))
    t, br, oth, tky, osk = g("0"), g("3"), g("32"), g("3213"), g("3227")
    rows.append((city, t[0], t[1], oth[0], oth[1], round(oth[0] / t[0] * 100, 1), round(oth[1] / t[1] * 100, 1), tky[0], tky[1], osk[0]))
    print(rows[-1])
with open(O / "branches.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow("市 事業所 従業者 他県本社の支店 その従業者 支店の割合 従業者の割合 東京本社の支店 その従業者 大阪本社の支店".split()); w.writerows(rows)
d = D["高松市"]; e = D["松山市"]
print("高松にある愛媛本社の支店", d.get("3238_（本所の所在地）愛媛県"), "松山にある香川本社の支店", e.get("3237_（本所の所在地）香川県"))
print("本所", d.get("2_本所・本社・本店"), e.get("2_本所・本社・本店"), "同一県内の支所", d.get("31_（本所の所在地）同一都道府県"), e.get("31_（本所の所在地）同一都道府県"))
# 産業の大分類ごとの、他県本社の支店
I = defaultdict(dict)
for l in open(E / "econ20.tsv"):
    c = l.rstrip("\n").split("\t")
    if len(c) > 7 and c[1].endswith(("_高松市", "_松山市")) and c[5].startswith("32_") and re.match(r"^[A-Z]{1,2}$", c[3]) and c[4].split("_")[0] == c[3]:
        I[c[4]][c[1].split("_")[1]] = (num(c[6]), num(c[7]))
for k, v in I.items(): print(k, v)
for f, city in (("od_kagawa.tsv", "高松市"), ("od_ehime.tsv", "松山市")):
    print("==", city, "へ通う人 (15 歳以上の就業者・通学者) の住む所")
    ps, ms = [], []
    for l in open(E / f):
        c = l.rstrip("\n").split("\t")
        if c[0] != "0_総数" or not c[3].endswith("_" + city): continue
        if c[5].startswith(("0_", "01_", "02_", "03_", "04_")) or re.match(r"0\d*_", c[5]):
            if c[8].startswith("00000"): print("  ", c[5], c[8], c[10]); continue
        (ps if re.fullmatch(r"\d\d000_.*", c[8]) else ms).append((num(c[10]), c[8]))
    print("  県:", sorted(ps, reverse=True)[:9]); print("  市町村:", sorted(ms, reverse=True)[:14])
