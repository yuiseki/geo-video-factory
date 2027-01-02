"""1975 年と 2023 年の市町村の形を、Shorts の絵に使う JSON にする。

入力は「歴史的行政区域データセットβ版」(CODH 作成、CC BY 4.0) の全国の低解像度の TopoJSON。
無ければ取って tmp/.cache/school-map/ に置く。市区町村の数も数えて表示する。
"""

import collections
import json
from pathlib import Path
import urllib.request

REPO = Path(__file__).resolve().parents[4]
CACHE = REPO / "tmp/.cache/school-map"
OUT = REPO / "projects/2026/12/24/shorts-ideas/out/data/school-map-shapes.json"
URL = "https://geoshape.ex.nii.ac.jp/city/topojson/{}/jp_city_dc.l.topojson"
NORTH = {"色丹村", "泊村", "留夜別村", "留別村", "紗那村", "蘂取村"}


def load(day):
    f = CACHE / f"{day}.l.json"
    if not f.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        f.write_bytes(urllib.request.urlopen(URL.format(day), timeout=60).read())
    t = json.loads(f.read_text())
    (sx, sy), (tx, ty) = t["transform"]["scale"], t["transform"]["translate"]
    arcs = []
    for a in t["arcs"]:
        x = y = 0
        got = []
        for dx, dy in a:
            x, y = x + dx, y + dy
            got.append((round(x * sx + tx, 5), round(y * sy + ty, 5)))
        arcs.append(got)

    def ring(ids):
        out = []
        for i in ids:
            p = arcs[i] if i >= 0 else arcs[~i][::-1]
            out += p[1:] if out else p
        return out

    towns = {}
    for g in t["objects"]["city"]["geometries"]:
        p = g["properties"]
        name = p.get("N03_004") or p["N03_003"]
        if name[-1] not in "市町村区":
            continue
        north = p["N03_001"] == "北海道" and p["N03_007"][:3] in ("016", "017") and name in NORTH and p["N03_007"] >= "01695"
        polys = {"Polygon": [g.get("arcs")], "MultiPolygon": g.get("arcs")}.get(g["type"], [])
        rings = [ring(q[0]) for q in polys]
        row = towns.setdefault(p["N03_007"], [p["N03_001"], name, north, []])
        row[3] += [q for q in rings if len(q) > 3]
    return list(towns.values())


if __name__ == "__main__":
    out = {}
    for year, day in (("1975", "19751001"), ("2023", "20230101")):
        out[year] = load(day)
        real = [r for r in out[year] if r[1][-1] != "区" and not r[2]]
        by = collections.Counter(r[0] for r in real)
        print(year, len(real), collections.Counter(r[1][-1] for r in real), "新潟", by["新潟県"], "大阪", by["大阪府"])
        out[f"{year}-by"] = by
    a, b = out["1975-by"], out["2023-by"]
    print("減った数", sorted(((a[k] - b[k], k) for k in a), reverse=True)[:4], sorted((a[k] - b[k], k) for k in a)[:4])
    now = {(r[0], r[1][:-1]) for r in out["2023"]}
    gone = [r for r in out["1975"] if r[1][-1] != "区" and not r[2] and (r[0], r[1][:-1]) not in now]
    print("名前 (市町村の字を除く) が同じ県に残っていない", len(gone))
    OUT.write_text(json.dumps(out, ensure_ascii=False))
