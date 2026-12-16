"""The numbers the chapters share, from Santa's road (tmp/.cache/santa-route/route.csv, trial/santa_route.py).

    uv run --no-project -q --with shapely python prep_data.py    # under the host's memory limit (STYLE.md)

Writes body/data/:
  legs.json        the legs of the road by length (chapter 4) and the longest legs (chapter 1)
  places.json      for named places: the nearest square's order, km along the road and clock time (chapter 8)
  pref_route.json  per prefecture: squares, children, first and last order, the number of times the road enters,
                   clock times (chapters 2 and 8). Prefectures from 国土数値情報 N03 (2021), point in polygon.
  top_cells.json   the squares with the most children and their ward (chapter 2)
The clock: Santa leaves Yonaguni at 18:00 and flies the road at one speed, back at 06:00 (script.md).
"""
from __future__ import annotations

import csv
import glob
import json
import math
from pathlib import Path

BODY = Path(__file__).resolve().parent
REPO = next(p for p in BODY.parents if (p / "packages" / "pipeline").is_dir())
ROUTE = REPO / "tmp" / ".cache" / "santa-route" / "route.csv"
N03 = REPO / "tmp" / ".cache" / "enclaves-of-japan" / "n03"
OUT = BODY / "data"
R = 6371.0
PLACES = {"与那国島": (122.99, 24.47), "那覇市役所": (127.681, 26.212), "母島": (142.16, 26.64),
          "父島": (142.19, 27.09), "青ヶ島": (139.763, 32.465), "八丈島": (139.79, 33.11), "仙台駅": (140.882, 38.260),
          "根室駅": (145.587, 43.335), "稚内駅": (141.677, 45.417), "札幌駅": (141.351, 43.069),
          "新潟駅": (139.061, 37.912), "東京駅": (139.767, 35.681), "金沢駅": (136.648, 36.578),
          "名古屋駅": (136.882, 35.171), "大阪駅": (135.496, 34.702), "高松駅": (134.047, 34.351),
          "広島駅": (132.475, 34.397), "博多駅": (130.421, 33.590), "鹿児島中央駅": (130.541, 31.584)}


def km(a, b):
    l1, p1, l2, p2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin((l2 - l1) / 2) ** 2
    return 2 * R * math.asin(math.sqrt(h))


def clock(frac):
    m = 18 * 60 + frac * 720
    return f"{int(m // 60) % 24:02d}:{int(m % 60):02d}"


def main():
    rows = list(csv.DictReader(ROUTE.open()))
    P = [(float(r["lon"]), float(r["lat"]), int(r["children"])) for r in rows]
    N = len(P)
    legs = [km(P[i - 1], P[i]) for i in range(1, N)] + [km(P[-1], P[0])]
    total = sum(legs)
    cum = [0.0]
    for l in legs[:-1]:
        cum.append(cum[-1] + l)
    OUT.mkdir(exist_ok=True)

    bins = [(0, 1.7, "1.7 km まで (となりのマス)"), (1.7, 5, "1.7〜5 km"), (5, 50, "5〜50 km"), (50, 1e9, "50 km より長い")]
    legs_out = {"total_km": round(total, 1), "squares": N, "children": sum(p[2] for p in P), "bins": []}
    for a, b, name in bins:
        s = [l for l in legs if a <= l < b]
        legs_out["bins"].append({"name": name, "from_km": a, "to_km": b, "legs": len(s), "km": round(sum(s), 1),
                                 "share": round(sum(s) / total, 4)})
    longest = sorted(range(1, N), key=lambda i: -legs[i - 1])[:6]
    legs_out["longest"] = [{"to_order": i, "from": P[i - 1][:2], "to": P[i][:2], "km": round(legs[i - 1], 1)}
                           for i in longest]
    (OUT / "legs.json").write_text(json.dumps(legs_out, ensure_ascii=False, indent=1))

    places = {}
    for name, (lo, la) in PLACES.items():
        i = min(range(N), key=lambda i: (P[i][0] - lo) ** 2 + (P[i][1] - la) ** 2)
        places[name] = {"order": i, "lonlat": P[i][:2], "km": round(cum[i], 1), "frac": round(cum[i] / total, 5),
                        "clock": clock(cum[i] / total)}
    (OUT / "places.json").write_text(json.dumps(places, ensure_ascii=False, indent=1))

    from shapely.geometry import Point, shape
    from shapely.strtree import STRtree
    geoms, names = [], []
    for f in sorted(glob.glob(str(N03 / "N03-21_*_210101.geojson"))):
        for ft in json.load(open(f))["features"]:
            p = ft["properties"]
            geoms.append(shape(ft["geometry"]))
            names.append((p.get("N03_001"), (p.get("N03_003") or "") + (p.get("N03_004") or "")))
    tree = STRtree(geoms)

    def look(lon, lat):
        pt = Point(lon, lat)
        for i in tree.query(pt):
            if geoms[i].contains(pt):
                return names[i]
        return names[tree.nearest(pt)]

    where = [look(p[0], p[1]) for p in P]
    st = {}
    for i, (pref, _) in enumerate(where):
        s = st.setdefault(pref, {"squares": 0, "children": 0, "first": i, "last": i, "entries": 0})
        s["squares"] += 1
        s["children"] += P[i][2]
        s["last"] = i
        if i == 0 or where[i - 1][0] != pref:
            s["entries"] += 1
    for s in st.values():
        s["clock_first"], s["clock_last"] = clock(cum[s["first"]] / total), clock(cum[s["last"]] / total)
    (OUT / "pref_route.json").write_text(json.dumps(st, ensure_ascii=False, indent=1))
    # one square per line (not in git: made again from route.csv)
    (OUT / "route_pref.json").write_text("[\n" + ",\n".join(json.dumps(w[0], ensure_ascii=False) for w in where) + "\n]\n")
    top = sorted(range(N), key=lambda i: -P[i][2])[:10]
    (OUT / "top_cells.json").write_text(json.dumps(
        [{"order": i, "lonlat": P[i][:2], "children": P[i][2], "pref": where[i][0], "city": where[i][1]} for i in top],
        ensure_ascii=False, indent=1))
    print(f"total {total:.1f} km, {N} squares; wrote {sorted(p.name for p in OUT.iterdir())}")


if __name__ == "__main__":
    main()
