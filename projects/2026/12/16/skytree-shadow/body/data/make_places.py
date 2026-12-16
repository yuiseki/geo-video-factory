"""Writes places.json: where the narration's places sit on the map, from the research's own numbers.

Stations and towns are the geometric shadow tip at the minute the research found (path_and_area.json, stations and
municipalities_sequence; the tip of winter_minutes.json interpolated). The ends of the dark shadow are findings.md's.
usage: python3 data/make_places.py   (from body/)
"""
import json
from pathlib import Path

B = Path(__file__).resolve().parent
T = B.parent.parent / "trial" / "out"
wm = json.loads((T / "winter_minutes.json").read_text())
pa = json.loads((T / "path_and_area.json").read_text())


def tip(m):
    a = [r for r in wm if r["jst_min"] <= m][-1]
    b = next((r for r in wm if r["jst_min"] > m), a)
    ll = lambda r: (r["terrain_634_pt"][1], r["terrain_634_pt"][0]) if r.get("terrain_634_pt") else (r["flat_634_lon"], r["flat_634_lat"])
    (x0, y0), (x1, y1) = ll(a), ll(b)
    u = 0 if b is a else (m - a["jst_min"]) / (b["jst_min"] - a["jst_min"])
    return x0 + (x1 - x0) * u, y0 + (y1 - y0) * u


places = {"東京スカイツリー": {"lon": 139.8107, "lat": 35.710063}}
for name, m, _, dist in pa["stations"]:
    lon, lat = tip(m)
    places[name + "駅"] = {"lon": lon, "lat": lat, "jst_min": m, "dist_m": dist}
for name, m, dist in pa["municipalities_sequence"]:
    key = name.replace("埼玉県", "").replace("東京都", "").replace("千葉県", "").replace("茨城県", "")
    if key not in places:                       # the first time the tip enters it
        lon, lat = tip(m + 0.2)
        places[key] = {"lon": lon, "lat": lat, "jst_min": m, "dist_m": dist, "pref_name": name}
f, l = pa["tip_first"], pa["tip_last"]
places["ときがわ町の尾根"] = {"lon": f[5], "lat": f[4], "jst_min": f[0], "dist_m": f[3]}
places["行方市の端"] = {"lon": l[5], "lat": l[4], "jst_min": l[0], "dist_m": l[3]}
places["十条駅のあたり"] = {"lon": 139.7158, "lat": 35.7558, "jst_min": 7 * 60 + 1, "dist_m": 9960,
                      "note": "the dark (half-sun) shadow's farthest point in the morning (findings.md)"}
places["矢切駅のあたり"] = {"lon": 139.9073, "lat": 35.7567, "jst_min": 16 * 60 + 17, "dist_m": 10140,
                      "note": "the dark (half-sun) shadow's farthest point in the evening (findings.md)"}
(B / "places.json").write_text(json.dumps({"places": places}, ensure_ascii=False, indent=1) + "\n")
print(len(places), "places:", " ".join(places))
