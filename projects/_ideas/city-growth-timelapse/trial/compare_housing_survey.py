"""PLATEAU's years against the 2023 Housing and Land Survey (令和5年住宅・土地統計調査), detached houses.

Data:
    Housing survey: 第7-1表 住宅の建て方、構造、階数、建築の時期別住宅数 (居住世帯のある住宅), the 21 big cities
    extract distributed by Nagoya City (2102_kyojusetaiarijutaku.xlsx, saved by the imozuru research under
    ~/Workspaces/tmp/_research/imozuru/city-growth-timelapse/raw/). Rows: 建て方 = 1_一戸建, 階数 = 00_総数, 構造 総数.
    PLATEAU: REPO/tmp/.cache/city-growth-timelapse/buildings/<code>.parquet, buildings with bldg:usage == '住宅'
    (専用住宅; one building = one dwelling, the closest match to 一戸建).
Method:
    Share of each construction period among buildings / dwellings with a known period (不詳 excluded on the survey
    side, buildings without a year excluded on the PLATEAU side). PLATEAU's year 2024 spike is reported apart.
    The units differ (buildings incl. vacant ones vs occupied dwellings), so only the shapes are compared.
Usage:
    uv run --no-project --with pandas --with pyarrow --with openpyxl python -I trial/compare_housing_survey.py 26100 01100
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import openpyxl
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
XLSX = Path.home() / "Workspaces/tmp/_research/imozuru/city-growth-timelapse/raw/nagoya-2102_kyojusetaiarijutaku.xlsx"
PERIODS = [("01_1950年以前", 1800, 1950), ("02_1951～1970年", 1951, 1970), ("04_1971～1980年", 1971, 1980),
           ("05_1981～1990年", 1981, 1990), ("06_1991～2000年", 1991, 2000), ("07_2001～2005年", 2001, 2005),
           ("08_2006～2010年", 2006, 2010), ("09_2011～2015年", 2011, 2015), ("10_2016～2018年", 2016, 2018),
           ("11_2019年", 2019, 2019), ("12_2020年", 2020, 2020), ("13_2021年", 2021, 2021), ("14_2022年", 2022, 2022),
           ("15_2023年1月～9月", 2023, 2023)]


def survey(code: str) -> dict[str, int]:
    ws = openpyxl.load_workbook(XLSX, read_only=True, data_only=True)["e007_1"]
    out = {}
    for r in ws.iter_rows(values_only=True):
        if r[1] and str(r[1]).startswith(code) and r[3] == "1_一戸建" and r[4] == "00_総数":
            v = r[5]
            out[r[2]] = int(v) if str(v).isdigit() else 0
    return out


def main() -> None:
    result = {}
    for code in sys.argv[1:]:
        s = survey(code)
        t = pd.read_parquet(REPO / "tmp/.cache/city-growth-timelapse/buildings" / f"{code}.parquet")
        h = t[(t.usage == "住宅") & t.year.notna()]
        known = sum(s.get(p, 0) for p, _, _ in PERIODS)
        n = len(h[h.year <= 2023])
        rows = []
        for p, a, b in PERIODS:
            k = int(((h.year >= a) & (h.year <= b)).sum())
            rows.append({"period": p, "survey": s.get(p, 0), "survey_share": round(s.get(p, 0) / known, 3),
                         "plateau": k, "plateau_share": round(k / n, 3)})
        result[code] = {"survey_known": known, "survey_unknown": s.get("99_不詳"), "plateau_houses_with_year": n,
                        "plateau_2024": int((h.year == 2024).sum()), "rows": rows}
        print(code, json.dumps(result[code], ensure_ascii=False))
    (HERE / "out" / "housing_survey_comparison.json").write_text(json.dumps(result, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
