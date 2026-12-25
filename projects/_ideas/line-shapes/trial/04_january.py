"""1 月 1〜3 日のショート 9 本の線を取り出す。鉄道は国土数値情報 N02-25 (CC BY 4.0)、道路は OpenStreetMap (ODbL)。

リポジトリの直下で、メモリの上限を掛けて流す。
  systemd-run --user --scope -q -p MemoryMax=4G -p MemorySwapMax=0 -p CPUQuota=200% -- python3 projects/_ideas/line-shapes/trial/04_january.py
道路の入力は、日本の抽出から motorway、motorway_link、trunk、trunk_link だけを残した物を、範囲で切り出して作る。
  osmium extract -b 138.88,35.25,139.20,35.42 main.osm.pbf -o tmp/.cache/line-shapes/tomei.osm.pbf   (shutoko は 139.62,35.56,139.92,35.80、iroha は 139.44,36.71,139.56,36.76)
  osmium export -f geojsonseq -x print_record_separator=false --geometry-types=linestring tomei.osm.pbf -o tomei.geojsonl
出力: projects/2026/12/24/shorts-ideas/out/data/line-shapes-*.json
"""

import importlib.util
import json
from pathlib import Path
import networkx as nx

spec = importlib.util.spec_from_file_location("paths", Path(__file__).with_name("01_paths.py"))
P = importlib.util.module_from_spec(spec)
spec.loader.exec_module(P)
ROADS = Path("tmp/.cache/line-shapes")
EAST, CENTRAL, WEST, TOEI, HAKONE = "東日本旅客鉄道", "東海旅客鉄道", "西日本旅客鉄道", "東京都", "小田急箱根"


def length(p):
    return sum(P.km(a, b) for a, b in zip(p, p[1:]))


def save(name, **d):
    (P.OUT / f"line-shapes-{name}.json").write_text(json.dumps(d, ensure_ascii=False))


def rails():
    rail = json.loads((P.N02 / "N02-25_RailroadSection.geojson").read_text())["features"]
    stations = json.loads((P.N02 / "N02-25_Station.geojson").read_text())["features"]

    def at(lines, name, owner):
        for f in stations:
            p = f["properties"]
            if p["N02_003"] in lines and p["N02_005"].replace("ヶ", "ケ") == name and p["N02_004"] == owner:
                c = f["geometry"]["coordinates"]
                return c[len(c) // 2]
        raise KeyError((lines, name))

    jobs = {
        "tatsuno": (["中央線"], EAST, dict(old=["岡谷", "川岸", "辰野", "信濃川島", "小野", "塩尻"], new=["岡谷", "みどり湖", "塩尻"], before=["上諏訪", "岡谷"])),
        "iida": (["飯田線"], CENTRAL, dict(loop=["下山村", "鼎", "切石", "飯田", "桜町", "伊那上郷"], whole=["時又", "下山村", "飯田", "伊那上郷", "元善光寺"])),
        "hakone": (["鉄道線"], HAKONE, dict(path=["箱根湯本", "塔ノ沢", "大平台", "宮ノ下", "小涌谷", "彫刻の森", "強羅"])),
        "gotemba": (["御殿場線", "東海道線"], CENTRAL, dict(old=["国府津", "松田", "山北", "御殿場", "裾野", "沼津"], new=["熱海", "三島", "沼津"])),
        "gotemba-east": (["東海道線"], EAST, dict(new=["国府津", "小田原", "熱海"])),
        "oedo": (["12号線大江戸線"], TOEI, dict(ring=["都庁前", "新宿", "六本木", "大門", "両国", "上野御徒町", "飯田橋", "新宿西口", "都庁前"], tail=["都庁前", "練馬", "光が丘"])),
    }  # fmt: skip
    for name, (lines, owner, parts) in jobs.items():
        g = P.graph(rail, lines, owner)
        out = {}
        for k, names in parts.items():
            s = [at(lines, n, owner) for n in names]
            p = P.route(g, s)
            out[k] = dict(path=p, km=length(p), straight=P.km(p[0], p[-1]), stations=dict(zip(names, s)))
            print(name, k, f"{length(p):.1f} km、直線 {P.km(p[0], p[-1]):.1f} km")
        save(name, **out)
    # 敦賀のループ。上りだけが 1 周する。輪は 1 つの線分なので、近道の線と分けてつなぐ
    g = P.graph(rail, ["北陸線"], WEST)
    a, b = at(["北陸線"], "敦賀", WEST), at(["北陸線"], "新疋田", WEST)
    loop = max((f["geometry"]["coordinates"] for f in rail if f["properties"]["N02_003"] == "北陸線" and 136.07 < min(c[0] for c in f["geometry"]["coordinates"]) < 136.0702), key=len)
    loop = [tuple(c) for c in loop][::-1]
    up, down = P.route(g, [a, loop[0]]) + loop[1:-1] + P.route(g, [loop[-1], b]), P.route(g, [b, a])
    print("tsuruga", f"上り {length(up):.1f} km、下り {length(down):.1f} km、輪 {length(loop):.1f} km")
    save("tsuruga", up=up, down=down, loop=loop, stations={"敦賀": a, "新疋田": b})


def drive(rows, keep, stops):
    """一方通行の向きに、stops の近くを順に通る線。"""
    g = nx.DiGraph()
    for x in rows:
        if keep(x):
            c = [tuple(v) for v in x["path"]]
            for a, b in zip(c, c[1:]):
                g.add_edge(a, b, w=P.km(a, b))
                if x["oneway"] != "yes":
                    g.add_edge(b, a, w=P.km(a, b))
    g = g.subgraph(max(nx.weakly_connected_components(g), key=len))
    near = [min(g, key=lambda v: P.km(v, s)) for s in stops]
    out = []
    for a, b in zip(near, near[1:]):
        out += nx.shortest_path(g, a, b, weight="w")[bool(out) :]
    return out


def roads():
    for name in ("tomei", "shutoko", "iroha"):
        rows = []
        for t in (ROADS / f"{name}.geojsonl").read_text().splitlines():
            f = json.loads(t)
            p = f["properties"]
            if p.get("highway") in ("motorway", "trunk") and "construction" not in p:
                rows.append({k: p.get(k, "") for k in ("name", "ref", "highway", "lanes", "oneway", "tunnel")} | {"path": f["geometry"]["coordinates"]})
        names = {}
        for x in rows:
            k = (x["name"], x["ref"])
            names[k] = names.get(k, 0) + length(x["path"])
        for k, v in sorted(names.items(), key=lambda x: -x[1])[:24]:
            print(name, k, f"{v:.1f} km")
        save(name, ways=rows)
        mid = lambda word: max((x["path"] for x in rows if word in x["name"]), key=length)  # noqa: E731
        if name == "tomei":
            e1 = lambda x: x["ref"] == "E1"  # noqa: E731
            m = lambda c: c[len(c) // 2]  # noqa: E731
            ends = {k: [c for x in rows if k in x["name"] for c in x["path"]] for k in ("左ルート", "右ルート")}
            east, west = (max(ends["左ルート"]), min(ends["左ルート"]))
            left, right = (drive(rows, e1, [east, m(mid(k)), west]) for k in ("左ルート", "右ルート"))
            up = drive(rows, lambda x: (e1(x) or (x["highway"] == "motorway" and not x["ref"])) and "ルート" not in x["name"], [west, east])
            for k, p in (("left", left), ("right", right), ("up", up)):
                print("tomei", k, f"{length(p):.1f} km", p[0], p[-1])
            save(name, left=left, right=right, up=up)
        if name == "iroha":
            top, bottom, end = (139.5058634, 36.743016), (139.5272846, 36.7387631), (139.5170122, 36.7367882)
            down = drive(rows, lambda x: "第一いろは坂" in x["name"], [top, bottom])
            up = drive(rows, lambda x: "第二いろは坂" in x["name"], [bottom, end])
            on = drive(rows, lambda x: "第二いろは坂" in x["name"] or "明智平" in x["name"] or x["ref"] == "120", [end, top])
            for k, p in (("down", down), ("up", up), ("on", on)):
                print("iroha", k, f"{length(p):.1f} km")
            save(name, down=down, up=up, on=on)
        if name == "shutoko":
            c1 = [(139.7565, 35.6925), (139.7760, 35.6835), (139.7585, 35.6480), (139.7420, 35.6640), (139.7430, 35.6850), (139.7565, 35.6925)]
            ring = min((drive(rows, lambda x: x["ref"] == "C1", w) for w in (c1, c1[::-1])), key=length)
            print("shutoko 輪", f"{length(ring):.1f} km", ring[0], ring[-1])
            out = {n: [x["path"] for x in rows if x["ref"] == n and x["highway"] == "motorway"] for n in "1234567"}
            save(name, ring=ring, out=out)


if __name__ == "__main__":
    rails()
    roads()
