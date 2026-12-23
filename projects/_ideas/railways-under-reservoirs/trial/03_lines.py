"""旧版の 5 万分の 1 地形図から読んだ昔の線路を緯度経度に直し、いまの湖の形の中を通る長さを測る。

再現の手順 (リポジトリの根で): 01_overlay.py を先に実行し、旧版地図を oldmap.py の説明のとおりに置く。
川: osmium tags-filter japan-260831.osm.pbf w/waterway=river -o river.osm.pbf
    osmium export river.osm.pbf -f geojsonseq --geometry-types=linestring -o river.seq
systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- python3 <このファイル>

読み取り方
- read: 旧版地図の線路の記号を目でなぞった折れ線。読み取りと位置合わせの誤差は 50 から 100 m
- osm: OpenStreetMap の廃線の線 (八ッ場、八田原、大夕張)。旧版地図には、まだ線路が無いか、載っていない
- river: 線路の載った版が手に入らない所。湖の中の川の線の長さを代わりに使う。谷に沿うので近い値になるが、見積もりでしかない
データ: 五万分一地形圖 (陸地測量部、パブリックドメイン、スタンフォード大学公開)、OpenStreetMap (ODbL)
出力: research/lines.geojson、research/lengths.csv
"""
import csv, json, math
from pathlib import Path
import geopandas as gpd
import pandas as pd
from shapely.geometry import LineString, Point, box, shape, mapping
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parents[1]
C = HERE.parents[2] / "tmp/.cache/railways-under-reservoirs"
# 名前: (中心の経度, 緯度, 幅 m, 高さ m, m/px, 画素の折れ線)
READ = {
    "湯田": (140.86, 39.297, 7500, 3500, 5, [(0, 230), (130, 240), (165, 250), (215, 270), (330, 235), (440, 205), (550, 190), (640, 225), (740, 280), (790, 310), (880, 335), (960, 348), (1050, 350), (1110, 340)]),
    "草木": (139.375, 36.555, 6000, 9000, 6, [(440, 1025), (475, 970), (530, 905), (530, 800), (570, 760), (560, 680), (580, 590), (590, 520), (590, 450), (640, 425), (700, 385), (760, 350), (800, 310)]),
    "金山": (142.455, 43.133, 9000, 5000, 6, [(585, 475), (595, 510), (578, 580), (590, 625), (630, 615), (645, 560), (665, 480), (700, 440), (740, 435), (790, 475), (830, 465), (870, 415), (950, 385), (1010, 365), (1060, 330), (1100, 240), (1150, 170), (1230, 120), (1300, 75)]),
    "金山東": (142.52, 43.155, 4000, 4000, 6, [(60, 400), (100, 418), (150, 430), (210, 395), (270, 330), (330, 280), (400, 200), (470, 135), (530, 108), (600, 120), (666, 130)]),
    "滝里": (142.32, 43.437, 7000, 7000, 6, [(160, 440), (175, 385), (215, 365), (260, 390), (320, 430), (400, 438), (500, 443), (560, 480), (600, 530), (650, 600), (690, 670), (705, 750), (715, 850), (730, 960), (800, 1040), (860, 1110)]),
    "大川北": (139.91, 37.352, 5000, 4000, 5, [(740, 40), (700, 150), (650, 330), (680, 400), (670, 460), (640, 490), (560, 520), (530, 560), (530, 640), (570, 700), (590, 740)]),
    "大川南": (139.90, 37.315, 5000, 6000, 5, [(808, 130), (810, 240), (808, 330), (780, 380), (700, 420), (680, 470), (660, 560), (640, 590), (590, 605), (530, 620), (480, 660)]),
    "沼田": (141.93, 43.93, 5000, 6000, 5, [(440, 1010), (395, 950), (340, 880), (312, 800), (312, 720), (345, 640), (400, 520), (435, 455), (460, 380), (500, 335)]),
}
# ダム: (湖を選ぶ点と半径 km, 方法, 使う折れ線または OSM の名前)
DAMS = {"佐久間": ((137.80, 35.14), 8, "river", ["天竜川"]), "湯田": ((140.84, 39.30), 6, "read", ["湯田"]), "草木": ((139.38, 36.56), 3, "read", ["草木"]),
        "金山": ((142.50, 43.14), 6, "read", ["金山", "金山東"]), "滝里": ((142.31, 43.43), 4, "read", ["滝里"]), "糠平": ((143.20, 43.40), 5, "river", ["音更川"]),
        "大川": ((139.916, 37.336), 2.2, "read", ["大川北", "大川南"]), "八田原": ((133.14, 34.60), 4, "osm", ["福塩線"]), "八ッ場": ((138.69, 36.547), 4, "osm", ["吾妻線"]),
        "長島": ((138.17, 35.165), 2.0, "river", ["大井川"]), "夕張シューパロ": ((142.12, 43.04), 9, "osm", ["大夕張鉄道線"]), "沼田": ((141.92, 43.93), 4, "read", ["沼田"])}


def ll(v):
    lo, la, w, h, r, p = v
    kx, ky = 111320 * math.cos(math.radians(la)), 111050
    return LineString([(lo + (x - w / r / 2) * r / kx, la - (y - h / r / 2) * r / ky) for x, y in p])


def seq(name, keep):
    out = []
    for l in open(C / name, encoding="utf8"):
        f = json.loads(l.lstrip("\x1e")); p = f["properties"]
        t = keep(p)
        if t:
            out.append((t, p, shape(f["geometry"])))
    return out


lakes = gpd.read_file(C / "lakes.gpkg")
G = lakes.crs.get_geod()
rail = seq("rail.seq", lambda p: " ".join(str(p.get(k, "")) for k in ("name", "old_name", "abandoned:name")) if p.get("railway") in ("abandoned", "razed", "disused", "dismantled") or any(k.endswith(":railway") for k in p) else "")
river = seq("river.seq", lambda p: p.get("name", ""))
rows, feats = [], []
for dam, (c, km, how, names) in DAMS.items():
    k = math.cos(math.radians(c[1])) * 111.3
    zone = box(c[0] - km / k, c[1] - km / 111, c[0] + km / k, c[1] + km / 111)
    near = lakes[lakes.intersects(zone)]
    near = near[near.lake != ""] if (near.lake != "").any() else near
    lake = unary_union(near.sort_values("km2").tail(1).geometry.values).buffer(0)
    if how == "read":
        ln = [ll(READ[n]) for n in names]
        if dam == "金山":  # 2 枚の図幅の重なりは、西の版を東経 142.5 度の図郭で切る
            ln[0] = ln[0].intersection(box(142, 43, 142.5, 44)); ln[1] = ln[1].intersection(box(142.5, 43, 143, 44))
        if dam == "大川":  # 図郭 (日本測地系の北緯 37 度 20 分 = 37.3363 度) で分ける
            ln[0] = ln[0].intersection(box(139, 37.3363, 140, 38)); ln[1] = ln[1].intersection(box(139, 37, 140, 37.3363))
    else:
        ln = [g.intersection(zone) for n, p, g in (rail if how == "osm" else river) if any(q in n for q in names) and g.intersects(zone)]
    u = unary_union(ln)
    ins = u.intersection(lake)
    wide = u.intersection(lake.buffer(0.0009))  # 約 100 m 広げた湖
    thin = u.intersection(lake.buffer(-0.0007))
    m = [G.geometry_length(x) / 1000 for x in (ins, thin, wide)]
    rows.append(dict(dam=dam, method=how, km_in_lake=round(m[0], 2), km_low=round(m[1], 2), km_high=round(m[2], 2), lake_km2=round(near.km2.max(), 2)))
    print(rows[-1])
    feats.append(dict(type="Feature", properties=dict(dam=dam, method=how), geometry=mapping(u)))
(HERE / "research").mkdir(exist_ok=True)
(HERE / "research/lines.geojson").write_text('{"type":"FeatureCollection","features":[\n' + ",\n".join(json.dumps(f, ensure_ascii=False, separators=(",", ":")) for f in feats) + "\n]}\n", encoding="utf8")
with open(HERE / "research/lengths.csv", "w", newline="", encoding="utf8") as f:
    w = csv.DictWriter(f, rows[0].keys()); w.writeheader(); w.writerows(rows)
