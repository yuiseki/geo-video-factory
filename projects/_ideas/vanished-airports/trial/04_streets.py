"""滑走路の帯に重なる道の名前、中心線からのずれ、長さと、まわりの街の道の向きの山を出す。

向きは 90 度で割った余り (碁盤の目の傾き) にそろえ、10 m 刻みの道の長さで 3 度ごとに足す。
"""
import json
import math
from collections import defaultdict

import importlib
m = importlib.import_module("03_compare")
import csv

sites = [(r, *m.frame(r)) for r in csv.DictReader((m.RES / "runways.csv").open())]
par = {r["name"]: defaultdict(list) for r, *_ in sites}
bins = {r["name"]: (defaultdict(float), defaultdict(float)) for r, *_ in sites}
for line in m.SRC.open():
    f = json.loads(line.strip("\x1e\n"))
    p, g = f["properties"], f["geometry"]
    if g["type"] != "LineString" or not (p.get("highway") in m.ROADS or p.get("waterway")):
        continue
    c = g["coordinates"]
    for r, to, half, lon, lat in sites:
        if abs(c[0][0] - lon) > .06 or abs(c[0][1] - lat) > .06:
            continue
        q = [to(x) for x in c]
        for (s1, d1), (s2, d2) in zip(q, q[1:]):
            L = math.hypot(s2 - s1, d2 - d1)
            if L < 1:
                continue
            ang = math.degrees(math.atan2(d2 - d1, s2 - s1))
            s, d = (s1 + s2) / 2, (d1 + d2) / 2
            diff = min(abs(ang), 180 - abs(ang))
            if diff <= 4 and abs(s) <= half + 100 and abs(d) <= 120:
                par[r["name"]][(p.get("name") or "", p.get("ref") or "", p.get("highway") or p.get("waterway"), round(d / 15) * 15)].append(L)
            if p.get("highway") in m.ROADS:
                b = (float(r["bearing"]) + ang * -1) % 90
                dist = math.hypot(max(0, abs(s) - half), d)
                if dist <= 200:
                    bins[r["name"]][0][int(b // 3) * 3] += L
                elif 700 <= dist <= 1500:
                    bins[r["name"]][1][int(b // 3) * 3] += L
for n in par:
    r = next(r for r, *_ in sites if r["name"] == n)
    print("==", n, "滑走路の傾き", round(float(r["bearing"]) % 90, 1))
    for k, v in sorted(par[n].items(), key=lambda x: -sum(x[1]))[:6]:
        print("   ", k, round(sum(v)))
    for lab, h in zip(("200 m 以内", "700-1500 m"), bins[n]):
        t = sum(h.values()) or 1
        print("   ", lab, [(k, round(v / t, 2)) for k, v in sorted(h.items(), key=lambda x: -x[1])[:4]])
