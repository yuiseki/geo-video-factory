"""住宅・土地統計調査 2023 年 (令和 5 年) から、市区町村ごとの二次的住宅を数える (物差し A)。

入力 (e-Stat、政府標準利用規約): 第 1-2 表 statInfId=000040209842、第 34-2 表 statInfId=000040209901
    https://www.e-stat.go.jp/stat-search/file-download?statInfId=<番号>&fileKind=0
    を tmp/.cache/resort-condo-towns/estat/<番号>.bin に置く。
方法: 第 34-2 表の「二次的住宅」を、一戸建と「長屋建・共同住宅・その他」に分ける。後者をリゾートマンションの部屋に近い数とする。
    載るのは市、区、人口 1 万 5 千人以上の町村だけ。標本調査なので 10 戸単位に丸まる。
実行 (リポジトリの根で):
    systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
      uv run --no-project --with openpyxl python -I projects/_ideas/resort-condo-towns/trial/01_survey.py
出力: research/survey-2023.csv と、標準出力の順位
"""
import csv
from pathlib import Path

import openpyxl

HERE = Path(__file__).resolve().parent
RAW = HERE.parents[3] / "tmp/.cache/resort-condo-towns/estat"


def rows(no):
    wb = openpyxl.load_workbook(open(RAW / f"{no}.bin", "rb"), read_only=True, data_only=True)
    yield from wb.worksheets[0].iter_rows(values_only=True)


num = lambda v: int(v) if isinstance(v, (int, float)) else 0
occupied, total = {}, {}
for r in rows("000040209842"):
    if r[0] in ("0", "1", "2", "3", "a") and r[1]:
        total[r[1]], occupied[r[1]] = num(r[2]), num(r[3])
condo, house, flag = {}, {}, {}
for r in rows("000040209901"):
    if r[1] in total and r[2] == "0_総数" and r[4] == "0_総数":
        flag[r[1]] = r[0]
        if str(r[3]).startswith("2"):
            house[r[1]] = num(r[9])
        elif str(r[3]).startswith("3"):
            condo[r[1]] = num(r[9])
out = [(k, flag[k], total[k], occupied[k], house.get(k, 0), condo.get(k, 0), house.get(k, 0) + condo.get(k, 0)) for k in flag]
with open(HERE.parent / "research/survey-2023.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["地域", "識別", "住宅の総数", "住む世帯のある住宅", "二次的住宅_一戸建", "二次的住宅_共同など", "二次的住宅_計"])
    w.writerows(sorted(out, key=lambda x: x[0]))
towns = [x for x in out if x[0][2:5] != "000" and x[0] != "00000_全国"]
print("識別の種類", {f: sum(1 for x in out if x[1] == f) for f in set(flag.values())}, "市区町村", len(towns))
for name, i in (("共同など", 5), ("一戸建", 4), ("計", 6)):
    print("==", name)
    for x in sorted(towns, key=lambda x: -x[i])[:22]:
        print(x[0], x[i], "総数", x[2], "世帯あり", x[3], "比", round(x[i] / x[3], 2))
print("二次的住宅が住む世帯のある住宅より多い:", [(x[0], x[6], x[3]) for x in towns if x[6] > x[3]])
print("居住世帯のない住宅の方が多い:", [(x[0], x[2] - x[3], x[3]) for x in towns if x[2] - x[3] > x[3]])
