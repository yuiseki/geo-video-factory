"""「東北新幹線は、なぜ、そこを通る？」の 3 本の線を取り出す。鉄道は国土数値情報 N02-25 (CC BY 4.0)、上野公園と池の形は OpenStreetMap (ODbL)。

リポジトリの直下で、メモリの上限を掛けて流す。
  systemd-run --user --scope -q -p MemoryMax=4G -p MemorySwapMax=0 -p CPUQuota=200% -- python3 projects/_ideas/shin-tohoku/trial/01_paths.py
公園の入力は、手元の日本の抽出 (japan-260831.osm.pbf) から、先に作っておく。
  osmium extract -b 139.755,35.695,139.79,35.74 -s smart -o ueno.osm.pbf japan-260831.osm.pbf
  osmium tags-filter ueno.osm.pbf nwr/leisure=park wr/natural=water -o tmp/.cache/shin-tohoku/park.osm.pbf
出力: projects/2026/12/24/shorts-ideas/out/data/line-shapes-sh-*.json
"""

import importlib.util
import json
import subprocess
from pathlib import Path

spec = importlib.util.spec_from_file_location("january", Path(__file__).resolve().parents[2] / "line-shapes/trial/04_january.py")
J = importlib.util.module_from_spec(spec)
spec.loader.exec_module(J)
P, EAST = J.P, J.EAST
HOKKAIDO, AOIMORI = "北海道旅客鉄道", "青い森鉄道"

# 名前: (路線名, 会社, 順に通る駅)。埼京線の赤羽から大宮までは、データでは東北線に入っている。赤羽駅と大宮駅の位置は、下の ends で決める
JOBS = {
    "sh-ueno": ("東北新幹線", EAST, ["東京", "上野", "大宮"]),
    "sh-saikyo": ("東北線", EAST, ["赤羽", "北赤羽", "浮間舟渡", "戸田公園", "武蔵浦和", "北与野", "大宮"]),
    "sh-keihin": ("東北線", EAST, ["赤羽", "浦和", "大宮"]),
    "sh-aomori": ("東北新幹線", EAST, ["七戸十和田", "新青森"]),
    "sh-hokkaido": ("北海道新幹線", HOKKAIDO, ["新青森", "奥津軽いまべつ", "木古内", "新函館北斗"]),
    "sh-ou": ("奥羽線", EAST, ["弘前", "新青森", "青森"]),
    "sh-tsugaru": ("津軽線", EAST, ["青森", "油川", "蟹田"]),
    "sh-aoimori": ("青い森鉄道線", AOIMORI, ["浅虫温泉", "東青森", "青森"]),
}


def measure(new, old):
    """新幹線と埼京線の間の距離 (m)。埼京線の点ごとに、新幹線のいちばん近い点まで。"""
    from pyproj import Transformer
    from shapely import LineString, Point

    t = Transformer.from_crs(4326, 6677, always_xy=True)
    a = LineString([t.transform(*p) for p in new])
    b = LineString([t.transform(*p) for p in old])
    n = int(b.length // 50)
    rows = [(i * 50, a.distance(Point(b.interpolate(i * 50).coords[0]))) for i in range(n + 1)]
    return b.length, rows


def park():
    """上野公園の外側の輪と、不忍池の 3 つの池。"""
    cmd = "osmium export tmp/.cache/shin-tohoku/park.osm.pbf --geometry-types=polygon -f geojsonseq -x print_record_separator=false"
    out = {"park": [], "water": []}
    for t in subprocess.check_output(cmd.split(), text=True).splitlines():
        f = json.loads(t)
        name = f["properties"].get("name", "")
        rings = [x[0] for x in f["geometry"]["coordinates"]]
        if name == "上野公園":
            out["park"] += rings
        x, y = rings[0][0]
        if f["properties"].get("natural") == "water" and 139.766 < x < 139.774 and 35.708 < y < 35.716:
            print("池:", name)
            out["water"] += rings
    assert out["park"]
    return out


if __name__ == "__main__":
    rail = json.loads((P.N02 / "N02-25_RailroadSection.geojson").read_text())["features"]
    stations = json.loads((P.N02 / "N02-25_Station.geojson").read_text())["features"]
    got = {}
    # 埼京線のホームの位置。赤羽駅は赤羽線、大宮駅は川越線の駅の位置を使う (東北線の駅は、ほかの線のホームと混ざる)
    ends = {}
    for f in stations:
        q, c = f["properties"], f["geometry"]["coordinates"]
        if q["N02_004"] == EAST and (q["N02_003"], q["N02_005"]) in (("赤羽線", "赤羽"), ("川越線", "大宮")):
            ends[q["N02_005"]] = c[len(c) // 2]
    for name, (line, owner, names) in JOBS.items():
        at = {}
        for f in stations:
            q, c = f["properties"], f["geometry"]["coordinates"]
            if q["N02_003"] == line and q["N02_004"] == owner and q["N02_005"] in names:
                at[q["N02_005"]] = c[len(c) // 2]
        if name == "sh-saikyo":
            at |= ends
        p = got[name] = P.route(P.graph(rail, [line], owner), [at[n] for n in names])
        print(name, f"{len(p)} 点、線路 {J.length(p):.1f} km、直線 {P.km(p[0], p[-1]):.1f} km")
        J.save(name, line=dict(path=p, km=J.length(p), straight=P.km(p[0], p[-1]), stations={n: at[n] for n in names}))
    print(f"青森駅から新青森駅まで、直線 {P.km(got['sh-ou'][-1], got['sh-aomori'][-1]):.2f} km")
    ueno = park()
    J.save("sh-ueno-park", **ueno)
    from shapely import LineString, Polygon

    inside = sum(LineString(got["sh-ueno"]).intersection(Polygon(q)).length for q in ueno["park"])
    print(f"新幹線の線が上野公園に重なる長さ: {inside * 100:.2f} km (度からのおよその値)")
    whole, rows = measure(got["sh-ueno"], got["sh-saikyo"])
    for w in (30, 50, 100):
        near = [d for _, d in rows if d < w]
        print(f"赤羽から大宮まで {whole / 1000:.1f} km のうち、新幹線から {w} m 以内は {len(near) / len(rows) * whole / 1000:.1f} km")
    print("2 km ごとの間 (km, m):", [(s / 1000, round(d)) for s, d in rows if s % 2000 == 0])
