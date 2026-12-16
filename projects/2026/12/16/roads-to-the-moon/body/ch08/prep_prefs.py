"""Once: the 47 prefectures' outlines, thinned, from 国土数値情報 N03 (行政区域, 2021-01-01) already in the shared
cache (tmp/.cache/enclaves-of-japan/n03/*.geojson), into tmp/.cache/roads-to-the-moon/pref_rings_n03_2021.json.

Each municipality's outer rings are kept (holes dropped), points closer than STEP degrees to the last kept one
dropped. render.py fills the rings; the prefecture borders come from where the filled labels change.
"""
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import common as C  # noqa: E402

SRC = C.REPO / "tmp" / ".cache" / "enclaves-of-japan" / "n03"
OUT = C.REPO / "tmp" / ".cache" / "roads-to-the-moon" / "pref_rings_n03_2021.json"
STEP = 0.003


def thin(ring):
    out = [ring[0]]
    for x, y in ring[1:]:
        if abs(x - out[-1][0]) + abs(y - out[-1][1]) >= STEP:
            out.append((round(x, 4), round(y, 4)))
    return out if len(out) >= 4 else None


def area_km2(ring):
    lat0 = math.radians(sum(p[1] for p in ring) / len(ring))
    kx, ky = 111.32 * math.cos(lat0), 110.57
    s = 0.0
    for (x1, y1), (x2, y2) in zip(ring, ring[1:] + ring[:1]):
        s += x1 * kx * y2 * ky - x2 * kx * y1 * ky
    return abs(s) / 2


def main():
    prefs = {}
    for f in sorted(SRC.glob("N03-21_*_210101.geojson")):
        fc = json.loads(f.read_text())
        rings, name, area = [], None, 0.0
        for ft in fc["features"]:
            g = ft["geometry"]
            if g is None:
                continue
            name = ft["properties"]["N03_001"]
            polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
            for p in polys:
                r = thin([tuple(c[:2]) for c in p[0]])
                if r:
                    rings.append(r)
                    area += area_km2(r)
        prefs[name] = {"rings": rings, "area_km2": round(area, 1)}
        print(name, len(rings), round(area, 1), flush=True)
        del fc
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"source": "国土数値情報 行政区域データ N03 (2021-01-01), 国土交通省", "step_deg": STEP,
                               "prefectures": prefs}, ensure_ascii=False, separators=(",", ":")))
    print(OUT, OUT.stat().st_size)


if __name__ == "__main__":
    main()
