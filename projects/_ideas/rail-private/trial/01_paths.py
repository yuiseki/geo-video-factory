"""私鉄の 3 本のショートの線を取り出す。鉄道は国土数値情報 N02-25 (CC BY 4.0)、建物と敷地の形は OpenStreetMap (ODbL)。

リポジトリの直下で、メモリの上限を掛けて流す。
  systemd-run --user --scope -q -p MemoryMax=4G -p MemorySwapMax=0 -p CPUQuota=200% -- python3 projects/_ideas/rail-private/trial/01_paths.py
建物と敷地の入力は、手元の日本の抽出 (japan-260831.osm.pbf) から、先に作っておく (上限は 8G。6G では足りなかった)。
  osmium extract -b 139.755,35.700,139.79,35.735 -s complete_ways -o ueno.osm.pbf japan-260831.osm.pbf
  osmium extract -b 139.692,35.685,139.708,35.700 -s complete_ways -o shinjuku.osm.pbf japan-260831.osm.pbf
  osmium tags-filter ueno.osm.pbf nwr/tourism nwr/amenity=university,place_of_worship,library,school,grave_yard,theatre nwr/landuse=religious,cemetery nwr/building w/highway -o tmp/.cache/rail-private/u.osm.pbf
  osmium tags-filter shinjuku.osm.pbf nwr/building nwr/railway -o tmp/.cache/rail-private/s.osm.pbf
出力: projects/2026/12/24/shorts-ideas/out/data/line-shapes-rp-*.json
"""

import importlib.util
import json
import subprocess
from pathlib import Path

spec = importlib.util.spec_from_file_location("january", Path(__file__).resolve().parents[2] / "line-shapes/trial/04_january.py")
J = importlib.util.module_from_spec(spec)
spec.loader.exec_module(J)
P, EAST = J.P, J.EAST
SEIBU, KEISEI, SOTETSU = "西武鉄道", "京成電鉄", "相模鉄道"

# 名前: ([路線名], 会社, 順に通る駅)
JOBS = {
    "rp-seibu": (["新宿線"], SEIBU, ["高田馬場", "西武新宿"]),
    "rp-yamanote": (["山手線"], EAST, ["高田馬場", "新宿", "渋谷"]),
    "rp-keisei": (["本線"], KEISEI, ["日暮里", "京成上野"]),
    "rp-sotetsu": (["相鉄本線"], SOTETSU, ["海老名", "二俣川", "西谷", "横浜"]),
    "rp-new": (["相鉄新横浜線"], SOTETSU, ["西谷", "羽沢横浜国大"]),
    "rp-jr": (["東海道線", "山手線"], EAST, ["羽沢横浜国大", "武蔵小杉", "西大井", "大崎", "恵比寿", "渋谷", "新宿"]),
    "rp-tokaido": (["東海道線"], EAST, ["横浜", "鶴見", "川崎", "品川"]),
}

PLACES = {  # 画に塗る敷地。名前は OpenStreetMap の名前
    "東京国立博物館": "博物館",
    "恩賜上野動物園": "動物園",
    "寛永寺": "寛永寺",
    "東京都美術館": "美術館",
    "台東区立上野中学校": "学校",
}
ROADS = {"primary", "secondary", "tertiary", "unclassified", "residential", "pedestrian"}


def features(name, kind):
    cmd = f"osmium export tmp/.cache/rail-private/{name}.osm.pbf --geometry-types={kind} -f geojsonseq -x print_record_separator=false"
    return [json.loads(t) for t in subprocess.check_output(cmd.split(), text=True).splitlines()]


def osm():
    """上野の敷地と道、新宿の大きい建物。"""
    from pyproj import Transformer
    from shapely import Polygon

    t = Transformer.from_crs(4326, 6677, always_xy=True)
    ueno = {"places": {}, "roads": []}
    for f in features("u", "polygon"):
        n = f["properties"].get("name", "")
        if n in PLACES:
            ueno["places"].setdefault(PLACES[n], []).extend(x[0] for x in f["geometry"]["coordinates"])
    assert set(ueno["places"]) == set(PLACES.values())
    for f in features("u", "linestring"):
        c = f["geometry"]["coordinates"]
        if f["properties"].get("highway") in ROADS:
            ueno["roads"].append(c)
    J.save("rp-ueno-osm", **ueno)
    town = {"est": [], "buildings": []}
    for f in features("s", "polygon"):
        p = f["properties"]
        if "building" not in p:
            continue
        for x in f["geometry"]["coordinates"]:
            if p.get("name") == "ルミネエスト新宿":
                town["est"].append(x[0])
            elif Polygon([t.transform(*v) for v in x[0]]).area > 250:
                town["buildings"].append(x[0])
    assert town["est"]
    J.save("rp-shinjuku-osm", **town)
    return ueno, t


if __name__ == "__main__":
    got = {}
    rail = json.loads((P.N02 / "N02-25_RailroadSection.geojson").read_text())["features"]
    stations = json.loads((P.N02 / "N02-25_Station.geojson").read_text())["features"]
    for name, (lines, owner, names) in JOBS.items():
        at = {}
        for f in stations:
            q, c = f["properties"], f["geometry"]["coordinates"]
            if q["N02_003"] in lines and q["N02_004"] == owner and q["N02_005"] in names:
                at[q["N02_005"]] = c[len(c) // 2]
        p = got[name] = P.route(P.graph(rail, lines, owner), [at[n] for n in names])
        print(name, f"{len(p)} 点、線路 {J.length(p):.2f} km、直線 {P.km(p[0], p[-1]):.2f} km")
        J.save(name, line=dict(path=p, km=J.length(p), straight=P.km(p[0], p[-1]), stations={n: at[n] for n in names}))
    from shapely import LineString, Polygon

    ueno, t = osm()
    way = LineString([t.transform(*v) for v in got["rp-keisei"]])
    for n, rings in ueno["places"].items():
        part = [Polygon([t.transform(*v) for v in q]).buffer(0) for q in rings]
        print(f"京成の線が {n} の敷地に重なる長さ {sum(way.intersection(q).length for q in part):.0f} m、いちばん近い所 {min(way.distance(q) for q in part):.0f} m")
