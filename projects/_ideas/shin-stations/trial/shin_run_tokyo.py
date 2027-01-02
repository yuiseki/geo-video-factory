"""東京駅の線路とホームを、OpenStreetMap から取り出す (shin_run.py の tokyo-tracks-gap)。リポジトリの直下で流す。

  systemd-run --user --scope -q -p MemoryMax=4G -p MemorySwapMax=0 -p CPUQuota=200% -- python3 projects/_ideas/shin-stations/trial/shin_run_tokyo.py

出力は projects/2026/12/24/shorts-ideas/out/data/shin-run-tokyo.json:
  tracks: 番線 (14〜23) の線、shin: そのほかの新幹線の線、other: 地上のほかの線路、platforms: 新幹線のホームの形
"""
import json
import subprocess
import tempfile
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[4]
PBF = REPO / "tmp/.cache/shin-stations/osm/tokyo-station.osm.pbf"
OUT = REPO / "projects/2026/12/24/shorts-ideas/out/data/shin-run-tokyo.json"


def main():
    with tempfile.TemporaryDirectory() as t:
        subprocess.run(["osmium", "tags-filter", str(PBF), "w/railway", "wr/public_transport=platform", "-o", f"{t}/r.osm.pbf"], check=True)
        subprocess.run(["osmium", "export", f"{t}/r.osm.pbf", "-f", "geojson", "-o", f"{t}/r.geojson"], check=True)
        rows = json.loads(Path(t, "r.geojson").read_text())["features"]
    got = {"tracks": {}, "shin": {"50": [], "60": []}, "other": [], "platforms": {}}
    for f in rows:
        q, g = f["properties"], f["geometry"]
        ref = str(q.get("railway:track_ref", ""))
        if q.get("railway") == "rail" and g["type"] == "LineString":
            c = g["coordinates"]
            if q.get("gauge") == "1435" and q.get("frequency") in ("50", "60"):
                if ref:
                    got["tracks"].setdefault(ref, []).append(c)
                else:
                    got["shin"][q["frequency"]].append(c)
            elif q.get("tunnel") != "yes" and "-" not in str(q.get("layer", "")):
                got["other"].append(c)
        elif "platform" in (q.get("railway"), q.get("public_transport")) and g["type"] in ("Polygon", "MultiPolygon"):
            ring = g["coordinates"][0] if g["type"] == "Polygon" else g["coordinates"][0][0]
            x, y = np.mean(ring, 0)
            if 139.7655 < x < 139.7695 and 35.678 < y < 35.684:
                got["platforms"][str(q.get("ref") or q.get("local_ref") or q.get("name") or f["id"] if "id" in f else q.get("ref"))] = ring
    for ref, parts in got["tracks"].items():  # 切れた線を、端どうしで 1 本につなぐ (南から北へ)
        line = parts.pop(0)
        while parts:
            for i, p in enumerate(parts):
                hit = [(a, b) for a in (line, line[::-1]) for b in (p, p[::-1]) if a[-1] == b[0]]
                if hit:
                    line = hit[0][0] + hit[0][1][1:]
                    parts.pop(i)
                    break
            else:
                raise SystemExit(f"{ref} 番線がつながらない")
        got["tracks"][ref] = line if line[0][1] < line[-1][1] else line[::-1]
    OUT.write_text(json.dumps(got, ensure_ascii=False))
    k = np.array([111320 * np.cos(np.radians(35.68)), 110950])
    for ref in sorted(got["tracks"]):
        p = np.array(got["tracks"][ref]) * k
        d = np.diff(p, axis=0)
        deg = np.degrees(np.arctan2(d[:, 0], d[:, 1]))
        print(ref, "番線 北の端", got["tracks"][ref][-1], "向き (真北から東へ)", np.round(deg, 1).tolist(), "長さ", np.round(np.hypot(*d.T)).tolist())
    print("ホーム", list(got["platforms"]), "新幹線", {k: len(v) for k, v in got["shin"].items()}, "ほか", len(got["other"]))


if __name__ == "__main__":
    main()
