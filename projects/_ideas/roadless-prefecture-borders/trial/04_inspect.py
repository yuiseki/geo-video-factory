"""道の少ない県の組の、またぎの所の道の名前と印を引く。
使い方: python3 04_inspect.py OUT hw.osm.pbf [段階1の数の上限=4]   (osmium が要る)"""
import pickle
import re
import subprocess
import sys
from urllib.parse import unquote

OUT, PBF = sys.argv[1:3]
LIM = int(sys.argv[3]) if len(sys.argv) > 3 else 4
R = pickle.load(open(OUT + "/links_osm.pkl", "rb"))
sel = {p: r for p, r in R.items() if r.get(1, {}).get("n", 0) <= LIM}
ids = {q[3] for r in sel.values() for L in (1, 2, 3, 4) if L in r for q in r[L]["pts"]}
ids |= {q[2] for r in sel.values() for L in (1, 2, 3) if L in r for q in (r["raw_pts"].get(L) or [])}
open(OUT + "/ids.txt", "w").write("\n".join(f"w{i}" for i in sorted(ids)))
o = subprocess.run(["osmium", "getid", "-i", OUT + "/ids.txt", PBF, "-f", "opl", "-o", "-"], capture_output=True, text=True, check=True).stdout
T = {}
for l in o.splitlines():
    m = re.search(r" T(\S*)", l)
    T[int(l.split(" ", 1)[0][1:])] = re.sub("%([0-9a-f]+)%", lambda k: chr(int(k[1], 16)), m[1])
for p, r in sorted(sel.items(), key=lambda x: x[1].get(1, {}).get("n", 0)):
    print("##", *p, {L: r[L]["n"] for L in (1, 2, 3, 4) if L in r})
    seen = set()
    for L in (1, 2, 3, 4):
        for k, X, Y, w, lv in r.get(L, {}).get("pts", []):
            if (w, round(Y, 3)) not in seen:
                seen.add((w, round(Y, 3)))
                print(f"  直接 段階{lv} {Y:.5f},{X:.5f} w{w} {T.get(w)}")
    for L in (1, 2, 3):
        for X, Y, w, lv, ca, cb in r.get("raw_pts", {}).get(L) or []:
            if (w, round(Y, 3)) not in seen:
                seen.add((w, round(Y, 3)))
                print(f"  またぐだけ 段階{lv} {Y:.5f},{X:.5f} w{w} 本体につながる=({ca},{cb}) {T.get(w)}")
