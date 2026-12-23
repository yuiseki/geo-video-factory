"""国の一覧 (国土交通省「道の駅」一覧、2026-09-04 現在) を読み、登録の回と年度ごとに数える。
手順: リポジトリの根で
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- python3 -I <このファイル>
入力: tmp/.cache/roadside-stations/web/list.xlsx (https://www.mlit.go.jp/road/Michi-no-Eki/file/list.xlsx)
出力: tmp/.cache/roadside-stations/data/list.csv
"""
import collections, csv, re, unicodedata
from pathlib import Path
import openpyxl
C = Path("tmp/.cache/roadside-stations")
ws = openpyxl.load_workbook(C / "web/list.xlsx", data_only=True, read_only=True).active
rows = []
for r in ws.iter_rows(values_only=True, min_row=2, max_row=2000):
    if r[1]:
        rows.append([unicodedata.normalize("NFKC", str(x)).strip() if x is not None else "" for x in r[:6]])
print("行数", len(rows), "都道府県", len({r[0] for r in rows}))
rounds = collections.OrderedDict()
for r in rows:
    rounds[(r[2], r[3])] = rounds.get((r[2], r[3]), 0) + 1
print({" ".join(k): v for k, v in rounds.items()})
fy = collections.Counter()
for r in rows:
    m = re.match(r"([HR])(\d+|元)\.(\d+)", r[3])
    if not m:
        print("年月が読めない", r); continue
    y = (1988 if m[1] == "H" else 2018) + (1 if m[2] == "元" else int(m[2]))
    fy[y - (int(m[3]) < 4)] += 1
print("年度", dict(sorted(fy.items())))
print("県", collections.Counter(r[0] for r in rows).most_common())
print("所在地なし", [r for r in rows if not r[4]][:5], rows[-3:])
with open(C / "data/list.csv", "w", newline="") as f:
    csv.writer(f).writerows([["pref", "name", "round", "ym", "addr", "url"]] + rows)
