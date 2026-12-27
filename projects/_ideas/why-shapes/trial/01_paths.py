"""「なぜこの形？」のショート 6 本の線を取り出す。鉄道は国土数値情報 N02-25 (CC BY 4.0)、道路は OpenStreetMap (ODbL)。

リポジトリの直下で、メモリの上限を掛けて流す。
  systemd-run --user --scope -q -p MemoryMax=4G -p MemorySwapMax=0 -p CPUQuota=200% -- python3 projects/_ideas/why-shapes/trial/01_paths.py
中央道の入力の作り方は ../../line-shapes/trial/04_january.py と同じで、範囲は 137.55,35.25,139.45,36.20、名前は chuo。
出力: projects/2026/12/24/shorts-ideas/out/data/line-shapes-*.json
"""

import importlib.util
import json
from pathlib import Path
import networkx as nx

spec = importlib.util.spec_from_file_location("january", Path(__file__).resolve().parents[2] / "line-shapes/trial/04_january.py")
J = importlib.util.module_from_spec(spec)
spec.loader.exec_module(J)
P, WEST, EAST = J.P, J.WEST, J.EAST
NORTH, KINTETSU = "北海道旅客鉄道", "近畿日本鉄道"


def rails():
    rail = json.loads((P.N02 / "N02-25_RailroadSection.geojson").read_text())["features"]
    stations = json.loads((P.N02 / "N02-25_Station.geojson").read_text())["features"]

    def at(line, name, owner):
        for f in stations:
            p = f["properties"]
            if (p["N02_003"], p["N02_005"], p["N02_004"]) == (line, name, owner):
                c = f["geometry"]["coordinates"]
                return c[len(c) // 2]
        raise KeyError((line, name))

    jobs = {
        "shinkobe": ("山陽新幹線", WEST, dict(line=["新大阪", "新神戸", "西明石"])),
        "shinkobe-old": ("東海道線", WEST, dict(line=["大阪", "三ノ宮", "神戸"])),
        "usui": ("北陸新幹線", EAST, dict(line=["高崎", "安中榛名", "軽井沢"], west=["安中榛名", "軽井沢"])),
        "usui-old": ("信越線", EAST, dict(line=["高崎", "安中", "横川"])),
        "nakagawa-osaka": ("大阪線", KINTETSU, dict(line=["川合高岡", "伊勢中川"])),
        "nakagawa-nagoya": ("名古屋線", KINTETSU, dict(line=["伊勢中川", "桃園"])),
        "sakane": ("木次線", WEST, dict(line=["八川", "出雲坂根", "三井野原"], up=["出雲坂根", "三井野原"])),
        "engaru": ("石北線", NORTH, dict(line=["瀬戸瀬", "遠軽", "安国"], whole=["上川", "遠軽", "北見"])),
    }
    for name, (line, owner, parts) in jobs.items():
        g = P.graph(rail, [line], owner)
        out = {}
        for k, names in parts.items():
            s = [at(line, n, owner) for n in names]
            p = P.route(g, s)
            out[k] = dict(path=p, km=J.length(p), straight=P.km(p[0], p[-1]), stations=dict(zip(names, s)))
            print(name, k, f"{len(p)} 点、{J.length(p):.2f} km、直線 {P.km(p[0], p[-1]):.2f} km、{J.length(p) / P.km(p[0], p[-1]):.2f} 倍")
        near = out["line"]["stations"].values()
        out["pieces"] = [f["geometry"]["coordinates"] for f in rail if f["properties"]["N02_003"] == line and f["properties"]["N02_004"] == owner
                         and any(P.km(c, s) < 4 for c in f["geometry"]["coordinates"] for s in near)]  # fmt: skip
        J.save(name, **out)
    a, b = at("山陽新幹線", "新神戸", WEST), at("東海道線", "三ノ宮", WEST)
    print(f"新神戸と三ノ宮 {P.km(a, b):.2f} km")


def road():
    rows = {"road": [], "branch": []}
    for t in (J.ROADS / "chuo.geojsonl").read_text().splitlines():
        x = json.loads(t)
        q, c = x["properties"], [tuple(v) for v in x["geometry"]["coordinates"]]
        refs = set(q.get("ref", "").split(";"))
        if q.get("highway") == "motorway" and refs & {"E19", "E20"}:
            rows["road"].append(c)
        if q.get("highway") == "motorway" and q.get("name") == "中央自動車道" and "E68" in refs:
            rows["branch"].append(c)
    otsuki, iida, kawaguchi = (138.8997782, 35.603706), (137.8009817, 35.5095245), (138.7720, 35.4807)
    stops = dict(road=[(138.95, 35.62), (138.57, 35.63), (138.10, 36.02), (137.95, 35.72), (137.80, 35.50)], branch=[otsuki, kawaguchi])
    out = {}
    for name, ways in rows.items():
        # 形だけを見るので、上り線と下り線を分けない。線の継ぎ目の、300 m 未満のすき間はつなぐ
        g = nx.Graph()
        for c in ways:
            g.add_edges_from((a, b, dict(w=P.km(a, b))) for a, b in zip(c, c[1:]))
        ends = [v for v in g if g.degree(v) == 1]
        g.add_edges_from((a, b, dict(w=P.km(a, b))) for i, a in enumerate(ends) for b in ends[i + 1 :] if abs(a[0] - b[0]) < 0.004 and P.km(a, b) < 0.3)
        out[name] = dict(path=P.route(g, stops[name]))
    p = out["road"]["path"]
    i, k = (min(range(len(p)), key=lambda n: P.km(p[n], q)) for q in (otsuki, iida))
    print(f"大月 JCT から飯田 IC の近くまで、道 {J.length(p[i : k + 1]):.1f} km、直線 {P.km(p[i], p[k]):.1f} km、枝の道 {J.length(out['branch']['path']):.1f} km")
    J.save("chuo-road", **out)


if __name__ == "__main__":
    rails()
    road()
