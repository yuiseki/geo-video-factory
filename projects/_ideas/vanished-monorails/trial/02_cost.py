"""1 km あたりの建設費を、2023 年度の物価にそろえて比べる。

物価は国土交通省の建設工事費デフレーター (年度次、2020 年度 = 100) の「土木総合」を使う。
開業した年度の値で割り戻すので、工事の途中の値上がりは入らない (工事が長いほど、いまの額を少なめに出す)。
デフレーターは用地費と補償費を含まない。額と長さは research/findings.md の出典のとおり。
"""
import csv
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parents[4]
XLSX = ROOT / "tmp/.cache/vanished-monorails/defl/nendo.xlsx"
OUT = Path(__file__).resolve().parents[1] / "research/costs.csv"
BASE = 2023
# 名前, 種類, 開業の年度, 総額 億円, 長さ km (資料の 1 km あたりの分母に合わせる)
ITEMS = [
    ("大阪 南港ポートタウン線", "新交通", 1980, 420, 6.9),
    ("北九州モノレール", "モノレール", 1984, 688, 8.7),
    ("横浜 3 号線の一部", "地下鉄", 1984, 1175, 7.1),
    ("札幌 東豊線の北側", "地下鉄", 1988, 2337, 8.995),
    ("広島 アストラムライン", "新交通", 1994, 1744, 18.4),
    ("札幌 東豊線の南側", "地下鉄", 1994, 966, 5.535),
    ("沖縄 ゆいレール", "モノレール", 2003, 1100, 13.1),
    ("福岡 七隈線", "地下鉄", 2004, 2811, 12.7),
    ("仙台 東西線", "地下鉄", 2015, 2298, 14.4),
    ("宇都宮 ライトライン", "路面電車", 2023, 684, 14.6),
]


def deflator():
    out = {}
    for r in openpyxl.load_workbook(XLSX, data_only=True).active.iter_rows(min_row=10, values_only=True):
        y = str(r[0])[:4]
        if y.isdigit() and isinstance(r[18], (int, float)):
            out[int(y)] = r[18]
    return out


def table():
    d = deflator()
    return [dict(name=n, kind=k, fy=y, oku=c, km=km, per_km=c / km, per_km_2023=c / km * d[BASE] / d[y])
            for n, k, y, c, km in ITEMS]


if __name__ == "__main__":
    rows = table()
    with OUT.open("w", newline="") as f:
        w = csv.DictWriter(f, rows[0])
        w.writeheader()
        for r in rows:
            w.writerow({**r, "per_km": round(r["per_km"], 1), "per_km_2023": round(r["per_km_2023"], 1)})
    for r in rows:
        print(r["name"], r["kind"], r["fy"], round(r["per_km"]), "→", round(r["per_km_2023"]))
    for k in ("地下鉄", "モノレール", "新交通", "路面電車"):
        v = [r["per_km_2023"] for r in rows if r["kind"] == k]
        print(k, len(v), "平均", round(sum(v) / len(v)), "幅", round(min(v)), round(max(v)))
    d = deflator()
    print("姫路 1964 の申請額", round(9.75 / 1.6, 1), "→", round(9.75 / 1.6 * d[BASE] / d[1964], 1))
    print("1984 国会 60〜90 →", [round(x * d[BASE] / d[1984]) for x in (50, 60, 90)])
