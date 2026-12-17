"""The opening's aerial cuts as renderer shots, timed to the narration (out/voice/timing.json).

    python3 narration.py && python make_shots.py     # writes shots/<cut>.json and out/cuts.json, prints the render commands

Run make_shots.py with numpy, scipy and scikit-image (it imports packaging/thumbs.py for the divide lines).

Cuts (the divide is the factory's own; the first cut is the series' anomaly, docs/plans/monetization.md 23, from trial/watershed.py, yellow with a black casing as in the thumbnails):
  airport    the anomaly: the divide across the north end of New Chitose airport, a red arrow to each side
  flight     Japan from above while the divide draws itself from Soya to Sata (on the line "line"), then a flight
             down to the north of Lake Biwa, where a red arrow runs 5 km from the basin's rim to Tsuruga bay
  ishiu      the valley of Ishiu (Tamba, Hyogo), the divide crossing the town, a red arrow at the pass (95.9 m)
  japan_end  Japan again with the whole line, slowly, for the closing question (who lives on which side)
Labels, subtitles and the credit bar are drawn by compose.py. The renderer's own credit bar is cut off there.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
IDEA = HERE.parent
sys.path.insert(0, str(IDEA / "packaging"))
from thumbs import ARROW, BIWA_RIM, ISHIU, TSURUGA, arrow, divide_lines  # noqa: E402

DIVIDE = "#fff019"

REL = "projects/_ideas/watershed-japan/opening"


def cam(c, z, p, b):
    return {"center": c, "zoom": z, "pitch": p, "bearing": b}


JAPAN_A = cam([137.6, 37.7], 5.0, 28, -12)
JAPAN_B = cam([137.5, 37.6], 5.12, 30, -12)
BIWA_A = cam([136.14, 35.575], 10.55, 50, -15)
BIWA_B = cam([136.13, 35.59], 10.8, 52, -15)
AIRPORT_AT = (141.675, 42.806)     # near the north end of New Chitose's runways (the divide, 19.9 m in the data)
AIRPORT_A = cam([141.695, 42.80], 12.3, 0, 0)   # straight above at one zoom: other views and zooms mix photo vintages here
AIRPORT_B = cam([141.685, 42.80], 12.3, 0, 0)
ISHIU_A = cam([135.04, 35.125], 12.2, 52, -4)
ISHIU_B = cam([135.035, 35.135], 12.6, 56, 0)


def japan_lines():
    lines = []
    for rg, bb in (("hokkaido", (139.3, 41.3, 146.0, 45.6)),
                   ("main_e", (135.5, 33.4, 142.2, 41.6)),
                   ("main_w", (129.5, 30.9, 135.5, 36.0))):
        lines += divide_lines(rg, bb, "side", step=3, min_pts=30)
    # north end first, northern segments first, so the line draws from Soya to Sata
    lines = [ln if ln[0][1] >= ln[-1][1] else ln[::-1] for ln in lines]
    return sorted(lines, key=lambda ln: -ln[0][1])


def drawn(lines, w0, w1, width=6):
    """Line overlays that draw one after another between shot fractions w0 and w1, by length."""
    lens = [sum(abs(b[0] - a[0]) + abs(b[1] - a[1]) for a, b in zip(ln, ln[1:])) for ln in lines]
    tot, acc, out = sum(lens), 0.0, []
    for ln, L in zip(lines, lens):
        a = w0 + (w1 - w0) * acc / tot
        acc += L
        b = w0 + (w1 - w0) * acc / tot
        out.append({"type": "line", "coords": ln, "color": DIVIDE, "width": width, "draw": [a, b], "show": [a, 1]})
    return out


def plain(lines, width, show=None):
    return [dict({"type": "line", "coords": ln, "color": DIVIDE, "width": width}, **({"show": show} if show else {}))
            for ln in lines]


def main() -> None:
    tl = json.loads((HERE / "out/voice/timing.json").read_text())
    L = {l["key"]: l for l in tl["lines"]}

    def at(key, kana=None):
        l = L[key]
        return l["start"] if kana is None else l["start"] + next(t for k, t in l["phrases"] if k.startswith(kana))

    jl = japan_lines()
    bl = divide_lines("main_e", (135.85, 35.35, 136.45, 35.85), "side", step=1)
    il = divide_lines("main_w", (134.9, 35.03, 135.25, 35.28), "side", step=1)

    # airport: the anomaly first (the divide across the north end of New Chitose airport, not named on screen)
    al = divide_lines("hokkaido", (141.55, 42.70, 141.90, 42.95), "side", step=1)
    t_f = at("line") - 0.3
    da = t_f + 0.4
    w0 = (at("anomaly", "フタツ") - 0.2) / da
    pt = min((p for ln in al for p in ln), key=lambda p: (p[0] - AIRPORT_AT[0]) ** 2 + (p[1] - AIRPORT_AT[1]) ** 2)
    seas = []
    for tip in ((pt[0] - 0.030, pt[1] + 0.022), (pt[0] + 0.030, pt[1] - 0.022)):   # north-west (Ishikari), south-east (Bibi)
        seas += [dict(o, show=[w0, 1]) for o in arrow(tuple(pt), tip, width=18, head_km=0.6)]
    airport = [{"duration": round(da, 3), "from": AIRPORT_A, "to": AIRPORT_B, "ease": "linear",
                "overlays": plain(al, 12) + seas}]
    print("airport divide point", pt)

    # flight: 3 shots (Japan, the descent, Lake Biwa), from the line "line"
    t_fly = at("biwa") - 0.2
    d1 = t_fly - t_f
    l0, l1 = at("line", "アメノ") - 0.2 - t_f, at("line") + L["line"]["dur"] - t_f
    d2 = at("biwa", "ビワ") + 0.3 - t_fly
    t_a = at("biwa", "ニホ")          # the arrow runs on 日本海, ahead of the badge on たった
    d3 = at("sign") - (t_fly + d2) + 0.4
    shaft, heads = arrow(BIWA_RIM, TSURUGA, width=22, head_km=1.1)[:1], arrow(BIWA_RIM, TSURUGA, width=22, head_km=1.1)[1:]
    a0 = (t_a - (t_fly + d2)) / d3
    a1 = a0 + 1.0 / d3
    for o in shaft:
        o.update(draw=[a0, a1], show=[a0, 1])
    for o in heads:
        o.update(show=[a1, 1])
    flight = [
        {"duration": round(d1, 3), "from": JAPAN_A, "to": JAPAN_B, "ease": "linear",
         "overlays": drawn(jl, l0 / d1, min(1.0, l1 / d1))},
        {"duration": round(d2, 3), "from": JAPAN_B, "to": BIWA_A, "ease": "smooth",
         "overlays": plain(jl, 6) + plain(bl, 10, show=[0.6, 1])},
        {"duration": round(d3, 3), "from": BIWA_A, "to": BIWA_B, "ease": "linear",
         "overlays": plain(bl, 10) + shaft + heads},
    ]
    # ishiu: from "sign" to "count"
    t_i = at("sign")
    di = at("count") - t_i + 0.4
    s0 = (at("sign", "ブンスイ") - t_i) / di
    ishiu = [{"duration": round(di, 3), "from": ISHIU_A, "to": ISHIU_B, "ease": "linear",
              "overlays": plain(il, 12) + [dict(o, show=[s0, 1]) for o in
                                           arrow((ISHIU[0], ISHIU[1] - 0.022), ISHIU, width=22, head_km=0.6)]}]
    # japan_end: from "count" to the end
    t_e = at("count")
    de = tl["total"] - t_e + 0.3
    end = [{"duration": round(de, 3), "from": JAPAN_B, "to": JAPAN_A, "ease": "linear", "overlays": plain(jl, 6)}]

    cuts = {"airport": (0.0, airport), "flight": (t_f, flight), "ishiu": (t_i, ishiu), "japan_end": (t_e, end)}
    (HERE / "shots").mkdir(exist_ok=True)
    out = {}
    for name, (t0, shots) in cuts.items():
        ex = {"japan_end": 1.0, "airport": 1.3}.get(name, 1.6)
        spec = {"width": 1920, "height": 1080, "fps": 30, "base": "seamlessphoto", "dem": "gsi", "hillshade": 0.3,
                "exaggeration": ex, "creditBar": True, "subtitles": False, "shots": shots}
        (HERE / "shots" / f"{name}.json").write_text(json.dumps(spec))
        out[name] = {"start": round(t0, 3), "dur": round(sum(s["duration"] for s in shots), 3)}
        print(f"node packages/renderer/dist/src/render.js {REL}/shots/{name}.json --project {REL} "
              f"--out {REL}/out/{name} --no-voice --layer map")
    (HERE / "out" / "cuts.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out))


if __name__ == "__main__":
    main()
