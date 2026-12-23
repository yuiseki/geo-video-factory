"""県内 1 位の市が県の人口に占める割合を、1920 年から 2025 年まで 47 都道府県で並べる。

再現の手順
1. e-Stat「国勢調査 時系列データ 男女別人口及び人口性比 全国，都道府県（大正9年～令和2年）」(statInfId 000001085925) を
   tmp/.cache/yamaguchi-no-big-city/src/ts_pref.xlsx に置く。openpyxl では読めない形式なので、LibreOffice で古い xls に直す。
   soffice --headless --convert-to xls:"MS Excel 97" --outdir conv ts_pref.xlsx
2. projects/_ideas/capital-not-largest/trial/out/history.csv (その年の境界での県内 1 位の市) を使う。元はウィキペディアの表で、
   下調べ用。画面に出す値は国勢調査の報告書で確かめ直す。
3. 01_top_city_share.py を先に動かす。
4. リポジトリの根で、01 と同じ systemd-run の囲みで python3 -I このファイル を実行する (xlrd が要る)。
   1947 年は県の人口がこの表に無いので飛ばす。
"""
import csv
import re
from collections import defaultdict
from pathlib import Path

import xlrd

ROOT = Path.cwd()
IDEA = ROOT / "projects/_ideas/yamaguchi-no-big-city/trial/out"


def main():
    sheet = xlrd.open_workbook(ROOT / "tmp/.cache/yamaguchi-no-big-city/src/conv/ts_pref.xls").sheet_by_index(0)
    head, pop = sheet.row_values(6), {}
    for i in range(11, sheet.nrows):
        r = sheet.row_values(i)
        m = re.match(r"\d\d000_(\D+?[都道府県])$", str(r[0]))
        for j, h in enumerate(head):
            y = re.match(r"(\d{4})年", str(h))
            if m and y and isinstance(r[j], float):
                pop[(int(y.group(1)), m.group(1))] = int(r[j])
    print("読めた数", len(pop), sorted({y for y, _ in pop}))
    for r in csv.DictReader(open(IDEA / "top_city_share.csv")):
        pop[(2025, r["pref"])] = int(r["pop"])
    by = defaultdict(list)
    for r in csv.DictReader(open(ROOT / "projects/_ideas/capital-not-largest/trial/out/history.csv")):
        y, p = int(r["year"]), r["pref"]
        if (y, p) not in pop or p == "東京都":
            continue
        by[y].append((int(r["first_pop"]) / pop[(y, p)], p, r["first"], int(r["first_pop"]), pop[(y, p)]))
    out = []
    for y, v in sorted(by.items()):
        v.sort()
        i = [x[1] for x in v].index("山口県")
        s, _, f, fp, pp = v[i]
        over = [x for x in v if x[4] >= 1_000_000]
        k = sorted(over, key=lambda x: x[3])
        rank_big = [x[1] for x in k].index("山口県") + 1
        fr = sorted(v, key=lambda x: -x[3])
        r_first = [x[1] for x in fr].index("山口県") + 1
        med = v[len(v) // 2][0]
        print(y, f"山口県 {pp:,} {f} {fp:,} 割合 {s:.1%} 小さい順 {i + 1}/{len(v)} 中央値 {med:.1%} | 1 位の市の大きさ {r_first} 位 | "
              f"100万人以上の {len(over)} 県で 1 位の市が小さい順 {rank_big}", [f"{x[1]}{x[0]:.1%}" for x in v[:4]])
        out.append([y, pp, f, fp, round(s, 4), i + 1, len(v), round(med, 4), r_first, rank_big, len(over)])
    with open(IDEA / "history_share.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow("year,pref_pop,first,first_pop,share,rank_small,n,median_share,first_city_rank,rank_small_over_1m,n_over_1m".split(","))
        w.writerows(out)


if __name__ == "__main__":
    main()
