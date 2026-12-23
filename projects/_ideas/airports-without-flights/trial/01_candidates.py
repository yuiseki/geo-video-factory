"""空港管理状況調書から、空港ごとの年度の着陸回数と乗降客数を抜き、少ない順に並べる。

入力 (国土交通省航空局「空港管理状況調書」 https://www.mlit.go.jp/koku/15_bf_000185.html):
  <cache>/mlit/002018023.xlsx  暦年・年度別 平成 28 年〜令和 7 年
  <cache>/mlit/002016480.xlsx  令和 7 年 月ごと
  <cache>/mlit/001475245.xls   暦年・年度別 平成 19〜28 年
使い方 (リポジトリの根で、メモリと CPU の上限を付けて):
  uv run --no-project --with openpyxl --with 'xlrd>=2' python -I projects/_ideas/airports-without-flights/trial/01_candidates.py tmp/.cache/airports-without-flights
出力: <cache>/years.csv (空港, 種類, 暦年か年度, 年, 着陸, 国内旅客, 旅客)
"""
import csv, re, sys, warnings
from collections import Counter
from pathlib import Path
import openpyxl, xlrd

warnings.filterwarnings("ignore")
C = Path(sys.argv[1])


def rows(p):
    if p.suffix == ".xls":
        for s in xlrd.open_workbook(p).sheets():
            yield from (tuple(s.row_values(i)) for i in range(s.nrows))
    else:
        for s in openpyxl.load_workbook(p, data_only=True, read_only=True):
            yield from s.iter_rows(values_only=True)


def num(v):
    return int(v) if isinstance(v, (int, float)) else 0


def parse(p):
    """(空港, 種類, 暦年か年度, 西暦, 着陸の計, 国内の旅客, 旅客の計)。着陸と旅客の表は、暦年、年度の順に 2 つ並ぶ。"""
    name = kind = None
    sect, block, last = "", 0, 9999
    for r in rows(p):
        r = list(r)
        lab = next((i for i, v in enumerate(r) if isinstance(v, str) and "空港名" in v), None)
        if lab is not None:
            t = " ".join(str(v) for v in r[lab + 1:] if v).replace("\u3000", " ")
            m = re.match(r"\s*(.+?)\s*[（(](.+?)[）)]", t)
            name, kind = (re.sub(r"\s", "", m[1]), re.sub(r"\s", "", m[2])) if m else (re.sub(r"\s", "", t), "")
            if "リ" in kind and kind != "ヘリポート以外":  # ヘリポート (広島、静岡、神戸は空港と同じ名)
                name += "H"
            sect, block, last = "", 0, 9999
            continue
        txt = re.sub(r"\s", "", "".join(str(v) for v in r if isinstance(v, str)))
        if "着陸回数" in txt:
            sect, block, last = "着陸", 0, 9999
        elif "貨物取扱量" in txt:
            sect = "貨物"
        if sect != "着陸" or name is None:
            continue
        y = re.sub(r"\.0$", "", str(r[1] or "").strip())
        if not re.fullmatch(r"\d{1,2}|元", y):
            continue
        n = 1 if y == "元" else int(y)
        year = 1988 + n if n >= 15 else 2018 + n
        if year <= last:
            block += 1
        last = year
        yield name, kind, {1: "暦年", 2: "年度"}.get(block, "?"), year, num(r[4]), num(r[11]), num(r[12])


if __name__ == "__main__":
    data = {}
    for f in ["001475245.xls", "002018023.xlsx"]:
        for name, kind, mode, y, land, dom, pax in parse(C / "mlit" / f):
            data[name, mode, y] = (kind, land, dom, pax)
    with open(C / "years.csv", "w", newline="") as h:
        w = csv.writer(h); w.writerow("name kind mode year landings dom pax".split())
        for (n, m, y), v in sorted(data.items()):
            w.writerow([n, v[0], m, y, *v[1:]])
    now = {n: v for (n, m, y), v in data.items() if m == "年度" and y == 2025}
    print("2025 年度に載る所", len(now), Counter(v[0] for v in now.values()))
    for n, v in sorted(now.items(), key=lambda t: t[1][3]):
        if v[3] < 40000:
            print(n, v[0], "着陸", v[1], "旅客", v[3], "| 旅客の推移 2007〜", [data.get((n, "年度", y), ("", 0, 0, "-"))[3] for y in range(2007, 2026)])
    print("2025 年度に無い名", sorted({n for n, m, y in data} - set(now)))
