"""開かずの踏切から無作為に 10 件を選び、カルテの原本を画像にして、読み取りの値と並べる (手順は 01_fetch.py の冒頭)。

乱数の種は 20261224。画像は tmp/.cache/never-open-crossings/sample に出す。目で見比べた結果は research/findings.md に書く。
"""
import csv
import random
from pathlib import Path

import pymupdf

ROOT = Path(__file__).resolve().parents[4]
CACHE = ROOT / "tmp/.cache/never-open-crossings"
rows = [r for r in csv.DictReader(open(CACHE / "crossings.csv")) if float(r["peak_min"] or 0) >= 40]
rows.sort(key=lambda r: r["src"])
pick = random.Random(20261224).sample(rows, 10)
(CACHE / "sample").mkdir(exist_ok=True)
ims = []
for i, r in enumerate(pick):
    a, b, p = r["src"].split("/")
    page = pymupdf.open(CACHE / f"karte/{a}/{b}.pdf")[int(p) - 1]
    page.get_pixmap(dpi=110).save(CACHE / f"sample/{i}.png")
    print(i, r["src"], *(r[k] for k in ("name", "addr", "line", "operator", "peak_min", "trains", "tracks", "length_m", "cars", "people", "open")))
