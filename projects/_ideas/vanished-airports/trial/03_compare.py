"""滑走路の帯の上に、いまの道がどれだけ同じ向きで重なるかと、いま何があるかを数える。

- cover: 滑走路の中心線から左右 75 m の中に、向きの差が 4 度以内の道がある長さの割合。
  75 m は、滑走路の幅 (30〜45 m) に両側の着陸帯を足した幅の目安。建物の中を通る私道 (service) も別に数える。
- near / far: 道の長さのうち、向きが滑走路と平行か直角 (差 5 度以内) の割合。
  near は滑走路から 200 m 以内、far は 700〜1,500 m。near が far より大きければ、街の区画が滑走路の向きを受け継いでいる。
  ただし、滑走路が先にあった畑や道の向きに合わせて造られた所では、far も大きくなる。
"""
import csv
import json
import math
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
SRC = ROOT / "tmp/.cache/vanished-airports/osm/sites.geojsonseq"
RES = Path(__file__).resolve().parents[1] / "research"
ROADS = {"motorway", "trunk", "primary", "secondary", "tertiary", "unclassified", "residential", "living_street", "pedestrian"}


def frame(r):
    lon = (float(r["lon1"]) + float(r["lon2"])) / 2
    lat = (float(r["lat1"]) + float(r["lat2"])) / 2
    kx, ky = 111320 * math.cos(math.radians(lat)), 110950
    b = math.radians(float(r["bearing"]))
    ux, uy = math.sin(b), math.cos(b)
    half = float(r["length_m"]) / 2

    def to(p):
        dx, dy = (p[0] - lon) * kx, (p[1] - lat) * ky
        return dx * ux + dy * uy, dx * uy - dy * ux  # 滑走路に沿う向き、直角の向き
    return to, half, lon, lat


def main():
    sites = [(r, *frame(r)) for r in csv.DictReader((RES / "runways.csv").open())]
    cover = {r["name"]: {"road": set(), "service": set(), "water": set()} for r, *_ in sites}
    hist = {r["name"]: [0, 0, 0, 0] for r, *_ in sites}
    on = {r["name"]: defaultdict(float) for r, *_ in sites}
    for line in SRC.open():
        f = json.loads(line.strip("\x1e\n"))
        p, g = f["properties"], f["geometry"]
        if g["type"] == "LineString":
            c = g["coordinates"]
        elif g["type"] == "MultiPolygon":
            c = g["coordinates"][0][0]
        else:
            continue
        for r, to, half, lon, lat in sites:
            if abs(c[0][0] - lon) > .06 or abs(c[0][1] - lat) > .06:
                continue
            q = [to(x) for x in c]
            name = r["name"]
            if g["type"] == "MultiPolygon":
                n = p.get("name")
                inside = [x for x in q if abs(x[0]) <= half and abs(x[1]) <= 75]
                if n and inside:
                    kind = next((p[k] for k in ("amenity", "leisure", "office", "power", "building", "landuse") if k in p), "")
                    on[name][f"{n} ({kind})"] += len(inside)
                continue
            hw, ww = p.get("highway"), p.get("waterway")
            key = "road" if hw in ROADS else "service" if hw in ("service", "track", "footway", "cycleway", "path") else "water" if ww else None
            if not key:
                continue
            for (s1, d1), (s2, d2) in zip(q, q[1:]):
                L = math.hypot(s2 - s1, d2 - d1)
                if L == 0:
                    continue
                ang = abs(math.degrees(math.atan2(d2 - d1, s2 - s1)))
                diff = min(ang, 180 - ang)
                n = max(1, int(L / 5))
                for i in range(n):
                    t = (i + .5) / n
                    s, d = s1 + (s2 - s1) * t, d1 + (d2 - d1) * t
                    if abs(s) <= half and abs(d) <= 75 and diff <= 4:
                        cover[name][key].add(int((s + half) // 10))
                        if p.get("name") or p.get("ref"):
                            on[name][f"道: {p.get('name') or ''} {p.get('ref') or ''}"] += L / n
                    if key == "road":
                        dist = math.hypot(max(0, abs(s) - half), d)
                        grid = diff <= 5 or diff >= 85
                        if dist <= 200:
                            hist[name][0] += L / n * grid
                            hist[name][1] += L / n
                        elif 700 <= dist <= 1500:
                            hist[name][2] += L / n * grid
                            hist[name][3] += L / n
    with (RES / "alignment.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["name", "length_m", "cover_road", "cover_with_service", "cover_water", "near_grid", "far_grid", "near_road_km"])
        for r, to, half, *_ in sites:
            n, c, h = r["name"], cover[r["name"]], hist[r["name"]]
            N = math.ceil(half * 2 / 10)
            row = [n, r["length_m"], round(len(c["road"]) / N, 2), round(len(c["road"] | c["service"]) / N, 2), round(len(c["water"]) / N, 2),
                   round(h[0] / h[1], 2) if h[1] else "", round(h[2] / h[3], 2) if h[3] else "", round(h[1] / 1000, 1)]
            w.writerow(row)
            print(row)
            print("   ", [f"{k} {v:.0f}" for k, v in sorted(on[n].items(), key=lambda x: -x[1])[:16]])


if __name__ == "__main__":
    main()
