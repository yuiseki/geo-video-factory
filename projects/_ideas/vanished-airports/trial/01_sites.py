"""昔の空港と飛行場の滑走路の両端を、空中写真で読んだ値から緯度経度に直し、長さと向きを出す。

再現の手順 (リポジトリの根で、1 つずつ順に):
  python3 projects/_ideas/vanished-airports/trial/01_sites.py
  python3 projects/_ideas/vanished-airports/trial/02_roads.py
  python3 projects/_ideas/vanished-airports/trial/03_compare.py
  python3 projects/_ideas/vanished-airports/trial/04_streets.py
  python3 projects/_ideas/vanished-airports/trial/05_pairs.py
  python3 projects/_ideas/vanished-airports/trial/06_moves.py
  python3 projects/_ideas/vanished-airports/trial/07_null.py
06 の全国の地図は、jp-admin-2026-09 の parquet のフォルダを環境変数 JP_ADMIN_DIR で渡したときだけ描く。
02 は osmium-tool と、日本の OSM の抽出 (環境変数 OSM_PBF で場所を渡す) が要る。

READ は、地理院の年代別の空中写真を、中心 (lon, lat) と横幅 (m) で正方形に切り出し、
滑走路の舗装の両端を目で読んだ値 (横と縦の割合、左上が 0)。読みの誤差は端ごとに 20 m ほど。
OSM は、OpenStreetMap にいまも滑走路の線が残る所の両端。
"""
import csv
import json
import math
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
CACHE = ROOT / "tmp/.cache/vanished-airports"
OUT = Path(__file__).resolve().parents[1] / "research/runways.csv"

READ = {
    # 名前: (種類, 中心 lon, lat, 幅 m, 端1, 端2, 写真)
    "大分": ("ア", 131.6275, 33.2526, 1600, (.170, .355), (.862, .652), "ort_old10"),
    "鹿児島": ("ア", 130.557, 31.5543, 2200, (.455, .115), (.535, .870), "ort_old10"),
    "熊本": ("ア", 130.762, 32.804, 2000, (.360, .435), (.885, .145), "ort_old10"),
    "高松": ("ア", 134.0696, 34.2939, 2000, (.222, .570), (.800, .443), "gazo1"),
    "秋田": ("ア", 140.0656, 39.700, 2400, (.383, .190), (.590, .765), "gazo1"),
    "北九州": ("ア", 130.945, 33.837, 2400, (.233, .465), (.845, .590), "gazo1"),
    "帯広": ("ア", 143.1585, 42.8905, 2200, (.195, .305), (.812, .705), "gazo1"),
    "女満別": ("ア", 144.160, 43.9035, 2000, (.595, .230), (.680, .875), "gazo1"),
    "奄美": ("ア", 129.6958, 28.4203, 1900, (.585, .185), (.405, .808), "gazo1"),
    "南大東": ("ア", 131.2434, 25.8443, 1600, (.165, .385), (.885, .660), "gazo1"),
    "多良間": ("ア", 124.7061, 24.6429, 1600, (.603, .290), (.385, .820), "gazo1"),
    "長崎": ("ア", 129.934, 32.9286, 2200, (.483, .235), (.530, .800), "ort_old10"),
    # 広島は写真の南の端で滑走路が切れるので、北の端から同じ向きに 1,800 m (最後の長さ) を取った
    "広島": ("ア", 132.4165, 34.370, 2600, (.572, .315), (.2395, .922), "gazo1"),
    "読谷": ("イ", 127.745, 26.396, 2600, (.585, .125), (.552, .935), "gazo1"),
}
FROM_OSM = {  # 名前: (種類, おおよその位置)
    "種子島": ("ア", 130.9513, 30.5453),
    "石垣": ("ア", 124.1872, 24.3447), "南紀白浜": ("ア", 135.3556, 33.6655),
    "岡山": ("ア", 133.933, 34.591),
}


def meters(lat):
    return 111320 * math.cos(math.radians(lat)), 110950


def measure(a, b):
    kx, ky = meters((a[1] + b[1]) / 2)
    dx, dy = (b[0] - a[0]) * kx, (b[1] - a[1]) * ky
    return math.hypot(dx, dy), math.degrees(math.atan2(dx, dy)) % 180


def osm_runways():
    """aero.osm.pbf は aeroway と、その廃止の印だけを抜いた物 (02 の冒頭を参照)。"""
    out = subprocess.run(["osmium", "export", str(CACHE / "osm/aero.osm.pbf"), "-f", "geojsonseq",
                          "--geometry-types=linestring"], capture_output=True, text=True, check=True)
    for line in filter(None, out.stdout.split("\n")):
        f = json.loads(line.strip("\x1e"))
        p = f["properties"]
        if "runway" in (p.get("aeroway"), p.get("abandoned:aeroway"), p.get("disused:aeroway")):
            yield f["geometry"]["coordinates"]


def main():
    rows = []
    for name, (kind, lon, lat, w, e1, e2, src) in READ.items():
        kx, ky = meters(lat)
        ends = [(lon + (x - .5) * w / kx, lat + (.5 - y) * w / ky) for x, y in (e1, e2)]
        rows.append((name, kind, *ends, src))
    lines = list(osm_runways())
    for name, (kind, lon, lat) in FROM_OSM.items():
        kx, ky = meters(lat)
        c = min(lines, key=lambda c: abs((c[0][0] + c[-1][0]) / 2 - lon) * kx + abs((c[0][1] + c[-1][1]) / 2 - lat) * ky)
        rows.append((name, kind, tuple(c[0]), tuple(c[-1]), "OSM"))
    with OUT.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["name", "kind", "lon1", "lat1", "lon2", "lat2", "length_m", "bearing", "source"])
        for name, kind, a, b, src in rows:
            length, brg = measure(a, b)
            w.writerow([name, kind, *(round(v, 5) for v in (*a, *b)), round(length), round(brg, 1), src])
            print(name, round(length), round(brg, 1), src)


if __name__ == "__main__":
    main()
