"""道路の線を、車が通れる度合いの段階を付けて、頂点の配列に書き出す。

入力: osmium tags-filter japan-260831.osm.pbf w/highway r/admin_level=4 -o hw.osm.pbf で作った抽出
使い方 (pyosmium が要る):
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
    python3 02_roads.py hw.osm.pbf OUT

段階:
  1 一般の車が通れる舗装の道 (高速道路から residential まで。未舗装、通行の制限の印が無い物)
  2 車が通れる印の、林道や農道 (track)、未舗装の道、施設の中の道 (service)
  3 車の形の道だが、一般車の通行を止める印がある道 (access や motor_vehicle が no、private など)
  4 歩く道 (path、footway、steps、cycleway など)
工事中と計画中の道 (construction、proposed) と、廃道 (abandoned など) は数えない。
"""
import array
import sys

import numpy as np
import osmium

SRC, OUT = sys.argv[1:3]
ROAD = {"motorway", "trunk", "primary", "secondary", "tertiary", "unclassified", "residential",
        "living_street", "road"}
FOOT = {"path", "footway", "steps", "cycleway", "bridleway", "pedestrian", "corridor"}
BAN = {"no", "private", "forestry", "agricultural", "permit", "emergency", "official", "military",
       "delivery", "psv", "bus"}
UNPAVED = {"unpaved", "gravel", "fine_gravel", "compacted", "dirt", "earth", "ground", "grass", "sand",
           "mud", "pebblestone", "rock", "woodchips", "grass_paver"}


def level(t):
    h = t.get("highway").replace("_link", "")
    if h in FOOT:
        return 0 if t.get("foot") == "no" else 4
    if h == "busway":
        return 3
    if h not in ROAD and h not in ("track", "service"):
        return 0
    lim = None
    for k in ("access", "vehicle", "motor_vehicle", "motorcar"):
        if k in t:
            lim = t.get(k)
    if lim in BAN:
        return 3
    if h in ("track", "service") or t.get("surface") in UNPAVED:
        return 2
    return 1


class H(osmium.SimpleHandler):
    def __init__(self):
        super().__init__()
        self.n, self.x, self.y = array.array("q"), array.array("i"), array.array("i")
        self.w, self.l, self.c = array.array("q"), array.array("b"), array.array("i")
        self.bad = 0

    def way(self, w):
        if "highway" not in w.tags or w.tags.get("area") == "yes":
            return
        v = level(w.tags)
        if not v:
            return
        k = 0
        for n in w.nodes:
            if not n.location.valid():
                self.bad += 1
                continue
            self.n.append(n.ref)
            self.x.append(n.location.x)
            self.y.append(n.location.y)
            k += 1
        self.w.append(w.id)
        self.l.append(v)
        self.c.append(k)


h = H()
h.apply_file(SRC, locations=True, idx=f"sparse_file_array,{OUT}/loc.idx")
for k, d in dict(n="i8", x="i4", y="i4", w="i8", l="i1", c="i4").items():
    np.save(f"{OUT}/r_{k}.npy", np.frombuffer(getattr(h, k), d))
l = np.frombuffer(h.l, "i1")
print("way", len(l), "頂点", len(h.n), "位置の無い頂点", h.bad, "段階ごと", np.bincount(l))
