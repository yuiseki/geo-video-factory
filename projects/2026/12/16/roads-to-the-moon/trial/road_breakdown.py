"""The body's extra numbers from 道路統計年報 2025 「道路の現況」: the breakdown by width, surface, bridges and tunnels
(table 3), and the length by prefecture (table 4), against the distance to the Moon and the Earth's equator.

    uv run --no-project --with openpyxl python road_breakdown.py <d_genkyou03.xlsx> <d_genkyou04.xlsx> [out.json]

The tables are at https://www.mlit.go.jp/road/ir/ir-data/tokei-nen/2025/xlsx/d_genkyou03.xlsx and d_genkyou04.xlsx.
Lengths in the tables are in metres although the header says km. Table 4 lists the 20 designated cities apart from
their prefectures (their roads are not in the prefecture's row); a city's row is folded into its prefecture by the
first two digits of its code, after which the prefectures add up to the national total.
"""
import json
import re
import sys

import openpyxl

MOON_KM, LAP_KM = 384_400, 40_075


def num(v):
    return float(v) if isinstance(v, (int, float)) else 0.0


def breakdown(path):
    ws = openpyxl.load_workbook(path, data_only=True).worksheets[0]
    row = next(r for r in ws.iter_rows(values_only=True) if str(r[0] or "").strip() == "合計")
    km = [num(x) / 1000 for x in row[1:]]
    names = ["total", "improved_19_5m_plus", "improved_13_19_5m", "improved_5_5_13m", "improved_5_5m_plus",
             "improved_under_5_5m", "improved", "unimproved_5_5m_plus", "unimproved_3_5_5_5m",
             "unimproved_under_3_5m", "no_motor_traffic", "unimproved", "paved_cement", "paved_asphalt", "paved",
             "light_paved", "unpaved", "road_excl_bridges_tunnels", "bridges_n_within", "bridges_n_border",
             "bridges_km", "tunnels_n_within", "tunnels_n_border", "tunnels_km"]
    out = dict(zip(names, km))
    for k in ["bridges_n_within", "bridges_n_border", "tunnels_n_within", "tunnels_n_border"]:
        out[k] = round(out[k] * 1000)                          # counts, not metres
    out["under_5_5m"] = out["improved_under_5_5m"] + out["unimproved_3_5_5_5m"] + out["unimproved_under_3_5m"]
    return {k: round(v, 1) if isinstance(v, float) else v for k, v in out.items()}


def prefectures(path):
    ws = openpyxl.load_workbook(path, data_only=True).worksheets[0]
    P = {}
    for r in ws.iter_rows(values_only=True):
        n = str(r[0] or "").replace(" ", "").replace("　", "")
        m = re.match(r"^(\d\d)(\d\d)?(\D+)$", n)
        if not m or int(m.group(1)) > 47:
            continue
        p = P.setdefault(m.group(1), {"name": None, "km": 0.0, "road_area_km2": 0.0, "cities": []})
        if m.group(2):
            p["cities"].append(m.group(3))
        else:
            p["name"] = m.group(3)
        p["km"] += num(r[8]) / 1000          # 実延長
        p["road_area_km2"] += num(r[26])     # 道路面積 道路敷
    out = sorted(P.values(), key=lambda p: -p["km"])
    for p in out:
        p["km"] = round(p["km"], 1)
        p["road_area_km2"] = round(p["road_area_km2"], 2)
        p["moon"] = round(p["km"] / MOON_KM, 4)
        p["laps"] = round(p["km"] / LAP_KM, 3)
    return out


def main(t3, t4, out=None):
    b, P = breakdown(t3), prefectures(t4)
    acc, n_to_moon = 0.0, None
    for i, p in enumerate(P):
        acc += p["km"]
        if n_to_moon is None and acc >= MOON_KM:
            n_to_moon = i + 1
    res = {"breakdown_km": b, "prefectures": P, "prefectures_sum_km": round(sum(p["km"] for p in P), 1),
           "road_area_km2": round(sum(p["road_area_km2"] for p in P), 1),
           "longest_first_prefectures_to_reach_moon": n_to_moon}
    s = json.dumps(res, ensure_ascii=False, indent=1)
    if out:
        open(out, "w").write(s + "\n")
    print(json.dumps({k: v for k, v in res.items() if k != "prefectures"}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:4])
