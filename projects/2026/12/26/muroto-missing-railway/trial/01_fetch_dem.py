"""国土地理院の標高タイル (dem_png、ズーム 13) を室戸の周りだけ取る。

再現の手順 (リポジトリの根で):
  C=tmp/.cache/muroto-missing-railway
  osmium extract -b 133.3,33.15,134.95,34.35 -s complete_ways <japan-260831.osm.pbf> -o $C/osm/east.pbf
  python3 projects/2026/12/26/muroto-missing-railway/trial/01_fetch_dem.py
  osmium tags-filter $C/osm/east.pbf w/railway w/highway=motorway,trunk,primary,secondary,tertiary,unclassified,residential,*_link -o $C/osm/net.pbf
  osmium export $C/osm/net.pbf --geometry-types=linestring -f geojsonseq -x print_record_separator=false -o $C/osm/net.geojsonl
  python3 .../trial/02_national_gaps.py、03_rail_road.py、04_route_model.py、
  05_population.py <市区町村の境界の parquet>、06_travel_time.py、07_maps.py <都道府県の境界の parquet> の順
  05 の前に、e-Stat の地域メッシュ統計 (statsId=T000386 と T000609、code=4934,5033,5034,5133,5134) を $C/estat/<statsId>/ に展開する。
  境界の parquet は OSM から作ったもの (code5、pref、geometry の列)。
実データを読む処理はメモリと CPU に上限を掛けて流す。
1 枚ずつ取り、間を空ける。海だけのタイルは 404 が返るので空のファイルを置く。
"""
import math
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
OUT = ROOT / "tmp/.cache/muroto-missing-railway/dem"
Z = 13
W, S, E, N = 133.60, 33.22, 134.42, 33.68


def tile(lon, lat):
    n = 2 ** Z
    y = math.asinh(math.tan(math.radians(lat)))
    return int((lon + 180) / 360 * n), int((1 - y / math.pi) / 2 * n)


x0, y0 = tile(W, N)
x1, y1 = tile(E, S)
got = 0
for x in range(x0, x1 + 1):
    for y in range(y0, y1 + 1):
        p = OUT / f"{Z}_{x}_{y}.png"
        if p.exists():
            continue
        p.parent.mkdir(parents=True, exist_ok=True)
        try:
            with urllib.request.urlopen(
                f"https://cyberjapandata.gsi.go.jp/xyz/dem_png/{Z}/{x}/{y}.png", timeout=30
            ) as r:
                p.write_bytes(r.read())
                got += 1
        except urllib.error.HTTPError as e:
            if e.code != 404:
                raise
            p.write_bytes(b"")
        time.sleep(0.15)
print("tiles", x0, x1, y0, y1, "fetched", got)
