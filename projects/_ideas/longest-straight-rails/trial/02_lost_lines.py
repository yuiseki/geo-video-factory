"""消えた線路 (OpenStreetMap に残る廃線の線) を、01 と同じ物差しで測る。

手順: 先に OSM の日本の抽出 (2026-08-31) から、osmium tags-filter で廃線の線を取り出した
      GeoJSONL (tmp/.cache/lost-rail-cities/osm_ab.geojsonl) を作っておく。
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- $PY projects/_ideas/longest-straight-rails/trial/02_lost_lines.py

弱い所: OSM に描かれていない廃線は数えられない。いまも走る線の古い線路 (付け替えの跡) も混じる。
"""
import json, collections, importlib.util, pathlib
import numpy as np
spec = importlib.util.spec_from_file_location("m", pathlib.Path(__file__).with_name("01_measure.py"))
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
DEAD = {"abandoned", "disused", "razed", "dismantled"}
secs = []
for l in open("tmp/.cache/lost-rail-cities/osm_ab.geojsonl"):
    f = json.loads(l.strip("\x1e")); p = f["properties"]; g = f["geometry"]
    ok = p.get("railway") in DEAD or any(k.endswith(":railway") and k.split(":")[0] in DEAD | {"was", "historic"} and v in ("rail", "narrow_gauge", "light_rail", "tram", "yes") for k, v in p.items())
    if not ok or g["type"] != "LineString": continue
    c = [(round(x, 6), round(y, 6)) for x, y in g["coordinates"]]
    c = [c[0]] + [b for a, b in zip(c, c[1:]) if a != b]
    if len(c) > 1: secs.append((c, p.get("name") or p.get("old_name") or p.get("abandoned:name") or "名前なし", ""))
print("線", len(secs))
fin = []
for pts, names in m.chains(secs):
    P, N = m.densify(pts, names)
    d = m.GEOD.inv(P[:-1, 0], P[:-1, 1], P[1:, 0], P[1:, 1])[2]; s = np.r_[0, np.cumsum(d)]
    if s[-1] < 5000: continue
    a = 0.0
    while True:
        i0, i1 = np.searchsorted(s, [a, a + 80000]); Q = P[i0:i1]
        if len(Q) > 2:
            xy = m.gnom(Q); ss = s[i0:i1]
            for W in (20, 40, 80):
                kept = []
                for i, j in sorted(m.windows(xy, ss, W), key=lambda t: ss[t[0]] - ss[t[1]]):
                    if all(min(j, y) - max(i, x) < 0.2 * (j - i) for x, y in kept):
                        kept.append((i, j))
                        fin.append((W, m.GEOD.inv(*Q[i], *Q[j])[2] / 1000, [k for k, _ in collections.Counter(N[i0 + i + 1:i0 + j + 1]).most_common(3)], [round(v, 3) for v in (*Q[i][::-1], *Q[j][::-1])]))
        if a + 80000 >= s[-1]: break
        a += 40000
for W in (20, 40, 80):
    print("== W", W)
    for k, x in enumerate(sorted([x for x in fin if x[0] == W], key=lambda x: -x[1])[:25], 1): print(k, f"{x[1]:.2f}", *x[2:])
