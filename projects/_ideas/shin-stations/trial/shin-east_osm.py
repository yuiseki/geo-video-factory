"""shin_east.py の絵に使う形を OpenStreetMap から取り出す (ODbL、© OpenStreetMap contributors)。リポジトリの直下で流す。

  systemd-run --user --scope -q -p MemoryMax=4G -p MemorySwapMax=0 -p CPUQuota=200% -- python3 projects/_ideas/shin-stations/trial/shin-east_osm.py

出力は projects/2026/12/24/shorts-ideas/out/data/shin-east-<名前>.json。
早稲田駅 (東京) の点だけは国土数値情報 N02-25。
"""
import importlib.util
import json
import subprocess
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
OSM = REPO / "tmp/.cache/shin-stations/osm"
OUT = REPO / "projects/2026/12/24/shorts-ideas/out/data"

spec = importlib.util.spec_from_file_location("paths", REPO / "projects/_ideas/line-shapes/trial/01_paths.py")
P = importlib.util.module_from_spec(spec)
spec.loader.exec_module(P)


def features(place, *what):
    """osmium で要る物だけを取り出し、(属性, 形) の列にする。"""
    with tempfile.TemporaryDirectory() as t:
        part, out = Path(t) / "a.osm.pbf", Path(t) / "a.geojson"
        subprocess.run(["osmium", "tags-filter", OSM / f"{place}.osm.pbf", *what, "-o", part], check=True, capture_output=True)
        subprocess.run(["osmium", "export", part, "-o", out], check=True, capture_output=True)
        got = json.loads(out.read_text())
    return [(f["properties"], f["geometry"]) for f in got["features"]]


def chain(parts):
    """端の点が同じ線をつないで、いちばん長い 1 本にする。"""
    parts = [list(map(tuple, p)) for p in parts]
    done = []
    while parts:
        line = parts.pop()
        more = True
        while more:
            more = False
            for i, p in enumerate(parts):
                for q in (p, p[::-1]):
                    if q[0] == line[-1]:
                        line += q[1:]
                    elif q[-1] == line[0]:
                        line = q[:-1] + line
                    else:
                        continue
                    parts.pop(i)
                    more = True
                    break
                if more:
                    break
        done.append(line)
    return max(done, key=len)


def save(name, data):
    f = OUT / f"shin-east-{name}.json"
    f.write_text(json.dumps(data, ensure_ascii=False))
    print(f.name, f.stat().st_size >> 10, "KB", {k: len(v) for k, v in data.items()})


def main():
    t = features("tsubame-sanjo", "w/highway=motorway,motorway_link")
    edge = features("tsubame-sanjo", "w/boundary=administrative")
    save("tsubame", {
        "motorway": [g["coordinates"] for p, g in t if g["type"] == "LineString" and p.get("highway") == "motorway"],
        "ramps": [g["coordinates"] for p, g in t if g["type"] == "LineString" and p.get("highway") == "motorway_link"],
        "edge": chain([g["coordinates"] for p, g in edge if g["type"] == "LineString" and p.get("admin_level") == "7"]),
    })  # fmt: skip
    h = features("honjo", "a/natural=wood", "n/name=大久保山")
    woods = [g["coordinates"][0][0] for p, g in h if g["type"] == "MultiPolygon" and p.get("natural") == "wood"]
    near = [w for w in woods if min(abs(x - 139.1775) + abs(y - 36.2147) for x, y in w) < 0.008]
    stations = json.loads((P.N02 / "N02-25_Station.geojson").read_text())["features"]
    waseda = next(f["geometry"]["coordinates"][0] for f in stations if f["properties"]["N02_005"] == "早稲田" and "東西" in f["properties"]["N02_003"])
    save("honjo", {"waseda": waseda, "wood": near, "peak": next(g["coordinates"] for p, g in h if p.get("name") == "大久保山" and g["type"] == "Point")})


if __name__ == "__main__":
    main()
