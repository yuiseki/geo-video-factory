"""国土交通省「空港一覧」の PDF を文字にした物から、97 空港の名前、種別、所在地、滑走路、令和 7 年度の旅客と着陸を抜く。

入力: <cache>/mlit/0020212{63,64,65,66,67}.txt (PDF を pdftotext -layout で文字にした物。https://www.mlit.go.jp/koku/15_bf_000310.html 、令和 8 年 9 月 1 日現在)
使い方: python3 -I projects/_ideas/airports-without-flights/trial/02_airports.py tmp/.cache/airports-without-flights
出力: research/airports.csv
"""
import csv, re, sys, unicodedata
from pathlib import Path
C = Path(sys.argv[1]); R = Path(__file__).resolve().parents[1] / "research"
out = []
for f in ["002021263", "002021264", "002021265", "002021266", "002021267"]:
    lines = [unicodedata.normalize("NFKC", l).strip() for l in (C / "mlit" / f"{f}.txt").read_text().splitlines()]
    lines = [l for l in lines if l]
    idx = [i for i, l in enumerate(lines) if "空港概況" in l]
    for k, i in enumerate(idx):
        sec = lines[i:idx[k + 1] - 1 if k + 1 < len(idx) else None]
        t = "\n".join(sec)
        g = lambda p: (re.search(p, t) or [None, ""])[1].strip()
        run = re.findall(r"([\d,]{3,6})\s*m\s*[×xX]\s*(\d+)", t.split("沿革")[0])
        last = lambda head: next((re.findall(r"[\d,]+|-", l)[-1] for l in sec[next((j for j, s in enumerate(sec) if head in s), 0):] if l.startswith("合計")), "")
        out.append([re.sub(r"\s", "", lines[i - 1]), g(r"種別\s*:\s*(.+)"), g(r"設置管理者\s*:\s*(.+)"), g(r"位置\s*:\s*(.+)"), max([int(a.replace(",", "")) for a, b in run], default=0), len(run), last("乗降客数").replace(",", ""), last("着陸回数").replace(",", "")])
with open(R / "airports.csv", "w", newline="") as h:
    w = csv.writer(h); w.writerow("name kind owner place runway_m runways pax_fy2025 landings_fy2025".split()); w.writerows(out)
print(len(out))
for r in sorted(out, key=lambda r: r[4]):
    if r[4] <= 1500 or not r[6] or int(r[6] or 0) < 10000: print(r)
