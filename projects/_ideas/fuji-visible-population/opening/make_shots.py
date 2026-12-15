"""Cut times from the narration, and the two aerial cuts as renderer shots.

    python3 make_shots.py      # writes out/timeline.json, shots/fly.json, shots/aikawa.json

Then render each (from the repository root, under the host's resource caps):
    node packages/renderer/dist/src/render.js projects/_ideas/fuji-visible-population/opening/shots/<name>.json \
         --project projects/_ideas/fuji-visible-population/opening \
         --out projects/_ideas/fuji-visible-population/opening/out/<name> --no-voice --layer map

Cuts (keys from narration.py; each cut starts a little before its first line):
  photo    tokyo            a real photo (CC0) of Fuji beyond Shibuya, slow push toward the summit
  fly      ask              aerial flight from over Tokyo Bay to Fuji; the "?割" card pops on 何割
  rings    near, anomaly    census mesh dots, rings at 100, 200, 300 km grow from Fuji; on 異変 a red ring and "？"
                            at 愛川町, inside the 100 km ring
  aikawa   aikawa           aerial, 愛川町 to Fuji: the red arrow draws on "富士山まで56km", a × on "見えません"
  ise      ise              relief map: a line runs from Fuji to 伊勢市 (208 km), a ring on "見えます"
  sweep    calc             a beam turns around Fuji like a lighthouse, red where the summit is seen
  promise  promise          the two towns on the map, × and ○, and the series name
The reason (丹沢 in front of 愛川町) is not shown here: the series says it in the closing line.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
W, H, FPS = 1920, 1080, 30
FUJI = [138.72742, 35.36064]
AIKAWA = [139.3247, 35.5283]          # 愛川町役場
CUTS = [("photo", "tokyo"), ("fly", "ask"), ("rings", "near"), ("aikawa", "aikawa"), ("ise", "ise"),
        ("sweep", "calc"), ("promise", "promise")]
LEAD = 0.25                           # a cut starts this long before its first line

CAM_BAY = {"center": [139.15, 35.40], "zoom": 10.2, "pitch": 80, "bearing": -108}
CAM_FUJI = {"center": [138.73, 35.375], "zoom": 12.0, "pitch": 60, "bearing": -20}
CAM_AIKAWA = {"center": [139.03, 35.43], "zoom": 9.95, "pitch": 56, "bearing": -118}


def arrow(p0, p1, color="#ff2b2b", width=20, head_km=3.0, draw=None):
    lon0, lat0 = p0
    lon1, lat1 = p1
    kx = 111.32 * math.cos(math.radians(lat1))
    dx, dy = (lon1 - lon0) * kx, (lat1 - lat0) * 110.95
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    shaft = {"type": "line", "coords": [p0, p1], "color": color, "width": width}
    if draw:
        shaft["draw"] = draw
    heads = []
    for s in (1, -1):
        a = math.radians(150 * s)
        hx = ux * math.cos(a) - uy * math.sin(a)
        hy = ux * math.sin(a) + uy * math.cos(a)
        h = {"type": "line", "coords": [[lon1 + hx * head_km / kx, lat1 + hy * head_km / 110.95], [lon1, lat1]],
             "color": color, "width": width}
        if draw:
            h["show"] = [draw[1], 1.0]
            h["fade"] = 0.02
        heads.append(h)
    return [shaft] + heads


def main() -> None:
    tm = json.loads((HERE / "out" / "voice" / "timing.json").read_text())
    lines = {l["key"]: l for l in tm["lines"]}
    starts = [max(0.0, lines[k]["start"] - LEAD) if i else 0.0 for i, (_, k) in enumerate(CUTS)]
    ends = starts[1:] + [tm["total"]]
    cuts = {name: [round(a, 3), round(b, 3)] for (name, _), a, b in zip(CUTS, starts, ends)}
    (HERE / "out" / "timeline.json").write_text(json.dumps({"total": tm["total"], "cuts": cuts, "lines": tm["lines"]},
                                                           ensure_ascii=False, indent=1))
    base = {"width": W, "height": H, "fps": FPS, "base": "seamlessphoto", "dem": "gsi", "hillshade": 0.3,
            "creditBar": False}
    (HERE / "shots").mkdir(exist_ok=True)
    a, b = cuts["fly"]
    fly = dict(base, exaggeration=1.3,
               shots=[{"duration": round(b - a, 3), "from": CAM_BAY, "to": CAM_FUJI, "path": "fly", "ease": "inOut"}])
    (HERE / "shots" / "fly.json").write_text(json.dumps(fly))
    # the arrow draws over the words "富士山まで56km"
    a, b = cuts["aikawa"]
    l = lines["aikawa"]
    ph = {k: x for k, x in l["phrases"]}
    t0 = l["start"] + next(x for k, x in l["phrases"] if k.startswith("フジ")) - a
    t1 = l["start"] + next(x for k, x in l["phrases"] if k.startswith("ロッキロ")) + 0.5 - a
    dur = b - a
    tip = [FUJI[0] + 0.03, FUJI[1] + 0.01]
    aik = dict(base, exaggeration=1.3,
               shots=[{"duration": round(dur, 3), "from": CAM_AIKAWA,
                       "to": dict(CAM_AIKAWA, zoom=CAM_AIKAWA["zoom"] + 0.12), "ease": "linear",
                       "overlays": arrow(AIKAWA, tip, draw=[round(t0 / dur, 3), round(t1 / dur, 3)])}])
    (HERE / "shots" / "aikawa.json").write_text(json.dumps(aik))
    for k, v in cuts.items():
        print(f"{k:7s} {v[0]:6.2f} {v[1]:6.2f}")
    print(f"arrow draws {t0:.2f}..{t1:.2f} s into the aikawa cut; phrases {list(ph)}")


if __name__ == "__main__":
    main()
