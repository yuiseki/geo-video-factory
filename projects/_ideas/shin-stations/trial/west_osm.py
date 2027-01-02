"""担当 shin-west の絵に使う建物、道、堀、石垣を OpenStreetMap から取り出す。リポジトリの直下で流す。

  systemd-run --user --scope -q -p MemoryMax=4G -p MemorySwapMax=0 -p CPUQuota=200% -- python3 projects/_ideas/shin-stations/trial/west_osm.py

出力は projects/2026/12/24/shorts-ideas/out/data/shin-west-<場所>.json。どれも [[経度, 緯度], ...] の列の集まり。
  buildings 建物、roads 幅の広い道、streets 細い道、water 川と池、moat 城の堀、walls 城の石垣、keep 天主台の跡、platforms ホーム、sea 海
"""
import json
from pathlib import Path
import subprocess
import tempfile

from shapely.geometry import LineString, Point, box, shape
from shapely.ops import polygonize, unary_union

ROOT = Path(__file__).resolve().parents[4]
OSM = ROOT / "tmp/.cache/shin-stations/osm"
OUT = ROOT / "projects/2026/12/24/shorts-ideas/out/data"
WIDE = {"motorway", "trunk", "primary", "secondary", "tertiary"}
THIN = {"residential", "unclassified", "living_street"}
AREAS = {"mihara": (133.0770, 34.3950, 133.0895, 34.4055), "kakegawa": (137.985, 34.752, 138.045, 34.788)}


def rings(g):
    """面の外側の輪、または線。"""
    if g.geom_type in ("Polygon", "MultiPolygon"):
        return [list(p.exterior.coords) for p in getattr(g, "geoms", [g])]
    return [list(p.coords) for p in getattr(g, "geoms", [g])]


def near(g, x, y, d=0.0002):
    return g.distance(Point(x, y)) < d


def main():
    for place, area in AREAS.items():
        with tempfile.TemporaryDirectory() as t:
            f = Path(t) / "a.geojson"
            subprocess.run(["osmium", "export", OSM / f"{place}.osm.pbf", "-f", "geojson", "-o", f], check=True)
            rows = [(shape(x["geometry"]), x["properties"]) for x in json.loads(f.read_text())["features"]]
        frame, coast = box(*area), []
        got = {k: [] for k in ("buildings", "roads", "streets", "water", "moat", "walls", "keep", "platforms", "sea")}
        for g, p in rows:
            if not g.intersects(frame):
                continue
            flat = g.geom_type in ("Polygon", "MultiPolygon")
            if p.get("natural") == "coastline" and not flat:
                coast.append(g)
            elif flat and p.get("railway") == "platform":
                got["platforms"] += rings(g)
            elif flat and p.get("building"):
                got["buildings"] += rings(g)
            elif flat and p.get("name") == "三原城跡":
                got["keep"] += rings(g)
            elif flat and p.get("natural") == "water":
                moat = place == "mihara" and p.get("water") in ("moat", "pond", "reservoir")
                got["moat" if moat else "water"] += rings(g)
            elif not flat and place == "mihara" and p.get("barrier") in ("wall", "retaining_wall"):
                got["walls"] += rings(g)
            elif not flat and p.get("highway") in WIDE | THIN:
                got["roads" if p["highway"] in WIDE else "streets"] += rings(g)
        if coast:  # 海岸線で枠を切り分け、線の右側 (海の側) の面だけを残す
            cut = unary_union([frame.exterior, *[c.intersection(frame) for c in coast]])
            for q in polygonize(cut):
                votes = 0
                for c in coast:
                    xy = list(c.coords)
                    for a, b in zip(xy, xy[1:]):
                        m = LineString([a, b])
                        if m.length and q.exterior.distance(m.centroid) < 1e-9:
                            k = 2e-6 / m.length
                            s = Point(m.centroid.x + (b[1] - a[1]) * k, m.centroid.y - (b[0] - a[0]) * k)
                            votes += 1 if q.contains(s) else -1
                if votes > 0:
                    got["sea"] += rings(q)
        out = {k: [[[round(x, 6), round(y, 6)] for x, y, *_ in r] for r in v] for k, v in got.items()}
        (OUT / f"shin-west-{place}.json").write_text(json.dumps(out, ensure_ascii=False))
        print(place, {k: len(v) for k, v in out.items()})


if __name__ == "__main__":
    main()
