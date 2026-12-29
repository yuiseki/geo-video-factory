"""九州新幹線 (新八代〜新水俣) と、岡山から四国、青函から北海道の線を、ショート用に取り出す。

GeoAI-master-skills を、このリポジトリの隣に置いておく。リポジトリの直下で流す。
  systemd-run --user --scope -q -p MemoryMax=4G -p MemorySwapMax=0 -p CPUQuota=200% -- python3 projects/_ideas/geoai-routes/trial/01_paths.py
出力: projects/2026/12/24/shorts-ideas/out/data/geoai-routes.json
"""

import csv
import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
SRC = REPO.parent / "GeoAI-master-skills/projects/_video/deep-b2-b1-a3-2026-12/outputs"
OUT = REPO / "projects/2026/12/24/shorts-ideas/out/data/geoai-routes.json"


def features(name):
    return json.loads((SRC / name).read_text())["features"]


def side(name):
    """切れた先の線と駅。駅は、同じ乗換駅をまとめて 1 つにし、切れた所からの近い順に並べる。"""
    lines = [dict(line=f["properties"]["line"], a=f["properties"]["km_start"], b=f["properties"]["km_end"], path=f["geometry"]["coordinates"])
             for f in features(f"B2/{name}_lines.geojson")]
    first = {}
    for f in features(f"B2/{name}_stations.geojson"):
        q = f["properties"]
        if q["group"] not in first or q["km"] < first[q["group"]]["km"]:
            first[q["group"]] = dict(name=q["name"], km=q["km"], at=f["geometry"]["coordinates"])
    return dict(lines=lines, stations=sorted(first.values(), key=lambda s: s["km"]))


def main():
    a3 = {f["properties"]["name"]: f["geometry"]["coordinates"] for f in features("A3/lines.geojson")}
    shin, straight, coast = a3["九州新幹線 新八代-新水俣"], a3["直線"], a3["肥薩おれんじ鉄道 八代-水俣"]
    tunnels = [f["geometry"]["coordinates"] for f in features("A3/tunnels.geojson") if f["properties"]["line"] == "shinkansen"]
    ways = [r for r in csv.DictReader((SRC / "B2/uno_tracks.csv").open()) if r["small"] == "508"]
    got = dict(shin=shin, straight=straight, coast=coast, tunnels=tunnels, okayama=side("okayama"), seikan=side("seikan"),
               tracks=[[float(r["lon"]), float(r["lat"]), int(r["uno_tracks"])] for r in ways])
    for k, n in (("okayama", 508), ("seikan", 421)):
        assert len(got[k]["stations"]) == n, (k, len(got[k]["stations"]))
    OUT.write_text(json.dumps(got, ensure_ascii=False))
    print("新幹線", len(shin), "点、トンネル", len(tunnels), "本、岡山の側", len(got["okayama"]["stations"]), "駅、青函の側", len(got["seikan"]["stations"]), "駅")
    print([s["name"] for s in got["okayama"]["stations"][:12]], sorted({x["line"] for x in got["okayama"]["lines"]})[:40])


if __name__ == "__main__":
    main()
