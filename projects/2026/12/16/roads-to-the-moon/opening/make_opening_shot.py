"""The map half of the opening as one shot (shots/opening.json), timed to the narration (out/voice/timing.json).

    python3 make_opening_shot.py [--osm planet_osm_line.parquet]

The opening starts (recap, roads) on the Earth and the Moon where the first part ended, drawn by compose.py; the map
shot starts at T0, just before "network", and every time below is from the start of the whole opening.
The camera, one take:
  network  the Suita junction (名神, 中国道, 近畿道) from the air, its carriageways drawn in orange
  ask      up and out to the whole of Japan; the map dims and every expressway lights orange ("should reach the Moon")
  peel     the expressways come off the map and run east from Suita as one line along a great circle
  total    the line has stopped short: 9,201 km ("あれ？")
  lap      a faint line is the rest of one lap of the Earth (0.23 of it done)
  but      back over Japan, the expressways on the map again
  kinds    national roads (blue), prefectural (green), then the municipal roads (white) light up on their words
  all      every road is peeled off as the camera pulls out to the whole globe, handed to compose.py (the Earth
           and the Moon to scale) by a cross-fade
Everything that is not on the map (counters, the four kinds of road, subtitles, credits) is drawn by compose.py,
so it can run on across both halves. The map is rendered with --layer map.

Writes shots/opening.json and out/timeline.json (the times compose.py and earth_moon.py share).
Needs ../trial/out/road_raster/*.png (../trial/road_raster.py, ../trial/road_layers.py).
"""
from __future__ import annotations

import argparse
import json
import math
import shutil
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
TRIAL = HERE.parent / "trial"
SUITA = [135.5435, 34.8085]          # 吹田ジャンクション (OSM motorway_junction nodes)
JAPAN = [136.6, 37.3]
EXPRESSWAY_KM = 9_201                # 高速自動車国道, 道路統計年報 2025 (2024-03-31)
EARTH_LAP_KM = 40_075                # the equator
R_KM = 6371.0
HANDOFF_ZOOM = 0.55                  # the globe's size when earth_moon.py takes over


def destination(lon, lat, bearing, km):
    p1, l1, b, d = math.radians(lat), math.radians(lon), math.radians(bearing), km / R_KM
    p2 = math.asin(math.sin(p1) * math.cos(d) + math.cos(p1) * math.sin(d) * math.cos(b))
    l2 = l1 + math.atan2(math.sin(b) * math.sin(d) * math.cos(p1), math.cos(d) - math.sin(p1) * math.sin(p2))
    return [math.degrees(l2), math.degrees(p2)]


def great_circle(km, step=50.0):
    """From Suita due east along a great circle; longitudes kept continuous across 180."""
    pts, prev = [], None
    for i in range(int(km / step) + 1):
        lon, lat = destination(*SUITA, 90, min(i * step, km))
        if prev is not None:
            while lon - prev > 180:
                lon -= 360
            while lon - prev < -180:
                lon += 360
        pts.append([round(lon, 4), round(lat, 4)])
        prev = lon
    return pts


def suita_lines(parquet: str | None) -> list[list[list[float]]]:
    cache = HERE / "out" / "suita_motorway.json"
    if not cache.exists():
        assert parquet, "--osm planet_osm_line.parquet is needed once, to cut the junction's lines"
        sql = f"""INSTALL spatial; LOAD spatial;
          COPY (SELECT highway, ST_AsGeoJSON(ST_Transform(way, 'EPSG:3857', 'EPSG:4326', always_xy := true)) AS g
                FROM read_parquet('{parquet}')
                WHERE highway IN ('motorway', 'motorway_link')
                  AND ST_Intersects(way, ST_Transform(ST_MakeEnvelope(135.515, 34.79, 135.575, 34.826),
                                                      'EPSG:4326', 'EPSG:3857', always_xy := true)))
          TO '{cache}' (FORMAT json, ARRAY true);"""
        subprocess.run(["uv", "run", "--no-project", "-q", "--with", "duckdb>=1.5.5", "python", "-c",
                        f"import duckdb; duckdb.connect().execute({sql!r})"], check=True)
    rows = json.loads(cache.read_text())
    out = []
    for r in rows:
        g = r["g"] if isinstance(r["g"], dict) else json.loads(r["g"])
        parts = [g["coordinates"]] if g["type"] == "LineString" else g["coordinates"]
        out += [[[round(x, 6), round(y, 6)] for x, y in p] for p in parts]
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--osm")
    args = ap.parse_args()
    timing = json.loads((HERE / "out" / "voice" / "timing.json").read_text())
    L = {l["key"]: l for l in timing["lines"]}

    def at(key, kana=None):
        """When a line, or one of its accent phrases, starts."""
        line = L[key]
        if kana is None:
            return line["start"]
        return line["start"] + next(t for k, t in line["phrases"] if k.startswith(kana))

    def end(key):
        return L[key]["start"] + L[key]["dur"]

    T0 = at("network") - 0.4                   # the map shot starts here (compose.py cross-fades into it)
    handoff = at("all", "ツナイデ") + 1.0      # the globe is out at HANDOFF_ZOOM here; the cross-fade starts
    D = handoff + 0.9 - T0                     # the map half runs on under the cross-fade
    f = lambda s: round(max(0.0, min(1.0, (s - T0) / D)), 5)

    # layers, copied where the renderer serves them (the project root is this directory)
    roads = HERE / "assets" / "roads"
    roads.mkdir(parents=True, exist_ok=True)
    for n in ["expressway", "national", "prefectural", "municipal"]:
        shutil.copy(TRIAL / "out" / "road_raster" / f"{n}.png", roads / f"{n}.png")
    bbox = json.loads((TRIAL / "out" / "road_raster" / "layers.json").read_text())["bbox"]
    from PIL import Image
    Image.new("RGBA", (4, 4), (22, 22, 29, 175)).save(roads / "dim.png")

    lap_frac = EXPRESSWAY_KM / EARTH_LAP_KM
    arc = great_circle(EXPRESSWAY_KM)
    ring = great_circle(EARTH_LAP_KM)[len(arc) + 1:]   # only the rest of the lap: under the orange line it doubled
    # peeled off the map and laid out in one line; it stops short just before "あれ？"
    t_peel = at("peel", "ハガシテ")
    t_arc0, t_arc1 = t_peel + 0.3, at("total") - 0.2
    t_back = at("but", "ニホンノ") - 0.6          # back over Japan: the expressways are on the map again
    t_strip = at("all", "ハガシテ")               # every road peeled off

    ov = []
    # the dark veil and the four kinds of road; each kind comes in on its word
    far = T0 + 7.8          # the camera is out past zoom 8 here: the road layers are made for the far view only
    ov.append({"type": "image", "src": "assets/roads/dim.png", "bbox": [-180, -85, 180, 85], "maxzoom": 6,
               "show": [f(far - 1.0), 1], "fade": f(1.6)})
    lit = {"expressway": t_back, "national": at("kinds", "コクドオ"),
           "prefectural": at("kinds", "トドオフケンドオ"), "municipal": at("kinds", "イエノ")}
    # drawn bottom to top; the municipal roads over the prefectural ones, so the last flood is white
    for n in ["prefectural", "municipal", "national", "expressway"]:
        ov.append({"type": "image", "src": f"assets/roads/{n}.png", "bbox": bbox, "maxzoom": 12,
                   "credit": "道路: © OpenStreetMap contributors (2026-08-31)",
                   "show": [f(lit[n]), f(t_strip + 0.8)], "fade": f(1.4 if n == "municipal" else 0.8)})
    # the expressways the first time, until they are peeled off into the line
    ov.append({"type": "image", "src": "assets/roads/expressway.png", "bbox": bbox, "maxzoom": 12,
               "show": [f(far), f(t_peel + 1.2)], "fade": f(0.8)})
    # the junction's carriageways
    for c in suita_lines(args.osm):
        ov.append({"type": "line", "coords": c, "color": "#ff7a1a", "width": 5,
                   "draw": [f(T0 + 0.8), f(T0 + 3.8)], "show": [f(T0 + 0.8), f(far + 1.0)], "fade": f(1.0)})
    # one lap, and the expressways laid along it
    # the rest of the lap as a faint line baked into a whole-world image (a line overlay has a white casing; a polygon's
    # closing edge cut across the globe)
    W, H = 8192, 4096
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    from PIL import ImageDraw
    dr = ImageDraw.Draw(im)
    seg = []
    for lon, lat in ring:
        lon = (lon + 180) % 360 - 180
        p = ((lon + 180) / 360 * W, (85 - lat) / 170 * H)
        if seg and abs(p[0] - seg[-1][0]) > W / 2:
            dr.line(seg, fill=(255, 255, 255, 150), width=5)
            seg = []
        seg.append(p)
    dr.line(seg, fill=(255, 255, 255, 150), width=5)
    im.save(roads / "ring.png")
    ov.append({"type": "image", "src": "assets/roads/ring.png", "bbox": [-180, -85, 180, 85], "maxzoom": 6,
               "show": [f(at("lap", "チキュウオ") - 0.2), f(at("but", "マダ"))], "fade": f(0.5)})
    ov.append({"type": "line", "coords": arc, "color": "#ff7a1a", "width": 7,
               "draw": [f(t_arc0), f(t_arc1)], "show": [f(t_arc0), f(at("but", "マダ"))], "fade": f(0.5)})

    # the camera
    head = lambda u: arc[min(len(arc) - 1, int(u * (len(arc) - 1)))]
    keys = [
        (T0, SUITA, 15.7, 52, -32),
        (T0 + 4.8, [SUITA[0] + 0.001, SUITA[1] + 0.001], 15.1, 46, -18),
        (T0 + 7.9, JAPAN, 5.15, 0, 0),        # the pull-out of the first version, which looked right
        (at("peel", "チズカラ"), JAPAN, 5.0, 0, 0),
        # Japan at one side, the end of the line at the other, the rest of the lap running on to the limb
        (t_arc0 + 0.6, [head(0.45)[0], head(0.45)[1] + 2], 2.45, 0, 0),
        (at("lap"), [head(0.5)[0] + 3, head(0.5)[1] + 2], 2.4, 0, 0),
        (at("but", "マダ"), [head(0.5)[0] + 5, head(0.5)[1] + 2], 2.3, 0, 0),
        (t_back + 0.6, JAPAN, 5.0, 0, 0),
        (at("kinds") - 0.1, JAPAN, 5.1, 0, 0),
        (t_strip, JAPAN, 5.35, 0, 0),
        (handoff, JAPAN, HANDOFF_ZOOM, 0, 0),
        (T0 + D, JAPAN, HANDOFF_ZOOM, 0, 0),
    ]
    spec = {
        "width": 1920, "height": 1080, "fps": 30,
        "projection": "globe", "base": "seamlessphoto", "world": "bluemarble", "worldFade": [7, 8.5],
        "background": "#16161d",
        "sky": {"sky-color": "#16161d", "horizon-color": "#40404a", "fog-color": "#40404a",
                "sky-horizon-blend": 0.5, "horizon-fog-blend": 0.6, "fog-ground-blend": 0.9,
                "atmosphere-blend": ["interpolate", ["linear"], ["zoom"], 0, 1, 5, 1, 7, 0]},
        "dem": "gsi", "hillshade": False, "exaggeration": 1, "fov": 36.87,
        "creditBar": True, "subtitles": False,
        "shots": [{"duration": round(D, 3), "ease": "linear", "path": "fly",
                   "keys": [{"t": f(t), "center": c, "zoom": z, "pitch": p, "bearing": b} for t, c, z, p, b in keys],
                   "overlays": ov}],
    }
    (HERE / "shots").mkdir(exist_ok=True)
    (HERE / "shots" / "opening.json").write_text(json.dumps(spec, ensure_ascii=False))
    timeline = {
        "map_start": T0, "map_end": T0 + D, "handoff": handoff, "handoff_zoom": HANDOFF_ZOOM, "japan": JAPAN,
        "total": timing["total"] + 1.6,
        "lit": lit, "arc": [t_arc0, t_arc1], "lap_frac": lap_frac, "strip": t_strip,
        "lines": [{k: l[k] for k in ("key", "text", "wav", "start", "dur", "phrases")} for l in timing["lines"]],
    }
    (HERE / "out" / "timeline.json").write_text(json.dumps(timeline, ensure_ascii=False, indent=1))
    print(f"map half {T0:.2f}-{T0 + D:.2f} s, hand-off at {handoff:.2f} s, whole {timeline['total']:.2f} s, "
          f"{len(ov)} overlays, lap {lap_frac:.3f}")


if __name__ == "__main__":
    main()
