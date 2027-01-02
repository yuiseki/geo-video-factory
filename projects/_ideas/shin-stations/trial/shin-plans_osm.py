"""shin-plans の絵に使う形を切り出す。リポジトリの直下で流す。

  systemd-run --user --scope -q -p MemoryMax=4G -p MemorySwapMax=0 -p CPUQuota=200% -- python3 projects/_ideas/shin-stations/trial/shin-plans_osm.py

OpenStreetMap (tmp/.cache/shin-stations/osm/) から、道、建物、ホーム、車両基地の線路、川、工事の場所。国土数値情報 N02-25 から、博多と長崎を結ぶ 1 本の線。
出力は projects/2026/12/24/shorts-ideas/out/data/shin-plans-<名前>.json。輪と線は [[経度, 緯度], ...]。
"""
import importlib.util
import json
import subprocess
import tempfile
from pathlib import Path

import shapely
from shapely.geometry import shape

spec = importlib.util.spec_from_file_location("paths", Path(__file__).resolve().parents[2] / "line-shapes/trial/01_paths.py")
P = importlib.util.module_from_spec(spec)
spec.loader.exec_module(P)
OSM = Path("tmp/.cache/shin-stations/osm")
MAJOR = {"motorway", "trunk", "primary", "secondary", "tertiary"}
MINOR = {"unclassified", "residential", "living_street"}


def features(place):
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / "x.ndjson"
        subprocess.run(["osmium", "export", "-f", "geojsonseq", "-x", "print_record_separator=false", str(OSM / f"{place}.osm.pbf"), "-o", str(f)], check=True)
        with f.open() as lines:
            for row in lines:
                row = json.loads(row)
                yield row["properties"], row["geometry"]


def parts(g, tol=0.000004):
    """外側の輪か線だけを、細かい点を省いて返す。"""
    s = shapely.simplify(shape(g), tol)
    return [[[round(x, 6), round(y, 6)] for x, y in (q.exterior if q.geom_type == "Polygon" else q).coords] for q in getattr(s, "geoms", [s])]


def put(out, key, g):
    out.setdefault(key, []).extend(parts(g))


def save(name, out):
    f = P.OUT / f"shin-plans-{name}.json"
    f.write_text(json.dumps(out, ensure_ascii=False))
    print(name, {k: len(v) for k, v in out.items()}, f.stat().st_size)


def roads(out, q, g):
    h = q.get("highway")
    if g["type"] != "LineString" or q.get("tunnel") or str(q.get("layer", "0")).startswith("-"):
        return
    if h in MAJOR or h in MINOR:
        put(out, "major" if h in MAJOR else "minor", g)


def tokyo():
    out = {}
    jr = {"14;15", "16;17", "18;19"}
    for q, g in features("tokyo-station"):
        n, area = q.get("name", ""), g["type"].endswith("Polygon")
        roads(out, q, g)
        if g["type"] == "LineString" and q.get("highway") and not q.get("tunnel") and n in ("永代通り", "八重洲通り", "鍛冶橋通り"):
            put(out, n, g)
        if not area:
            continue
        if "platform" in (q.get("railway"), q.get("public_transport")) and ("番線ホーム" in n and "東京駅" in n and "メトロ" not in n or q.get("ref") in jr):
            put(out, "keiyo" if "京葉" in n else "sobu" if "総武" in n else "platforms", g)
        elif n == "東京駅丸の内駅舎":
            put(out, "redbrick", g)
        elif q.get("building"):
            put(out, "buildings", g)
        elif q.get("natural") == "water":
            put(out, "water", g)
    save("tokyo", out)


def hakata():
    out = {}
    for q, g in features("hakata-minami"):
        if g["type"] == "Point":
            continue
        roads(out, q, g)
        n = q.get("name", "")
        if q.get("railway") == "rail" and g["type"] == "LineString" and shape(g).bounds[1] < 33.535:
            put(out, "yard" if q.get("service") else "main", g)
        elif n == "博多総合車両所" and g["type"] != "LineString":
            put(out, "depot", g)
        elif g["type"] != "LineString" and q.get("building") and shape(g).bounds[3] < 33.53 and shape(g).area * 1e10 > 250:
            put(out, "buildings", g)
    save("hakata-minami", out)


def hashimoto():
    out = {}
    for q, g in features("hashimoto"):
        if g["type"] == "Point":
            continue
        roads(out, q, g)
        n = q.get("name", "")
        if g["type"].endswith("Polygon") and (q.get("natural") == "water" or q.get("waterway") == "riverbank"):
            put(out, "water", g)
        elif g["type"].endswith("Polygon") and n == "中央新幹線神奈川県駅（仮称）新設工事ヤード":
            put(out, "site", g)
        elif g["type"].endswith("Polygon") and q.get("building") and (b := shape(g).bounds)[0] > 139.33 and b[2] < 139.36 and b[1] > 35.584 and b[3] < 35.605:
            put(out, "buildings", g)
    save("hashimoto", out)


def takeo():
    """博多から長崎まで: 九州新幹線 (新鳥栖まで)、長崎線と佐世保線 (武雄温泉まで)、西九州新幹線。"""
    rail = json.loads((P.N02 / "N02-25_RailroadSection.geojson").read_text())["features"]
    stations = json.loads((P.N02 / "N02-25_Station.geojson").read_text())["features"]
    out = {}
    for key, lines, a, b in (("north", ["九州新幹線"], "博多", "新鳥栖"), ("old", ["長崎線", "佐世保線"], "新鳥栖", "武雄温泉"), ("new", ["西九州新幹線"], "武雄温泉", "長崎")):
        at = {}
        for f in stations:
            q, c = f["properties"], f["geometry"]["coordinates"]
            if q["N02_003"] in lines:
                at[q["N02_005"]] = c[len(c) // 2]
        out[key] = [[float(x), float(y)] for x, y in P.route(P.graph(rail, lines), [at[a], at[b]])]
    save("takeo", out)


if __name__ == "__main__":
    for f in (tokyo, hakata, hashimoto, takeo):
        f()
