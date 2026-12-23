"""県庁所在地が、県内の人口 1 位の市ではない都道府県を数える (2025 年と 2020 年の国勢調査)。

再現の手順
1. e-Stat の「令和7年国勢調査 人口等基本集計 第1-1表」(2026-09-29 公表の確定値、xlsx) を
   tmp/.cache/capital-not-largest/src/census2025_1-1.xlsx に置く。
2. リポジトリの根で次を実行する。
   systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
     python3 -I projects/_ideas/capital-not-largest/trial/01_rank_by_city.py

2020 年の値は、2025 年 10 月の境界に組み替えたもの。「旧」は 2000 年の市区町村の境界での 2025 年の値。
東京都は都庁のある新宿区を 1 つの区として扱い、数には入れずに別に示す。
"""
import csv
import re
from collections import defaultdict
from pathlib import Path

import openpyxl

ROOT = Path.cwd()
SRC = ROOT / "tmp/.cache/capital-not-largest/src/census2025_1-1.xlsx"
OUT = ROOT / "projects/_ideas/capital-not-largest/trial/out"
CAPITAL = dict(zip(
    [f"{i:02d}" for i in range(1, 48)],
    "札幌市 青森市 盛岡市 仙台市 秋田市 山形市 福島市 水戸市 宇都宮市 前橋市 さいたま市 千葉市 新宿区 横浜市 新潟市 "
    "富山市 金沢市 福井市 甲府市 長野市 岐阜市 静岡市 名古屋市 津市 大津市 京都市 大阪市 神戸市 奈良市 和歌山市 鳥取市 "
    "松江市 岡山市 広島市 山口市 徳島市 高松市 松山市 高知市 福岡市 佐賀市 長崎市 熊本市 大分市 宮崎市 鹿児島市 那覇市".split()))


def load():
    ws = openpyxl.load_workbook(SRC, read_only=True).worksheets[0]
    now, old = defaultdict(list), defaultdict(list)
    for i, r in enumerate(ws.iter_rows(values_only=True)):
        if i < 15 or r[0] == "a":
            continue
        name = r[6].split("_", 1)[1]
        r = list(r)
        r[7], r[10] = (v if isinstance(v, (int, float)) else 0 for v in (r[7], r[10]))
        pref = r[4][:2]
        if r[0] == "9":
            m = re.search(r"旧：(.+?)）", name)
            old[pref].append((r[7], r[10], m.group(1), r[5]))
        elif r[0] == "1" and pref == "13":
            continue  # 特別区部の合計
        elif r[0] in "123" or (r[0] == "0" and pref == "13"):
            now[pref].append((r[7], r[10], name, r[4][3:]))
            if r[1] == r[4] and r[3] == "2000":
                old[pref].append((r[7], r[10], name, r[5]))
    return now, old


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    now, old = load()
    rows = []
    for p, cap in CAPITAL.items():
        for label, k in (("2025", 0), ("2020", 1)):
            rank = sorted((x for x in now[p] if x[k]), key=lambda x: -x[k])
            names = [x[2] for x in rank]
            c = names.index(cap)
            rows.append([p, rank[0][3], label, cap, rank[c][k], c + 1, names[0], rank[0][k], names[1], rank[1][k]])
            if c:
                print(label, rank[0][3], cap, f"{c + 1}位", [(x[2], x[k]) for x in rank[:4]])
    with open(OUT / "rank_by_city.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow("pref_code,pref,year,capital,capital_pop,capital_rank,first,first_pop,second,second_pop".split(","))
        w.writerows(rows)
    print("\n1 位と 2 位が近い県 (2025、県庁が 1 位)")
    close = [(r[4] / r[9], r[1], r[3], r[4], r[8], r[9]) for r in rows if r[2] == "2025" and r[5] == 1]
    for x in sorted(close)[:10]:
        print(f"{x[0]:.2f}", *x[1:])
    print("\n2000 年の市町村の境界で見た 2025 年の人口")
    for p, cap in CAPITAL.items():
        rank = sorted(old[p], key=lambda x: -(x[0] or 0))
        names = [x[2] for x in rank]
        if names and (cap not in names or names.index(cap)):
            print(p, cap, (names.index(cap) + 1) if cap in names else "無し", [(x[2], x[0]) for x in rank[:4]])


if __name__ == "__main__":
    main()
