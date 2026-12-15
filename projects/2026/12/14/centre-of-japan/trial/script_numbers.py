"""Numbers the script quotes that the Exploration scripts did not print (research/script_numbers.json).

    uv run --no-project --with 'duckdb>=1.5.5' --with numpy python script_numbers.py <T001100.parquet>

- which residents fix the smallest circle around everyone (the farthest 1 km squares from its centre)
- which extremities fix the circle around the four ends
- mean straight-line distance per person to a meeting place, for several places
- the land centroid against the published one (国土の面積重心, 富山県沖)
- the population centroid's track 1965-2020 (research/stat_centroid_1965_2020.csv) as decimal degrees, and its length
"""
import csv
import json
import sys
from pathlib import Path

import numpy as np

from smallest_circle import R_KM, load, unit

HERE = Path(__file__).resolve().parent
C = json.loads((HERE / "japan_centres_2020.json").read_text())
EXTREMES = {'択捉島 カモイワッカ岬': (45.5575, 148.7526), '南鳥島': (24.2828, 153.9867),
            '沖ノ鳥島': (20.4253, 136.0697), '与那国島 西崎': (24.4498, 122.9336)}
PLACES = {"飯田 (幾何中央値)": (C["幾何中央値 (全員の移動距離の合計が最小)"]["lat"], C["幾何中央値 (全員の移動距離の合計が最小)"]["lon"]),
          "関 (人口重心)": (C["人口重心"]["lat"], C["人口重心"]["lon"]),
          "静岡 (中央点)": (C["人口の中央点 (南北と東西で半分ずつ)"]["lat"], C["人口の中央点 (南北と東西で半分ずつ)"]["lon"]),
          "佐久 (半分の円)": (36.2320, 138.3941),
          "東京駅": (35.6812, 139.7671), "名古屋駅": (35.1709, 136.8815), "大阪駅": (34.7025, 135.4959),
          "西脇 (日本のへそ)": (35.0, 135.0), "辰野 (ゼロポイント)": (36.0, 138.0)}
OFFICIAL_LAND = (37 + 30 / 60 + 52 / 3600, 137 + 42 / 60 + 44 / 3600)


def dist(a, b):
    return float(np.arccos(np.clip(unit(*a) @ unit(*b), -1, 1)) * R_KM)


def dms(s):
    d, m, x = (float(v) for v in s.split())
    return d + m / 60 + x / 3600


def main(path):
    lat, lon, pop = load(path)
    xyz = unit(lat, lon)
    out = {}
    c = C["全員が入る最小の円の中心"]
    d = np.arccos(np.clip(xyz @ unit(c["lat"], c["lon"]), -1, 1)) * R_KM
    far = np.argsort(-d)[:8]
    out["全員の円を決める人 (遠い順)"] = [{"lat": round(float(lat[i]), 3), "lon": round(float(lon[i]), 3),
                                    "km": round(float(d[i]), 1), "people": int(pop[i])} for i in far]
    e = C["東西南北の端が入る最小の円の中心"]
    out["端の円の中心から各端まで km"] = {k: round(dist((e["lat"], e["lon"]), v), 1) for k, v in EXTREMES.items()}
    total = pop.sum()
    out["1人あたりの平均距離 km"] = {}
    for k, p in PLACES.items():
        dd = np.arccos(np.clip(xyz @ unit(*p), -1, 1)) * R_KM
        out["1人あたりの平均距離 km"][k] = round(float((dd * pop).sum() / total), 1)
    a = C["面積の重心 (陸地の平均の位置)"]
    out["陸の重心と公表の面積重心の差 km"] = round(dist((a["lat"], a["lon"]), OFFICIAL_LAND), 1)
    m = C["人口の中央点 (南北と東西で半分ずつ)"]
    out["中央点の北と東の人口の割合"] = {"北": round(float(pop[lat > m["lat"]].sum() / total), 4),
                                    "東": round(float(pop[lon > m["lon"]].sum() / total), 4)}
    rows = list(csv.DictReader(open(HERE.parent / "research" / "stat_centroid_1965_2020.csv")))
    track = [(r["year"], dms(r["lat_dms"]), dms(r["lon_dms"])) for r in rows if r["note"] != "旧算出方法"]
    out["重心の軌跡"] = [{"year": y, "lat": round(la, 5), "lon": round(lo, 5)} for y, la, lo in track]
    out["重心 1965→2020 の直線距離 km"] = round(dist(track[0][1:], track[-1][1:]), 1)
    out["重心の移動の合計 (公表の移動距離の和) km"] = round(sum(float(r["move_km"]) for r in rows if r["move_km"]), 1)
    out["距離 km"] = {f"{a}-{b}": round(dist(PLACES[a], PLACES[b]), 1) for a, b in
                    [("東京駅", "佐久 (半分の円)"), ("関 (人口重心)", "佐久 (半分の円)"), ("辰野 (ゼロポイント)", "佐久 (半分の円)"),
                     ("西脇 (日本のへそ)", "関 (人口重心)"), ("東京駅", "飯田 (幾何中央値)")]}
    (HERE.parent / "research" / "script_numbers.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
