"""03 の「道が帯に重なる割合」が偶然でも出るかを調べる。

同じ長さ、同じ向きの帯を、滑走路から直角に 300 m から 1,500 m まで 150 m ずつ、両側にずらして同じ割合を測る。
海や山に入った帯では道が無く低く出るので、いちばん高い値と、中央の値の両方を見る。research/null.csv に書く。
"""
import csv
import importlib
import json
import math
from statistics import median

m = importlib.import_module("03_compare")
sites = [(r, *m.frame(r)) for r in csv.DictReader((m.RES / "runways.csv").open())]
OFF = [0] + [s * o for o in range(300, 1501, 150) for s in (1, -1)]
cov = {r["name"]: {o: set() for o in OFF} for r, *_ in sites}
for line in m.SRC.open():
    f = json.loads(line.strip("\x1e\n"))
    if f["geometry"]["type"] != "LineString" or f["properties"].get("highway") not in m.ROADS:
        continue
    c = f["geometry"]["coordinates"]
    for r, to, half, lon, lat in sites:
        if abs(c[0][0] - lon) > .06 or abs(c[0][1] - lat) > .06:
            continue
        q = [to(x) for x in c]
        for (s1, d1), (s2, d2) in zip(q, q[1:]):
            L = math.hypot(s2 - s1, d2 - d1)
            a = abs(math.degrees(math.atan2(d2 - d1, s2 - s1)))
            if L == 0 or min(a, 180 - a) > 4:
                continue
            n = max(1, int(L / 5))
            for i in range(n):
                t = (i + .5) / n
                s, d = s1 + (s2 - s1) * t, d1 + (d2 - d1) * t
                if abs(s) <= half:
                    for o in OFF:
                        if abs(d - o) <= 75:
                            cov[r["name"]][o].add(int((s + half) // 10))
with (m.RES / "null.csv").open("w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["name", "runway", "shifted_median", "shifted_max"])
    for r, to, half, *_ in sites:
        N = math.ceil(half * 2 / 10)
        v = [len(cov[r["name"]][o]) / N for o in OFF]
        row = [r["name"], round(v[0], 2), round(median(v[1:]), 2), round(max(v[1:]), 2)]
        w.writerow(row)
        print(row)
