"""The map half of the opening as one shot (shots/opening.json), timed to the narration (out/voice/timing.json).

    python3 make_opening_shot.py

One take, no cuts (the HUD, the three questions, subtitles and credits are drawn by compose.py):
  anomaly, everyone  Japan on the globe at night
  children, cells    every 1 km square with children lights up (yellow: children, the whole video)
  one                the camera flies down to Yonaguni, the westernmost island
  start              the squares of Yonaguni outlined; Santa's road (red: the road, the whole video) hops through them
  east               out over Ishigaki and Miyako to Okinawa, the road drawn in its solved order
  leap               on to the Daito islands, then the road leaves due east over the Pacific and runs off the right
                     edge of the frame: where it lands (Ogasawara) is not shown, it is a question for the body
  q1..promise        the camera holds; compose.py darkens it and puts the questions on top

The road is tmp/.cache/santa-route/route.csv (trial/santa_route.py): 127,058 squares in the order LKH found.
Writes shots/opening.json, assets/*.png and out/timeline.json.
"""
from __future__ import annotations

import csv
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
REPO = next(p for p in HERE.parents if (p / "packages" / "pipeline").is_dir())
ROUTE = REPO / "tmp" / ".cache" / "santa-route" / "route.csv"
JAPAN = [137.0, 35.6]
YONAGUNI = [122.975, 24.458]
ISHIGAKI = [124.16, 24.37]
RED = "#ff3b3b"
R_KM = 6371.0
# the 1 km squares (third-level mesh): 45 seconds of longitude by 30 of latitude
DLON, DLAT = 1 / 80, 1 / 120


def km(a, b):
    l1, p1, l2, p2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin((l2 - l1) / 2) ** 2
    return 2 * R_KM * math.asin(math.sqrt(h))


def load_route():
    rows = list(csv.DictReader(ROUTE.open()))
    return [(float(r["lon"]), float(r["lat"]), int(r["children"])) for r in rows]


def children_raster(route, assets):
    """Every square with children as a glowing yellow dot, for the far view. One pixel per square, plus a glow."""
    w0, s0, e0, n0 = 122.5, 20.0, 154.5, 46.0
    W, H = round((e0 - w0) / DLON), round((n0 - s0) / DLAT)
    a = np.zeros((H, W), np.float32)
    for lon, lat, c in route:
        x, y = int((lon - w0) / DLON), int((n0 - lat) / DLAT)
        a[y, x] = max(a[y, x], 0.55 + 0.45 * min(1.0, math.log10(1 + c) / 3))
    core = Image.fromarray((a * 255).astype(np.uint8))
    glow = core.filter(ImageFilter.GaussianBlur(3))
    g = np.maximum(np.asarray(core, np.float32), np.asarray(glow, np.float32) * 2.6)
    rgba = np.zeros((H, W, 4), np.uint8)
    rgba[..., 0], rgba[..., 1], rgba[..., 2] = 255, 214, 92
    rgba[..., 3] = np.clip(g, 0, 255).astype(np.uint8)
    Image.fromarray(rgba).save(assets / "children.png")
    return [w0, s0, e0, n0]


def squares_raster(route, assets):
    """The squares of Yaeyama outlined, for the close views of Yonaguni and Ishigaki."""
    w0, s0, e0, n0 = 122.90, 24.00, 124.40, 24.65
    ppd = 4000                                    # pixels per degree
    W, H = round((e0 - w0) * ppd), round((n0 - s0) * ppd)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for lon, lat, c in route:
        if not (w0 < lon < e0 and s0 < lat < n0):
            continue
        x0, x1 = (lon - DLON / 2 - w0) * ppd, (lon + DLON / 2 - w0) * ppd
        y0, y1 = (n0 - lat - DLAT / 2) * ppd, (n0 - lat + DLAT / 2) * ppd
        d.rectangle((x0 + 3, y0 + 3, x1 - 3, y1 - 3), fill=(255, 214, 92, 70), outline=(255, 214, 92, 235), width=5)
    im.save(assets / "squares.png")
    return [w0, s0, e0, n0]


def main() -> None:
    timing = json.loads((HERE / "out" / "voice" / "timing.json").read_text())
    L = {l["key"]: l for l in timing["lines"]}

    def at(key, kana=None):
        line = L[key]
        if kana is None:
            return line["start"]
        return line["start"] + next(t for k, t in line["phrases"] if k.startswith(kana))

    def end(key):
        return L[key]["start"] + L[key]["dur"]

    total = timing["total"] + 1.2
    D = total
    f = lambda s: round(max(0.0, min(1.0, s / D)), 5)

    route = load_route()
    pts = [(lon, lat) for lon, lat, _ in route]
    assets = HERE / "assets"
    assets.mkdir(exist_ok=True)
    bb_children = children_raster(route, assets)
    bb_squares = squares_raster(route, assets)
    Image.new("RGBA", (4, 4), (3, 6, 16, 160)).save(assets / "dim.png")
    Image.new("RGBA", (4, 4), (3, 6, 16, 110)).save(assets / "dim_light.png")

    # where the road is cut into pieces, each drawn on its own words
    i_yon = 6                       # Yonaguni's six squares (0..5), then Hateruma
    i_east = 784                    # the last square of Okinawa (東村) before the Daito islands
    i_leap = 803                    # 北大東 -> 母島, 1,083 km: the longest leg
    assert km(pts[i_leap - 1], pts[i_leap]) > 1000
    cum = [0.0]
    for i in range(1, len(pts)):
        cum.append(cum[-1] + km(pts[i - 1], pts[i]))

    t_one = at("one")
    t_land = at("start") + 0.2                      # down over Yonaguni
    t_yon0, t_yon1 = at("start", "ヨナ") - 0.3, end("start") + 0.2
    t_east0, t_east1 = t_yon1 + 0.1, at("leap", "ダイトオ") + 0.4
    t_dai1 = at("leap", "キ") + 0.6
    t_leap0, t_leap1 = at("leap", "トツゼン") - 0.1, end("leap") + 0.6
    # the leap is drawn up to where it is well off the right edge; its head is never seen landing
    leap_to = 0.82
    a, b = pts[i_leap - 1], pts[i_leap]
    leap = [[a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u] for u in np.linspace(0, leap_to, 40)]

    ov = []
    ov.append({"type": "image", "src": "assets/dim.png", "bbox": [-180, -85, 180, 85], "maxzoom": 6,
               "show": [0, f(t_one + 1.8)], "fade": f(1.2)})
    ov.append({"type": "image", "src": "assets/dim_light.png", "bbox": [-180, -85, 180, 85], "maxzoom": 6,
               "show": [f(t_one + 0.8), 1], "fade": f(1.5)})
    ov.append({"type": "image", "src": "assets/children.png", "bbox": bb_children, "maxzoom": 8,
               "credit": "子ども: 令和2年国勢調査 1kmメッシュ (0〜14歳)",
               "show": [f(at("children") + 0.4), f(t_land + 1.0)], "fade": f(1.6)})
    ov.append({"type": "image", "src": "assets/squares.png", "bbox": bb_squares, "maxzoom": 14,
               "show": [f(t_land - 1.4), f(t_east0 + 3.5)], "fade": f(1.0)})
    # the far yellow comes back as the camera pulls out past the close views
    ov.append({"type": "image", "src": "assets/children.png", "bbox": bb_children, "maxzoom": 8,
               "show": [f(t_east0 + 2.2), 1], "fade": f(1.2)})
    ov.append({"type": "line", "coords": [list(p) for p in pts[:i_yon]], "color": RED, "width": 6,
               "draw": [f(t_yon0), f(t_yon1)], "show": [f(t_yon0), 1], "fade": f(0.2)})
    ov.append({"type": "line", "coords": [list(p) for p in pts[i_yon - 1:i_east + 1]], "color": RED, "width": 5,
               "draw": [f(t_east0), f(t_east1)], "show": [f(t_east0), 1], "fade": f(0.2)})
    ov.append({"type": "line", "coords": [list(p) for p in pts[i_east:i_leap]], "color": RED, "width": 5,
               "draw": [f(t_east1), f(t_dai1)], "show": [f(t_east1), 1], "fade": f(0.2)})
    ov.append({"type": "line", "coords": leap, "color": RED, "width": 7,
               "draw": [f(t_leap0), f(t_leap1)], "show": [f(t_leap0), 1], "fade": f(0.2)})

    hold = [129.6, 26.0]
    keys = [
        (0, JAPAN, 4.25, 0, 0),
        (at("children"), JAPAN, 4.45, 0, 0),
        (t_one, JAPAN, 4.6, 0, 0),
        (t_land, YONAGUNI, 12.2, 38, -8),
        (t_yon1, [YONAGUNI[0] + 0.01, YONAGUNI[1]], 12.0, 36, -6),
        (t_yon1 + 2.2, ISHIGAKI, 10.4, 20, 0),
        (at("east", "ミヤコ"), [125.0, 24.6], 8.4, 0, 0),
        (t_east1, [127.4, 25.6], 7.3, 0, 0),
        (t_leap0, [129.0, 25.9], 7.15, 0, 0),
        (t_leap1, hold, 7.05, 0, 0),
        (total, hold, 6.95, 0, 0),
    ]
    spec = {
        "width": 1920, "height": 1080, "fps": 30,
        "projection": "globe", "base": "seamlessphoto", "world": "bluemarble", "worldFade": [10.2, 11.4],
        "background": "#03060f",
        "sky": {"sky-color": "#03060f", "horizon-color": "#18304e", "fog-color": "#18304e",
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
        "total": total,
        "yon": [t_yon0, t_yon1], "east": [t_east0, t_east1], "dai": [t_east1, t_dai1], "leap": [t_leap0, t_leap1],
        "km": {"yon": cum[i_yon - 1], "east": cum[i_east], "dai": cum[i_leap - 1]},
        "lines": [{k: l[k] for k in ("key", "text", "wav", "start", "dur", "phrases")} for l in timing["lines"]],
    }
    (HERE / "out" / "timeline.json").write_text(json.dumps(timeline, ensure_ascii=False, indent=1))
    print(f"total {total:.2f} s, {len(ov)} overlays, km so far: {timeline['km']}")


if __name__ == "__main__":
    main()
