"""「中央線、総武線、常磐線は、なぜ、その道すじ？」の 3 本の線を取り出す。鉄道は国土数値情報 N02-25 (CC BY 4.0)、堀と川の形、三河島から田端への貨物の線は OpenStreetMap (ODbL)。

リポジトリの直下で、メモリの上限を掛けて流す。
  systemd-run --user --scope -q -p MemoryMax=4G -p MemorySwapMax=0 -p CPUQuota=200% -- python3 projects/_ideas/rail-chuo/trial/01_paths.py
OpenStreetMap の入力は、手元の東京 23 区の抽出 (tokyo23-260831.osm.pbf) から、先に作っておく。
  osmium extract -b 139.715,35.670,139.812,35.745 -s smart -o area.osm.pbf tokyo23-260831.osm.pbf
  osmium tags-filter area.osm.pbf wr/natural=water wr/waterway=riverbank -o tmp/.cache/rail-chuo/water.osm.pbf
  osmium tags-filter area.osm.pbf w/railway=rail -o tmp/.cache/rail-chuo/rail.osm.pbf
出力: projects/2026/12/24/shorts-ideas/out/data/line-shapes-rch-*.json
"""

import importlib.util
import itertools
import json
import subprocess
from pathlib import Path
import networkx as nx

spec = importlib.util.spec_from_file_location("january", Path(__file__).resolve().parents[2] / "line-shapes/trial/04_january.py")
J = importlib.util.module_from_spec(spec)
spec.loader.exec_module(J)
P, EAST = J.P, J.EAST

# 名前: (路線名の列, 会社, 順に通る駅)
JOBS = {
    "rch-moat": (["中央線"], EAST, ["千駄ヶ谷", "信濃町", "四ツ谷", "市ヶ谷", "飯田橋", "水道橋", "御茶ノ水"]),
    "rch-sobu": (["総武線"], EAST, ["御茶ノ水", "秋葉原", "浅草橋", "両国", "錦糸町", "亀戸"]),
    "rch-choshi": (["総武線"], EAST, ["両国", "錦糸町", "船橋", "千葉", "佐倉", "成東", "銚子"]),
    "rch-ueno": (["東北線"], EAST, ["上野", "鶯谷", "日暮里"]),
    "rch-tabata": (["東北線"], EAST, ["上野", "鶯谷", "日暮里", "西日暮里", "田端"]),
    "rch-joban": (["常磐線"], EAST, ["日暮里", "三河島", "南千住", "北千住"]),
    "rch-hibiya": (["2号線日比谷線"], "東京地下鉄", ["上野", "入谷", "三ノ輪", "南千住"]),
}


def water():
    """堀と川の外側の輪。小さい池は除く。"""
    cmd = "osmium export tmp/.cache/rail-chuo/water.osm.pbf --geometry-types=polygon -f geojsonseq -x print_record_separator=false"
    out = {"moat": [], "outer": [], "river": []}
    for t in subprocess.check_output(cmd.split(), text=True).splitlines():
        f = json.loads(t)
        q = f["properties"]
        kind = "outer" if q.get("name") in ("外堀", "弁慶濠") else "moat" if q.get("water") == "moat" else "river" if q.get("water") in ("river", "canal") else None
        if kind:
            out[kind] += [x[0] for x in f["geometry"]["coordinates"]]
    assert all(out.values())
    return out


def freight():
    """三河島駅から日暮里へ曲がらず、田端の方へまっすぐ進む線。国土数値情報には無いので、OpenStreetMap の線路をたどる。"""
    cmd = "osmium export tmp/.cache/rail-chuo/rail.osm.pbf --geometry-types=linestring -f geojsonseq -x print_record_separator=false"
    g = nx.Graph()
    for t in subprocess.check_output(cmd.split(), text=True).splitlines():
        f = json.loads(t)
        name = f["properties"].get("name", "")
        if name in ("", "常磐線"):  # 田端の構内の線路には名前が無い
            c = [tuple(v) for v in f["geometry"]["coordinates"]]
            for a, b in zip(c, c[1:]):
                g.add_edge(a, b, w=P.km(a, b))
    return P.route(g, [(139.77771, 35.73329), (139.76121, 35.73889)])


if __name__ == "__main__":
    rail = json.loads((P.N02 / "N02-25_RailroadSection.geojson").read_text())["features"]
    stations = json.loads((P.N02 / "N02-25_Station.geojson").read_text())["features"]
    got = {}
    for name, (lines, owner, names) in JOBS.items():
        spots = {n: [] for n in names}
        for f in stations:
            q, c = f["properties"], f["geometry"]["coordinates"]
            if q["N02_003"] in lines and q["N02_004"] == owner and q["N02_005"] in names:
                spots[q["N02_005"]].append(c[len(c) // 2])
        # 東北線の駅は、線ごとに位置が分かれている。つながる組のうち、いちばん短い線を選ぶ
        g, ways = P.graph(rail, lines, owner), []
        for c in itertools.product(*spots.values()):
            try:
                ways.append((P.route(g, c), dict(zip(names, c))))
            except nx.NetworkXNoPath:
                pass
        p, at = min(ways, key=lambda w: J.length(w[0]))
        got[name] = p
        print(name, f"{len(p)} 点、線路 {J.length(p):.2f} km、直線 {P.km(p[0], p[-1]):.2f} km", at)
        J.save(name, line=dict(path=p, km=J.length(p), straight=P.km(p[0], p[-1]), stations={n: at[n] for n in names}))

    def part(name, a, b):
        p, st = got[name], json.loads((P.OUT / f"line-shapes-{name}.json").read_text())["line"]["stations"]
        i, k = sorted(min(range(len(p)), key=lambda n: P.km(p[n], st[s])) for s in (a, b))
        return J.length(p[i : k + 1])

    print(f"四ツ谷から飯田橋 {part('rch-moat', '四ツ谷', '飯田橋'):.2f} km")
    print(f"御茶ノ水から両国 {part('rch-sobu', '御茶ノ水', '両国'):.2f} km")
    print(f"上野から南千住 常磐線 {J.length(got['rch-ueno']) + part('rch-joban', '日暮里', '南千住'):.2f} km、日比谷線 {J.length(got['rch-hibiya']):.2f} km")
    f = freight()
    print(f"三河島の先から田端まで、貨物の線 {J.length(f):.2f} km", len(f), f[0], f[-1])
    J.save("rch-freight", line=dict(path=f, km=J.length(f), straight=P.km(f[0], f[-1]), stations={}))
    w = water()
    print({k: len(v) for k, v in w.items()})
    J.save("rch-water", **w)
