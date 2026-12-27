"""「なぜこのルートに決まった？」のショート 4 本の線を取り出す。鉄道は国土数値情報 N02-25 (CC BY 4.0)、淀川は OpenStreetMap (ODbL)。

リポジトリの直下で、メモリの上限を掛けて流す。
  osmium extract -b 135.40,34.66,135.62,34.80 <日本の抽出>.osm.pbf -o osaka.osm.pbf
  osmium tags-filter osaka.osm.pbf wr/natural=water -o water.osm.pbf && osmium export water.osm.pbf -f geojsonseq -o water.geojsonl
  systemd-run --user --scope -q -p MemoryMax=4G -p MemorySwapMax=0 -p CPUQuota=200% -- python3 projects/_ideas/why-routes/trial/01_paths.py water.geojsonl
出力: projects/2026/12/24/shorts-ideas/out/data/line-shapes-*.json
"""

import importlib.util
import json
from pathlib import Path
import sys
import networkx as nx

spec = importlib.util.spec_from_file_location("january", Path(__file__).resolve().parents[2] / "line-shapes/trial/04_january.py")
J = importlib.util.module_from_spec(spec)
spec.loader.exec_module(J)
P, WEST, EAST = J.P, J.WEST, J.EAST
NORTH, CENTRAL = "北海道旅客鉄道", "東海旅客鉄道"

JOBS = {
    "iiyama": (["北陸新幹線"], (EAST, WEST), ["長野", "飯山", "上越妙高", "糸魚川", "黒部宇奈月温泉", "富山"]),
    "seikan": (["北海道新幹線"], (NORTH,), ["奥津軽いまべつ", "木古内"]),
    "osaka-east": (["東海道新幹線"], (CENTRAL,), ["京都", "新大阪"]),
    "osaka-west": (["山陽新幹線"], (WEST,), ["新大阪", "新神戸"]),
    "osaka-old": (["東海道線"], (WEST,), ["茨木", "新大阪", "大阪", "尼崎"]),
}


def rails():
    rail = json.loads((P.N02 / "N02-25_RailroadSection.geojson").read_text())["features"]
    stations = json.loads((P.N02 / "N02-25_Station.geojson").read_text())["features"]
    for name, (lines, owners, names) in JOBS.items():
        g = None
        for o in owners:
            h = P.graph(rail, lines, o)
            g = h if g is None else nx.compose(g, h)
        at = {}
        for f in stations:
            q, c = f["properties"], f["geometry"]["coordinates"]
            if q["N02_003"] in lines and q["N02_004"] in owners:
                at.setdefault(q["N02_005"], []).append(c[len(c) // 2])
        # 大阪駅は、地下のホーム (うめきた) でなく、地上の線路の点を使う
        at = {n: min(c, key=lambda v: P.km(v, (135.4965, 34.7025))) if n == "大阪" else c[-1] for n, c in at.items()}
        p = P.route(g, [at[n] for n in names])
        print(name, f"{len(p)} 点、線路 {J.length(p):.1f} km、直線 {P.km(p[0], p[-1]):.1f} km")
        J.save(name, line=dict(path=p, km=J.length(p), straight=P.km(p[0], p[-1]), stations={n: at[n] for n in names}))


def river(src):
    import shapely
    from shapely.geometry import shape

    g = []
    for t in Path(src).read_text().strip().split("\n"):
        x = json.loads(t.lstrip("\x1e"))
        if "Polygon" in x["geometry"]["type"] and x["properties"].get("water") in ("river", "canal", None):
            s = shape(x["geometry"])
            if s.area > 4e-6:
                g.append(s)
    u = shapely.unary_union(g).simplify(0.00005)
    rings = [[[round(a, 5), round(b, 5)] for a, b in q.exterior.coords] for q in getattr(u, "geoms", [u])]
    print("川と池の面", len(rings))
    J.save("osaka-water", rings=rings)


if __name__ == "__main__":
    rails()
    river(sys.argv[1])
    for a, b, n in (((140.342646, 41.261033), (140.235, 41.447), "龍飛崎と吉岡 (およそ)"), ((140.912947, 41.546473), (140.967953, 41.710333), "大間崎と汐首岬"),
                    ((138.18895, 36.64328), (137.21343, 36.70133), "長野駅と富山駅")):  # fmt: skip
        print(n, f"{P.km(a, b):.1f} km")
