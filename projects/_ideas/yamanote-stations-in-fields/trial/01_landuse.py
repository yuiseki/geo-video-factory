"""山手線 30 駅のまわりの、1880 年ごろの土地の種類を数える。

再現の手順
1. HabsNiaes/habs_luccdb (GitHub、CC BY 4.0) の 5339/geojson/rapid5339{35,36,45,46}.geojson を
   tmp/.cache/yamanote-stations-in-fields/habs/5339xx.json に置く。
2. OpenStreetMap の日本の抽出から駅と線路だけを rail.geojson に書き出す
   (osmium extract -b 139.68,35.60,139.80,35.76、tags-filter n/railway=station w/railway=rail、export)。
3. リポジトリの根で python3 projects/_ideas/yamanote-stations-in-fields/trial/01_landuse.py
区分の名前は frogcat/habs-mvt の docs/index.html にある表から。区分 2 は「畑・空地」で、都心の空き地も入る。
"""
import sys
sys.dont_write_bytecode = True
import csv, json, math
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
CACHE = ROOT / "tmp/.cache/yamanote-stations-in-fields"
OUT = Path(__file__).parent / "out"
OUT.mkdir(exist_ok=True)

# いまの駅に続く駅が初めて開いた年 (貨物だけの開業を含む)
STATIONS = [("東京", 1914), ("神田", 1919), ("秋葉原", 1890), ("御徒町", 1925), ("上野", 1883), ("鶯谷", 1912),
            ("日暮里", 1905), ("西日暮里", 1971), ("田端", 1896), ("駒込", 1910), ("巣鴨", 1903), ("大塚", 1903),
            ("池袋", 1903), ("目白", 1885), ("高田馬場", 1910), ("新大久保", 1914), ("新宿", 1885), ("代々木", 1906),
            ("原宿", 1906), ("渋谷", 1885), ("恵比寿", 1901), ("目黒", 1885), ("五反田", 1911), ("大崎", 1901),
            ("品川", 1872), ("高輪ゲートウェイ", 2020), ("田町", 1909), ("浜松町", 1909), ("新橋", 1909), ("有楽町", 1910)]
GROUP = {1: "田", 2: "畑", 3: "畑", 4: "林", 11: "林", 5: "草", 6: "町", 7: "崖", 8: "水", 9: "水", 10: "水", 12: "水"}
KX, KY = 111320 * math.cos(math.radians(35.68)), 110950


def load_points():
    pts = []
    for m in ("533935", "533936", "533945", "533946"):
        for f in json.load(open(CACHE / f"habs/{m}.json"))["features"]:
            x, y = f["geometry"]["coordinates"]
            pts.append((x, y, int(f["properties"]["code"])))
    return pts


def load_stations():
    pos = {}
    for f in json.load(open(CACHE / "rail.geojson"))["features"]:
        p = f["properties"]
        if f["geometry"]["type"] == "Point" and p.get("railway") == "station" and "東日本旅客鉄道" in (p.get("operator") or ""):
            pos.setdefault(p.get("name"), []).append(f["geometry"]["coordinates"])
    return {n: (sum(c[0] for c in pos[n]) / len(pos[n]), sum(c[1] for c in pos[n]) / len(pos[n])) for n, _ in STATIONS}


def around(pts, lon, lat, r):
    c = Counter()
    for x, y, code in pts:
        if abs((x - lon) * KX) <= r and abs((y - lat) * KY) <= r and math.hypot((x - lon) * KX, (y - lat) * KY) <= r:
            c[code] += 1
    return c


def grouped(c):
    g = Counter()
    for k, v in c.items():
        g[GROUP[k]] += v
    n = sum(g.values())
    return {k: 100 * g[k] / n for k in ("畑", "田", "林", "草", "町", "水", "崖")}, n


if __name__ == "__main__":
    pts, pos = load_points(), load_stations()
    rows = []
    for r in (300, 500, 800, 1000):
        for name, year in STATIONS:
            g, n = grouped(around(pts, *pos[name], r))
            green = g["畑"] + g["田"] + g["林"] + g["草"]
            rows.append(dict(半径=r, 駅=name, 開業=year, 点=n, **{k: round(v) for k, v in g.items()}, 農地と林=round(green, 1),
                             いちばん=max(g, key=lambda k: g[k] + (g["草"] if k == "林" else 0))))
    with open(OUT / "landuse.csv", "w", newline="") as f:
        w = csv.DictWriter(f, rows[0].keys()); w.writeheader(); w.writerows(rows)
    print("半径 500 m")
    for x in rows:
        if x["半径"] == 500:
            print(*x.values())
    old = [n for n, _ in STATIONS if n not in ("西日暮里", "高輪ゲートウェイ")]
    print("基準を変えたときの駅の数 (28 駅のうち)")
    for r in (300, 500, 800, 1000):
        v = [x["農地と林"] for x in rows if x["半径"] == r and x["駅"] in old]
        s = [x for x in rows if x["半径"] == r and x["駅"] in old and x["いちばん"] == "畑"]
        print(r, {t: sum(a >= t for a in v) for t in (30, 40, 50, 60, 70, 80)}, "畑がいちばん広い", len(s))
    print("昔の駅の場所 (およその位置)")
    for n, lon, lat in (("渋谷 1885", 139.7030, 35.6553), ("品川 1872", 139.7390, 35.6262)):
        print(n, {k: round(v) for k, v in grouped(around(pts, lon, lat, 500))[0].items()})
