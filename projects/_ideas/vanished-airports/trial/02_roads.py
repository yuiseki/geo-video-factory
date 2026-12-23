"""滑走路のまわり 2 km の道、水路、公園、建物を OSM の抽出から切り出す。

OSM_PBF に日本の抽出 (japan-260831.osm.pbf) の場所を渡す。メモリと CPU に上限を掛けて流す:
  OSM_PBF=... systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- python3 02_roads.py
osm/aero.osm.pbf は、同じ抽出から
  osmium tags-filter $OSM_PBF nwr/aeroway=aerodrome,runway,airstrip nwr/abandoned:aeroway nwr/disused:aeroway ...
で作った物。
"""
import csv
import json
import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
CACHE = ROOT / "tmp/.cache/vanished-airports/osm"
SITES = Path(__file__).resolve().parents[1] / "research/runways.csv"
CACHE.mkdir(parents=True, exist_ok=True)
polys = []
for r in csv.DictReader(SITES.open()):
    x, y = (float(r["lon1"]) + float(r["lon2"])) / 2, (float(r["lat1"]) + float(r["lat2"])) / 2
    polys.append([[[x - .026, y - .022], [x + .026, y - .022], [x + .026, y + .022], [x - .026, y + .022], [x - .026, y - .022]]])
box = CACHE / "boxes.geojson"
box.write_text(json.dumps({"type": "Feature", "properties": {}, "geometry": {"type": "MultiPolygon", "coordinates": polys}}))
subprocess.run(["osmium", "extract", "-p", str(box), "-s", "smart", "-S", "types=multipolygon", os.environ["OSM_PBF"], "-o", str(CACHE / "sites.osm.pbf"), "--overwrite"], check=True)
subprocess.run(["osmium", "tags-filter", str(CACHE / "sites.osm.pbf"), "w/highway", "w/waterway", "wr/natural=water", "wr/leisure", "wr/landuse", "wr/amenity", "wr/building", "wr/office", "wr/power=plant,generator", "-o", str(CACHE / "sites-f.osm.pbf"), "--overwrite"], check=True)
subprocess.run(["osmium", "export", str(CACHE / "sites-f.osm.pbf"), "-f", "geojsonseq", "-o", str(CACHE / "sites.geojsonseq"), "--overwrite"], check=True)
