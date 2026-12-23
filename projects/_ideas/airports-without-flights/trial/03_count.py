"""97 空港に位置を付け、便の無い空港を滑走路、着陸の順位、島の人口で並べる。

入力: research/airports.csv (02 の出力)、<cache>/years.csv (01 の出力)、
  <cache>/osm/aero.geojsonseq と rw.geojsonseq (OpenStreetMap、ODbL。日本の抽出 2026-08-31 から osmium で aeroway=aerodrome と runway を抜いた物)
使い方 (メモリと CPU の上限を付けて):
  uv run --no-project --with 'shapely>=2' --with pyproj python -I projects/_ideas/airports-without-flights/trial/03_count.py tmp/.cache/airports-without-flights
出力: research/airports_all.csv
会社管理の 4 空港と千歳飛行場は「空港一覧」の PDF に個別の頁が無いので、滑走路をここに手で足す (各空港会社と国土交通省の資料の長さ)。
"""
import csv, json, sys
from pathlib import Path
from shapely.geometry import shape
from pyproj import Geod
C = Path(sys.argv[1]); R = Path(__file__).resolve().parents[1] / "research"
G = Geod(ellps="GRS80")
A = list(csv.DictReader(open(R / "airports.csv")))
for n, k, o, p, m in [("成田国際空港", "会社管理空港", "成田国際空港株式会社", "千葉県成田市", 4000), ("中部国際空港", "会社管理空港", "中部国際空港株式会社", "愛知県常滑市", 3500),
                      ("関西国際空港", "会社管理空港", "新関西国際空港株式会社", "大阪府泉佐野市", 4000), ("大阪国際空港", "会社管理空港", "新関西国際空港株式会社", "大阪府豊中市", 3000),
                      ("千歳飛行場", "共用空港", "防衛省", "北海道千歳市", 3000)]:
    A.append(dict(name=n, kind=k, owner=o, place=p, runway_m=m, runways="", pax_fy2025="", landings_fy2025=""))
Y = {}
for r in csv.DictReader(open(C / "years.csv")):
    if r["mode"] == "年度" and r["year"] == "2025":
        Y[r["name"]] = (int(r["landings"]), int(r["pax"]))
short = lambda n: n.replace("空港", "").replace("飛行場", "")
rw = [json.loads(l.strip("\x1e \n")) for l in open(C / "osm/rw.geojsonseq")]
rw = [(shape(f["geometry"]), f["properties"]) for f in rw if f["geometry"]["type"] == "LineString"]
ae = [json.loads(l.strip("\x1e \n")) for l in open(C / "osm/aero.geojsonseq")]
ae = [(shape(f["geometry"]).centroid, f["properties"]) for f in ae if f["properties"].get("aeroway") == "aerodrome"]
NOTE = {"礼文": "閉", "佐渡": "A", "福井": "A", "小値賀": "A", "上五島": "A", "慶良間": "A", "伊江島": "A", "岡南": "A", "八尾": "A", "大分県央": "A", "千歳": "隣", "粟国": "境目", "波照間": "境目"}
miss = []
for a in A:
    s = short(a["name"]); a["short"] = s; a["group"] = NOTE.get(s, "便あり")
    if s in Y:
        a["landings_fy2025"], a["pax_fy2025"] = Y[s]
    keys = {"松本": ("松本", "まつもと"), "美保": ("美保", "米子")}.get(s, (s,))
    c = [(p, q) for p, q in ae if any(x in (q.get(k) or "") for k in ("name", "official_name", "alt_name", "name:ja", "old_name") for x in keys)]
    c = [t for t in c if not (s == "千歳" and "新千歳" in (t[1].get("name") or ""))] or c
    c.sort(key=lambda t: (not (t[1].get("name") or "").replace("ＲＪ", "").startswith(s), len(t[1].get("name") or "")))
    if c:
        a["lon"], a["lat"] = round(c[0][0].x, 5), round(c[0][0].y, 5)
        near = [(G.geometry_length(g), g) for g, q in rw if G.inv(g.centroid.x, g.centroid.y, c[0][0].x, c[0][0].y)[2] < 3000]
        a["osm_runway_m"] = round(max([l for l, _ in near], default=0))
    else:
        miss.append(s)
print("空港", len(A), "位置なし", miss)
with open(R / "airports_all.csv", "w", newline="") as h:
    f = ["name", "short", "kind", "group", "owner", "place", "runway_m", "pax_fy2025", "landings_fy2025", "lon", "lat", "osm_runway_m"]
    w = csv.DictWriter(h, f, extrasaction="ignore"); w.writeheader(); w.writerows(A)
from collections import Counter
print(Counter(a["group"] for a in A))
L = sorted([a for a in A if a["landings_fy2025"] != ""], key=lambda a: -int(a["landings_fy2025"]))
print("着陸の順位 (千歳を除く)", len(L))
for i, a in enumerate(L, 1):
    if a["group"] != "便あり" or i % 10 == 0: print(i, a["short"], a["landings_fy2025"], a["pax_fy2025"], a["group"])
print("旅客 1 人以上", sum(int(a["pax_fy2025"]) > 0 for a in L))
import statistics as st
for g in ("便あり", "便なし"):
    v = [int(a["runway_m"]) for a in A if (a["group"] == "便あり") == (g == "便あり") and a["group"] not in ("境目", "隣")]
    print(g, len(v), "中央", st.median(v), "1000m以下", sum(x <= 1000 for x in v), "1500m以下", sum(x <= 1500 for x in v), "2000m以上", sum(x >= 2000 for x in v))
for a in sorted(A, key=lambda a: int(a["runway_m"])):
    if int(a["runway_m"]) <= 1500: print(a["short"], a["runway_m"], a.get("osm_runway_m"), a["group"], a["pax_fy2025"], a.get("lon"), a.get("lat"))
bad = [(a["short"], a["runway_m"], a.get("osm_runway_m")) for a in A if abs(int(a["runway_m"]) - (a.get("osm_runway_m") or 0)) > 120]
print("地図の長さと 120 m 以上違う", bad)
