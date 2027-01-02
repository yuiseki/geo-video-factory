"""渡し船で越えた川と湖の水面の形を、OpenStreetMap の切り出しから取り出す。

先に、日本の抽出から切り出しておく (1 つずつ。まとめて切り出すとメモリが足りない):
  osmium extract -s complete_ways -b 136.56,34.95,136.92,35.24 <抽出> -o tmp/.cache/ekiden/osm/kiso.osm.pbf
  osmium extract -s complete_ways -b 137.42,34.60,137.86,34.84 <抽出> -o tmp/.cache/ekiden/osm/hamana.osm.pbf
使い方: python3 rivers.py   (out/data/ekiden-rivers.json を書く)
"""
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OSM = ROOT / "tmp/.cache/ekiden/osm"
OUT = ROOT / "projects/2026/12/24/shorts-ideas/out/data/ekiden-rivers.json"
KEEP = ("木曽川", "揖斐川", "長良川", "天竜川")

got = {}
for area in ("kiso", "hamana"):
    f = OSM / f"{area}-river.osm.pbf"
    subprocess.run(["osmium", "tags-filter", OSM / f"{area}.osm.pbf", "w/waterway=river", "-o", f, "--overwrite"], check=True, stdin=subprocess.DEVNULL)
    g = subprocess.run(["osmium", "export", f, "-f", "geojsonseq", "--geometry-types=linestring"], check=True, capture_output=True, text=True, stdin=subprocess.DEVNULL)
    for row in g.stdout.split("\n"):
        if not row.strip("\x1e \r"):
            continue
        x = json.loads(row.lstrip("\x1e"))
        name = x["properties"].get("name", "")
        if name in KEEP:
            got.setdefault(name, []).append([[round(a, 5), round(b, 5)] for a, b in x["geometry"]["coordinates"]])
OUT.write_text(json.dumps(got, ensure_ascii=False))
print({k: (len(v), sum(map(len, v))) for k, v in got.items()})
