"""The opening's three aerial cuts as renderer shots, timed to the narration (out/voice/timing.json).

    python3 narration.py && python3 make_shots.py         # writes shots/<cut>.json and prints the render commands

Cuts (the circles are the real ones, drawn in the same red as the thumbnails):
  hidaka    the anomaly: the national first (r 21.81 km, diameter 43.6 km) from the air, close and oblique, the
            circle drawn round on its words. No coast, no name, no pull out (the place is the video's answer)
  jukai     Mt Fuji and Aokigahara from the north-west, the largest empty circle centred in the sea of trees
            (35.4531 N, 138.6453 E, r 2.75 km; the best 1 km land pixel inside 35.44-35.50 N, 138.60-138.70 E of
            REPO/tmp/.cache/largest-empty-circle/radius_1km.npz)
  alps      the Southern Alps, Shizuoka's largest circle (rank.json prefectures_land 22, r 12.91 km)
  tokuyama  Gifu's largest circle (prefectures_land 21, r 12.16 km) with Tokuyama lake inside, a slow push in
The labels, the subtitles and the credit bar are drawn by compose.py. The renderer always writes its own credit;
with creditBar it sits in a 34 px bar at the bottom, which compose.py cuts off (a 3 % zoom).
"""
from __future__ import annotations

import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
IDEA = HERE.parent
RANK = json.loads((IDEA / "trial/out/rank.json").read_text())
JUKAI = {"lat": 35.4531, "lon": 138.6453, "r_land_1km": 2.75}
ALPS = RANK["prefectures_land"]["22"][0]
GIFU = RANK["prefectures_land"]["21"][0]
HIDAKA = RANK["japan_land_1km"][0]           # the national first: shown close, never named or pulled out from
RED = "#ff2b2b"
DRAW = [-0.005, 0.30]      # the national circle drawn round on "異変があります". In the page a line's draw window is a
                           # fraction of the cut (0-1), not seconds; it starts just before 0 so the first frame has a line


def circle(d: dict, n: int = 180) -> list[list[float]]:
    r, lat0, lon0 = d["r_land_1km"], d["lat"], d["lon"]
    return [[lon0 + r * math.sin(2 * math.pi * k / n) / (111.32 * math.cos(math.radians(lat0))),
             lat0 + r * math.cos(2 * math.pi * k / n) / 110.95] for k in range(n + 1)]


def cam(c, z, p, b):
    return {"center": c, "zoom": z, "pitch": p, "bearing": b}


def cuts(tl: dict) -> dict:
    L = {l["key"]: l for l in tl["lines"]}

    def at(key, kana=None):
        l = L[key]
        return l["start"] if kana is None else l["start"] + next(t for k, t in l["phrases"] if k.startswith(kana))

    t_jukai, t_alps = at("guess") - 0.3, at("guess", "ソレト")
    t_neither, t_inside = at("neither"), at("inside") - 0.3
    t_half = at("half")
    return {
        "hidaka": (0.0, t_half + 0.6,
                   cam([142.74, 42.56], 9.9, 50, 326), cam([142.735, 42.575], 10.15, 54, 338), HIDAKA, 1.7),
        "jukai": (t_jukai, t_alps - t_jukai + 0.5,
                  cam([138.66, 35.41], 11.7, 62, 146), cam([138.655, 35.43], 12.05, 64, 152), JUKAI, 1.3),
        "alps": (t_alps, t_neither - t_alps + 0.5,
                 cam([138.17, 35.23], 9.9, 58, 6), cam([138.165, 35.26], 10.15, 60, 12), ALPS, 1.5),
        "tokuyama": (t_inside, tl["total"] - t_inside + 0.3,
                     cam([136.47, 35.73], 10.45, 50, 340), cam([136.44, 35.70], 11.25, 56, 328), GIFU, 1.5),
    }


def main() -> None:
    tl = json.loads((HERE / "out/voice/timing.json").read_text())
    (HERE / "shots").mkdir(exist_ok=True)
    out = {}
    for name, (t0, dur, a, b, circ, ex) in cuts(tl).items():
        spec = {"width": 1920, "height": 1080, "fps": 30, "base": "seamlessphoto", "dem": "gsi", "hillshade": 0.3,
                "exaggeration": ex, "creditBar": True, "subtitles": False,
                "shots": [{"duration": round(dur, 3), "ease": "smoothstep", "from": a, "to": b,
                           "overlays": [dict({"type": "line", "coords": circle(circ), "color": RED, "width": 14},
                                             **({"draw": DRAW} if name == "hidaka" else {}))]}]}
        (HERE / "shots" / f"{name}.json").write_text(json.dumps(spec))
        out[name] = {"start": round(t0, 3), "dur": round(dur, 3)}
        rel = "projects/2026/12/16/largest-empty-circle/opening"
        print(f"node packages/renderer/dist/src/render.js {rel}/shots/{name}.json --project {rel} "
              f"--out {rel}/out/{name} --no-voice --layer map")
    (HERE / "out" / "cuts.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
