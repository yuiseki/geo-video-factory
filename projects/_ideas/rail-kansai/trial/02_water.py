"""芦屋川、住吉川、石屋川の線と、大阪の中心の川の面を取り出す。OpenStreetMap (ODbL) の手元の抽出から。

リポジトリの直下で、01_paths.py のあとに、メモリの上限を掛けて流す。
  systemd-run --user --scope -q -p MemoryMax=4G -p MemorySwapMax=0 -p CPUQuota=200% -- python3 projects/_ideas/rail-kansai/trial/02_water.py
入力: tmp/.cache/across-river-leftovers/osm/ の rivers.geojsonseq と water.geojsonseq (日本の抽出から waterway と natural=water を残した物)
出力: projects/2026/12/24/shorts-ideas/out/data/line-shapes-rk-water.json
"""

import json
from pathlib import Path
from shapely.geometry import LineString, box, shape

IN = Path("tmp/.cache/across-river-leftovers/osm")
OUT = Path("projects/2026/12/24/shorts-ideas/out/data")
KOBE, OSAKA = box(135.22, 34.69, 135.32, 34.79), box(135.46, 34.655, 135.56, 34.725)


def rows(name, area):
    west, south, east, north = area.bounds
    for s in (IN / name).open():
        s = s.strip("\x1e\n")
        if '"coordinates":[' not in s:
            continue
        f = json.loads(s)
        c = f["geometry"]["coordinates"]
        while isinstance(c[0], list):
            c = c[0]
        if west - 0.1 < c[0] < east + 0.1 and south - 0.1 < c[1] < north + 0.1:
            g = shape(f["geometry"])
            if g.intersects(area):
                yield f["properties"], g


if __name__ == "__main__":
    rivers = {}
    for p, g in rows("rivers.geojsonseq", KOBE):
        if p.get("name") in ("芦屋川", "住吉川", "石屋川") and g.geom_type == "LineString":
            rivers.setdefault(p["name"], []).append(list(g.coords))
    faces = []
    for p, g in rows("water.geojsonseq", OSAKA):
        g = g.buffer(0).intersection(OSAKA)
        for q in getattr(g, "geoms", [g]):
            if q.geom_type == "Polygon" and q.area > 2e-7:
                faces.append([[round(x, 6), round(y, 6)] for x, y in q.simplify(0.00002).exterior.coords])
    jr = LineString(json.loads((OUT / "line-shapes-rk-ashiya-jr.json").read_text())["line"]["path"])
    cross = {}
    for n, parts in rivers.items():
        for part in parts:
            x = jr.intersection(LineString(part))
            if not x.is_empty:
                cross[n] = [x.centroid.x, x.centroid.y]
    print({k: len(v) for k, v in rivers.items()}, "川の面", len(faces), "JR と交わる所", cross)
    (OUT / "line-shapes-rk-water.json").write_text(json.dumps(dict(rivers=rivers, cross=cross, osaka=faces), ensure_ascii=False))
