"""日本海側の 8 県のほうが多い物。米の収穫量と、1 住宅当たりの延べ面積。

再現の手順: 04_checks.py の米の xls に加え、e-Stat「令和5年住宅・土地統計調査 住宅及び世帯に関する基本集計 第10-1表」の xlsx を
tmp/.cache/japan-sea-side-share/stat/house_10-1.xlsx に置く。systemd-run の上限を付け、xlrd と openpyxl のある Python で実行する。
"""
import re

import openpyxl
import xlrd

from common import CACHE, CORE, PREFS

s = xlrd.open_workbook(CACHE / "stat/rice_r7.xls").sheet_by_index(0)
rice = {}
for r in range(9, s.nrows):
    n = re.sub(r"[\s　]", "", str(s.cell_value(r, 0)))
    if n in PREFS + ["全国"]:
        rice[n] = s.cell_value(r, 23)  # 収穫量 (子実用)、トン
assert abs(sum(rice[p] for p in PREFS if isinstance(rice.get(p), float)) - rice["全国"]) < 3000
c = sum(rice[p] for p in CORE)
print("水稲の収穫量 (子実用、令和7年産)", rice["全国"], "8 県", c, round(c / rice["全国"], 4))
rows = openpyxl.load_workbook(CACHE / "stat/house_10-1.xlsx", read_only=True).worksheets[0].iter_rows(values_only=True)
out = {}
for r in rows:
    m = re.match(r"(\d\d)000_(.+)", str(r[1]))
    if m and r[3] == "0_総数" and r[4] == "0_総数":
        out.setdefault(str(r[2]), []).append((float(r[10]), m.group(2)))
for k, v in out.items():
    v.sort(reverse=True)
    print("1 住宅当たり延べ面積", k, v[:12], "全国", [a for a in v if a[1] == "全国"], "東京", [a for a in v if a[1] == "東京都"])
