"""操車場だった構内の中を 4 m の升目に分け、OSM の線路、建物、土地の使い方を重ねて、用途ごとの広さを出す。

再現の手順 (リポジトリの根で、01_yards.py の後):
  1. 国内の OSM の抽出 (2026-08-31) から、各構内の外側 300 m ほどを osmium extract -s smart で切り出す。
  2. osmium export yards.osm.pbf -o yards.geojsonseq -a type,id
  3. systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
       python3 projects/_ideas/former-rail-yards/trial/02_use.py
線路: 使っている線路 (railway=rail) から 10 m の帯。線路どうしのすき間が 24 m までなら、間も線路の敷地とみなす。
ほかの用途は、線路の帯の外だけに塗る。同じ升に重なったら、下の CLASSES で後に書いた物を優先する。
どれにも当たらない升は「不明」とし、写真で見る。landuse=railway は広めに塗られるので使わない。
"""
import csv
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from shapely import STRtree
from shapely.geometry import shape
from shapely.geometry import box

HERE = Path(__file__).resolve().parent
CACHE = HERE.parents[3] / "tmp/.cache/former-rail-yards"
CELL = 4.0
CLASSES = ["不明", "住宅", "工場と倉庫", "空き地と草木", "公園と競技場", "店と事務所", "学校、病院、役所", "そのほかの建物", "道路と駐車場", "太陽光", "線路"]
ID = {c: i for i, c in enumerate(CLASSES)}


def classify(t):
    g = t.get
    if g("power") in ("plant", "generator") and "solar" in str(t):
        return "太陽光"
    if g("amenity") in ("school", "university", "college", "hospital", "clinic", "townhall", "library", "courthouse", "kindergarten", "community_centre", "fire_station", "police", "conference_centre", "arts_centre") or g("office") == "government" or g("building") in ("hospital", "school", "university", "government", "public", "civic"):
        return "学校、病院、役所"
    if g("leisure") in ("park", "pitch", "stadium", "sports_centre", "garden", "playground", "track", "sports_hall") or g("landuse") == "recreation_ground" or g("building") in ("stadium", "sports_hall", "sports_centre") or g("tourism") == "museum":
        return "公園と競技場"
    if g("shop") or g("landuse") in ("retail", "commercial") or g("building") in ("retail", "commercial", "office", "supermarket", "hotel") or g("tourism") == "hotel":
        return "店と事務所"
    if g("landuse") == "residential" or g("building") in ("house", "apartments", "residential", "detached", "dormitory"):
        return "住宅"
    if g("landuse") == "industrial" or g("building") in ("industrial", "warehouse"):
        return "工場と倉庫"
    if g("landuse") in ("brownfield", "greenfield", "construction", "grass", "meadow", "forest", "farmland") or g("natural") in ("scrub", "grassland", "wood", "heath", "water", "wetland"):
        return "空き地と草木"
    if g("amenity") == "parking":
        return "道路と駐車場"
    if g("building"):
        return "そのほかの建物"
    return None


yards = json.loads((CACHE / "yards.json").read_text())
geoms, kinds, names = [], [], []
ROAD = {"motorway": 20, "trunk": 18, "primary": 16, "secondary": 14, "tertiary": 10, "residential": 6, "unclassified": 6, "service": 5}
with open(CACHE / "yards.geojsonseq") as f:
    for line in f:
        o = json.loads(line.strip("\x1e\n"))
        t = o["properties"]
        gt = o["geometry"]["type"]
        if gt == "LineString" and t.get("railway") == "rail":
            k = ("線路", 10)
        elif gt == "LineString" and t.get("highway") in ROAD and t.get("tunnel") is None:
            k = ("道路と駐車場", ROAD[t["highway"]] / 2)
        elif "Polygon" in gt and classify(t):
            k = (classify(t), 0)
        else:
            continue
        geoms.append(shape(o["geometry"]))
        kinds.append(k)
        names.append(t.get("name", ""))
tree = STRtree(geoms)
rows = []
for n, y in yards.items():
    ring = y["ring"]
    la0 = min(p[1] for p in ring)
    lo0 = min(p[0] for p in ring)
    kx, ky = 111320 * math.cos(math.radians(la0)), 110940
    W = int((max(p[0] for p in ring) - lo0) * kx / CELL) + 20
    H = int((max(p[1] for p in ring) - la0) * ky / CELL) + 20

    def px(c):
        return [((p[0] - lo0) * kx / CELL + 10, H - 10 - (p[1] - la0) * ky / CELL) for p in c]

    def mask(g, r):
        im = Image.new("1", (W, H))
        d = ImageDraw.Draw(im)
        for p in getattr(g, "geoms", [g]):
            if p.geom_type == "Polygon":
                d.polygon(px(p.exterior.coords), fill=1)
                for h in p.interiors:
                    d.polygon(px(h.coords), fill=0)
            else:
                d.line(px(p.coords), fill=1, width=max(1, round(2 * r / CELL)))
        return np.array(im)

    inside = Image.new("1", (W, H))
    ImageDraw.Draw(inside).polygon(px(ring), fill=1)
    inside = np.array(inside)
    grid = np.zeros((H, W), int)
    rail = np.zeros((H, W), bool)
    hit = tree.query(box(lo0 - 5e-4, la0 - 5e-4, max(p[0] for p in ring) + 5e-4, max(p[1] for p in ring) + 5e-4))
    seen = {}
    for i in sorted(hit, key=lambda i: ID[kinds[i][0]]):
        c, r = kinds[i]
        m = mask(geoms[i], r)
        if c == "線路":
            rail |= m
        else:
            grid[m] = ID[c]
            a = (m & inside).sum() * CELL ** 2
            if names[i] and a > 3000 and geoms[i].geom_type != "LineString":
                seen[names[i]] = max(seen.get(names[i], 0), a / 1e4)
    grid[ndimage.binary_closing(rail, iterations=3)] = ID["線路"]
    g8 = Image.fromarray((np.where(inside, grid, 255)).astype(np.uint8))
    (CACHE / 'grid').mkdir(exist_ok=True)
    g8.save(CACHE / 'grid' / f'{n}.png')
    y['origin'] = [lo0, la0, H]
    cnt = np.bincount(grid[inside], minlength=len(CLASSES)) * CELL ** 2 / 1e4
    rows.append([n, y["cls"], int(y["big"]), round(cnt.sum(), 1)] + [round(v, 1) for v in cnt])
    top = sorted(zip(cnt / cnt.sum() * 100, CLASSES), reverse=True)[:5]
    print(n, f"{cnt.sum():.0f}ha", " ".join(f"{c}{p:.0f}" for p, c in top), "|", "、".join(f"{k}{v:.1f}" for k, v in sorted(seen.items(), key=lambda x: -x[1])[:7]))
with open(HERE.parent / "research/use_osm.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["name", "class", "large", "area_ha"] + CLASSES)
    w.writerows(rows)
(CACHE / "grid.json").write_text(json.dumps({n: y["origin"] for n, y in yards.items()}, ensure_ascii=False))
big = np.array([r[4:] for r in rows if r[2]]).sum(0)
print("合計", {c: (round(v), f"{v / big.sum():.0%}") for c, v in zip(CLASSES, big)}, round(big.sum()))
