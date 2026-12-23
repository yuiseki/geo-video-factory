"""「できた時に町の外だった駅」を数え、乗客の順位と町村の人口密度を出す。

再現の手順 (リポジトリの根で実行。01_landuse.py の手順のあと)
1. data/reading_1909.csv は、1909 年ごろの 2 万分の 1 地形図を、駅から 500 m の中の 200 m おき 21 点で人が読んだ値。
2. data/passengers.csv、data/town_population.csv は、国会図書館の資料を写した値 (出典は research/findings.md)。
3. green.geojson は、OpenStreetMap の日本の抽出から公園、林、草地、墓地の面を取り出したもの
   (osmium tags-filter a/leisure=park,garden,golf_course,pitch a/natural=wood,grassland,scrub,water
    a/landuse=forest,grass,meadow,farmland,orchard,cemetery,recreation_ground)。
4. python3 projects/_ideas/yamanote-stations-in-fields/trial/03_judge.py
開業の年の割合は、1880 年と 1909 年の間を直線で結んで出す。直線で変わったというのは仮説。
"""
import csv, importlib, math, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).parent))
L = importlib.import_module("01_landuse")
D = Path(__file__).parent / "data"
read = lambda n: list(csv.DictReader(open(D / n)))
num = lambda s: float(s) if s else None


def green1880(pts, pos, name, skip=None):
    g, n = 0, 0
    for x, y, c in pts:
        if math.hypot((x - pos[name][0]) * L.KX, (y - pos[name][1]) * L.KY) <= 500:
            n += 1
            g += L.GROUP[c] in ("畑", "田", "林", "草") and not (skip is not None and skip(x, y))
    return 100 * g / n


def main():
    pts, pos = L.load_points(), L.load_stations()
    year = dict(L.STATIONS)
    rows = []
    for r in read("reading_1909.csv"):
        n = r["駅"]; a = green1880(pts, pos, n)
        b = [100 * int(r[k]) / int(r["全部の点"]) for k in ("農地と林の点_低い読み", "農地と林の点_高い読み")]
        t = min(1, (year[n] - 1880) / 29)
        lo, hi = (a + (x - a) * t for x in b)
        rows.append((n, year[n], round(a), round(sum(b) / 2), round(lo), round(hi), (lo + hi) / 2))
    rows.sort(key=lambda r: -r[-1])
    print("駅 開業 1880年 1909年 開業の年(低い読み、高い読み)")
    for r in rows:
        print(*r[:6], "町の外" if r[-1] >= 50 else "境目" if r[-1] >= 30 else "町")
    for t in (30, 40, 50, 60, 70):
        print("しきい値", t, "低い読み", sum(r[4] >= t for r in rows), "中", sum(r[6] >= t for r in rows), "高い読み", sum(r[5] >= t for r in rows))
    with open(L.OUT / "opening.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["駅", "開業", "1880年の農地と林", "1909年の農地と林", "開業の年_低い読み", "開業の年_高い読み", "判定"])
        for r in rows:
            w.writerow([*r[:6], "町の外" if r[-1] >= 50 else "境目" if r[-1] >= 30 else "町"])

    import geopandas as gpd
    from shapely.geometry import Point
    g = gpd.read_file(L.CACHE / "green.geojson").to_crs(6677)
    cem = g[g.get("landuse") == "cemetery"].buffer(15).union_all()
    P = lambda x, y: gpd.GeoSeries([Point(x, y)], crs=4326).to_crs(6677).iloc[0]
    print("日暮里 1880年", round(green1880(pts, pos, "日暮里"), 1), "いまの墓地の点を除くと", round(green1880(pts, pos, "日暮里", lambda x, y: cem.contains(P(x, y))), 1))
    u = g[~g["natural"].isin(["water"])].buffer(0).union_all()
    now = sorted(((n, round(100 * u.intersection(P(*pos[n]).buffer(500)).area / (math.pi * 250000), 1)) for n in pos), key=lambda v: -v[1])
    print("いまの公園、林、草地、墓地の割合 (半径 500 m、OSM)", now)

    q = {r["駅"]: r for r in read("passengers.csv")}
    for k in ("1903年の旅客収入_円", "1910年の旅客運賃_円", "1930年の1日の乗車", "2024年度の1日の乗車"):
        v = sorted(((num(r[k]), n) for n, r in q.items() if num(r[k])), reverse=True)
        print(k, [f"{i + 1}{n} {x:,.0f}" for i, (x, n) in enumerate(v)])
    for n in ("目黒", "目白", "渋谷", "新宿"):
        d = int(q[n]["1885年の乗車"]) / int(q[n]["1885年の営業日数"])
        print(n, "1885 年は 1 日", round(d, 1), "1930 年は", round(int(q[n]["1930年の1日の乗車"]) / d), "倍、2024 年度は", round(int(q[n]["2024年度の1日の乗車"]) / d), "倍")

    print("人口密度が 1 平方キロ 4,000 人を超えた最初の年 (表にある年だけ)")
    for r in read("town_population.csv"):
        d = {k: num(v) / float(r["面積_km2"]) for k, v in r.items() if k[:2] in ("18", "19") and v}
        print(r["町村"], r["駅"], next(k for k, v in d.items() if v >= 4000), {k: round(v) for k, v in d.items()})


if __name__ == "__main__":
    main()
