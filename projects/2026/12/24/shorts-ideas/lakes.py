"""OpenStreetMap の水面 (tmp/.cache/across-river-leftovers/osm/) から、8 km2 より広い湖を tmp/.cache/shorts-kit/lakes.pkl に置く。リポジトリの直下で 1 度だけ流す。"""

import json, pickle, numpy as np, shapely
from pathlib import Path
from shapely.geometry import shape

out = []
for l in open("tmp/.cache/across-river-leftovers/osm/water.geojsonseq"):
    if len(l) < 4000:
        continue
    d = json.loads(l.strip("\x1e\n"))
    p = d["properties"]
    if p.get("water") in ("river", "canal", "stream") or p.get("waterway"):
        continue
    if p.get("name") in ("一関遊水地", "堺泉北港"):
        continue
    if "Polygon" not in d["geometry"]["type"]:
        continue
    g = shape(d["geometry"])
    a = g.area * 111 * 91
    if a > 8:
        out.append((p.get("name", "?"), round(a, 1), g))
seen = set()
res = []
for n, a, g in sorted(out, key=lambda x: -x[1]):
    k = (n, round(g.centroid.x, 2))
    if k in seen:
        continue
    seen.add(k)
    g = shapely.simplify(g, 0.0006)
    for q in getattr(g, "geoms", [g]):
        res.append((n, np.asarray(q.exterior.coords, np.float32)[:, :2]))
    print(n, a, end=" / ")
Path("tmp/.cache/shorts-kit/lakes.pkl").write_bytes(pickle.dumps(res))
