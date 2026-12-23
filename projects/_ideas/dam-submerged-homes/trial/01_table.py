"""水特法の指定ダム 99 件の表から、水没戸数を読み取る。

再現の手順 (リポジトリの根で実行する):
1. 国土交通省の河川データブック 2026 の表 5-1-6 を取る。
   curl -L -A Mozilla/5.0 -o tmp/.cache/dam-submerged-homes/pdf/mlit516_2026.pdf \
     https://www.mlit.go.jp/river/toukei_chousa/kasen_db/pdf/2026/5-1-6.pdf
2. pdftotext -layout で同じ名前の .txt にする。
3. python3 projects/_ideas/dam-submerged-homes/trial/01_table.py
   research/designated_dams.csv ができる。番号 1 から 99 が 1 つでも欠けたら止まる。
"""
import csv
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
TXT = ROOT / "tmp/.cache/dam-submerged-homes/pdf/mlit516_2026.txt"
OUT = Path(__file__).resolve().parents[1] / "research/designated_dams.csv"

# 番号、名称、...、水没総面積、戸数、農地面積、ダム等の指定年月日
ROW = re.compile(
    r"^\s*(\d{1,3})\s+(\S.*?)\s{1,}.*?([\d,]+)\s+(\d+)\s+([\d,]+)\s+(S|H|R)\s?(\d+|元)\s?\.\d")

rows = {}
for line in TXT.read_text(encoding="utf8").splitlines():
    m = ROW.match(line)
    if not m:
        continue
    no = int(m[1])
    if not 1 <= no <= 99:
        continue
    era = {"S": 1925, "H": 1988, "R": 2018}[m[6]]
    year = era + (1 if m[7] == "元" else int(m[7]))
    rows[no] = [no, re.sub(r"\s+", "", m[2]), int(m[3].replace(",", "")),
                int(m[4]), int(m[5].replace(",", "")), year]

rows[83][1] = "湯の原"  # 表では、名称が変わった注記と行が重なって読めない

missing = [n for n in range(1, 100) if n not in rows]
print("読めなかった番号:", missing)
assert not missing, "表の読み取りに欠けがある"
with OUT.open("w", newline="", encoding="utf8") as f:
    w = csv.writer(f)
    w.writerow(["no", "name", "area_ha", "houses", "farmland_ha", "designated"])
    w.writerows(rows[n] for n in sorted(rows))
print("件数", len(rows), "戸数の合計", sum(r[3] for r in rows.values()))
for r in sorted(rows.values(), key=lambda r: -r[3])[:16]:
    print(r)
