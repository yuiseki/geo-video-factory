"""The 30 Yamanote line station polygons, defined as in tokyo-dominated-by-konbini (yamanote_poly.py), so the two
videos measure "near the station" alike.

    OVERPASS_URL=<own Overpass interpreter> uv run --no-project --with shapely --with pyproj python \
        projects/2026/12/13/tokyo-sky-view-factor/trial/station_polygons.py <N02-25_Station.geojson (UTF-8)>

A station polygon is the convex hull of the station segments of 国土数値情報 鉄道データ N02 (令和 7 年版) run by
東日本旅客鉄道 under the station's name that lie within TRACK_M of the OSM 山手線 track. 京葉線 is dropped: at 東京 it
is deep underground and only crosses the track in plan. Writes stations_n02.geojson (EPSG:4326) beside this file.
"""
from __future__ import annotations

import json
import os
import sys
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
NAMES = ("東京 有楽町 新橋 浜松町 田町 高輪ゲートウェイ 品川 大崎 五反田 目黒 恵比寿 渋谷 原宿 代々木 新宿 新大久保 高田馬場 目白 "
         "池袋 大塚 巣鴨 駒込 田端 西日暮里 日暮里 鶯谷 上野 御徒町 秋葉原 神田").split()
TRACK_M = 50.0
SOURCE = "国土数値情報 鉄道データ N02 (令和 7 年版、国土交通省) を加工。山手線の線路は OpenStreetMap (ODbL)"


def yamanote_track():
    q = ('[out:json][timeout:120];way["railway"="rail"]["name"~"^山手線"](35.60,139.68,35.75,139.80);out geom;')
    req = urllib.request.Request(os.environ["OVERPASS_URL"], data=urllib.parse.urlencode({"data": q}).encode(),
                                 headers={"User-Agent": "geo-video-factory"})
    with urllib.request.urlopen(req, timeout=180) as r:
        return json.loads(r.read())["elements"]


def main(argv):
    from pyproj import Transformer
    from shapely.geometry import LineString, mapping, shape
    from shapely.ops import transform, unary_union
    to_m = Transformer.from_crs(6668, 6677, always_xy=True).transform
    to_ll = Transformer.from_crs(6677, 4326, always_xy=True).transform
    track = unary_union([transform(Transformer.from_crs(4326, 6677, always_xy=True).transform,
                                   LineString([(p["lon"], p["lat"]) for p in w["geometry"]]))
                         for w in yamanote_track()])
    n02 = json.load(open(argv[1], encoding="utf-8"))["features"]
    out = []
    for order, name in enumerate(NAMES, 1):
        segs = [transform(to_m, shape(f["geometry"])) for f in n02
                if f["properties"]["N02_004"] == "東日本旅客鉄道" and f["properties"]["N02_005"] == name
                and f["properties"]["N02_003"] != "京葉線"]
        segs = [g for g in segs if g.distance(track) <= TRACK_M]
        if not segs:
            print(f"{name}: no N02 segment near the track", flush=True)
            continue
        lines = sorted({f["properties"]["N02_003"] for f in n02 if f["properties"]["N02_004"] == "東日本旅客鉄道"
                        and f["properties"]["N02_005"] == name and f["properties"]["N02_003"] != "京葉線"
                        and transform(to_m, shape(f["geometry"])).distance(track) <= TRACK_M})
        hull = unary_union(segs).convex_hull
        out.append(dict(type="Feature", properties=dict(order=order, name=name, segments=len(segs), lines=lines,
                                                        area_m2=round(hull.area)),
                        geometry=mapping(transform(to_ll, hull))))
    (HERE / "stations_n02.geojson").write_text(json.dumps(dict(type="FeatureCollection", source=SOURCE, features=out),
                                                          ensure_ascii=False, indent=None) + "\n")
    print(f"{len(out)} stations")
    for f in out:
        p = f["properties"]
        print(f"  {p['order']:2d} {p['name']}: {p['segments']} segments ({', '.join(p['lines'])}), {p['area_m2']} m2")


if __name__ == "__main__":
    main(sys.argv)
