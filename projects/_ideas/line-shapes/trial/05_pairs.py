"""Run at repository root with the same N02-25 input as 01_paths.py."""
import json
import runpy
from pathlib import Path

P = runpy.run_path(str(Path(__file__).with_name("01_paths.py")))
rail, stations = [json.loads((P["N02"] / f"N02-25_{kind}.geojson").read_text())["features"]
                  for kind in ("RailroadSection", "Station")]


def path(line, owner, *names):
    stops = []
    for name in names:
        coords = [pt for f in stations if (p := f["properties"])["N02_003"] == line
                  and p["N02_004"] == owner and p["N02_005"] == name for pt in f["geometry"]["coordinates"]]
        stops.append(tuple(sum(xs) / len(xs) for xs in zip(*coords)))
    route = P["route"](P["graph"](rail, [line], owner), stops)
    km = P["km"]
    assert all(min(km(s, p) for p in route) < 0.25 for s in stops)
    print(line, names, sum(km(a,b) for a,b in zip(route,route[1:])), km(route[0], route[-1]))
    return route


west = "西日本旅客鉄道"
pairs = {
    "ginza": [path(line, "東京地下鉄", "赤坂見附", "銀座") for line in ("3号線銀座線", "4号線丸ノ内線")],
    "osaka": [path("大阪環状線", west, "大阪", via, "天王寺") for via in ("京橋", "西九条")],
    "kyoto": [path(line, owner, "京都", "新大阪") for line, owner in
              [("東海道新幹線", "東海旅客鉄道"), ("東海道線", west)]],
}
(P["OUT"] / "trivia-pairs.json").write_text(json.dumps(pairs))
