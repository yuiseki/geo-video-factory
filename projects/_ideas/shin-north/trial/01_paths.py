"""青函トンネル、筑紫トンネル、札幌のショートの線を取り出す。鉄道は国土数値情報 N02-25 (CC BY 4.0)。

リポジトリの直下で、メモリの上限を掛けて流す。
  systemd-run --user --scope -q -p MemoryMax=4G -p MemorySwapMax=0 -p CPUQuota=200% -- python3 projects/_ideas/shin-north/trial/01_paths.py
出力: projects/2026/12/24/shorts-ideas/out/data/line-shapes-sn-*.json
札幌の北海道新幹線は線路のデータに無い。sn-sapporo は、並走する計画だった函館線の形。
sn-chikushi-dams は OpenStreetMap (ODbL) の貯水池。入力は dam-submerged-homes/trial/03_sum_map.py の手順で作る dams.geojsonseq。
sn-chikushi-ground は、線路の真上の地面の高さ (地理院の標高タイル、ズーム 12)。
"""

import importlib.util
import json
import sys
from pathlib import Path

spec = importlib.util.spec_from_file_location("january", Path(__file__).resolve().parents[2] / "line-shapes/trial/04_january.py")
J = importlib.util.module_from_spec(spec)
spec.loader.exec_module(J)
P = J.P
HOKKAIDO, KYUSHU = "北海道旅客鉄道", "九州旅客鉄道"

JOBS = {
    "sn-seikan": ("北海道新幹線", HOKKAIDO, ["奥津軽いまべつ", "木古内"]),
    "sn-chikushi": ("九州新幹線", KYUSHU, ["博多", "新鳥栖", "久留米"]),
    "sn-sapporo": ("函館線", HOKKAIDO, ["手稲", "発寒", "琴似", "桑園", "札幌"]),
}

# 貯水池の中の 1 点。名前の無い 2 つは、土木学会の論文 (2009 年) の図-2 と表-1 の離れ (約 2.6 km と約 3.4 km) で決めた
DAMS = {"牛頸": (130.4797, 33.4838), "山神": (130.4835, 33.4539), "南畑": (130.4220, 33.4311), "河内": (130.4865, 33.4078)}


def dams():
    best = {}
    for t in Path("tmp/.cache/dam-submerged-homes/dams.geojsonseq").open(encoding="utf8"):
        f = json.loads(t.strip("\x1e\n "))
        if f["geometry"]["type"] != "MultiPolygon" or f["properties"].get("waterway") == "dam":
            continue
        for ring in (q[0] for q in f["geometry"]["coordinates"]):
            c = [sum(v[i] for v in ring) / len(ring) for i in (0, 1)]
            for name, at in DAMS.items():
                d = P.km(c, at)
                if d < 0.4 and d < best.get(name, (9,))[0]:
                    best[name] = (d, ring)
    assert len(best) == 4, best.keys()
    return {k: v[1] for k, v in best.items()}


def ground_along(path):
    """線の上の、100 m ごとの (起点からの km, 地面の高さ m)。"""
    sys.path.insert(0, str(Path("projects/2026/12/23/shinkansen-detours/trial").resolve()))
    import terrain

    dem, out, s, step = terrain.Dem(12), [], 0.0, 0.0
    for a, b in zip(path, path[1:]):
        d = P.km(a, b)
        while step <= s + d:
            q = (step - s) / d
            out.append((round(step, 2), round(float(dem.sample(a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q)), 1)))
            step += 0.1
        s += d
    return out


if __name__ == "__main__":
    rail = json.loads((P.N02 / "N02-25_RailroadSection.geojson").read_text())["features"]
    stations = json.loads((P.N02 / "N02-25_Station.geojson").read_text())["features"]
    for name, (line, owner, names) in JOBS.items():
        at = {}
        for f in stations:
            q, c = f["properties"], f["geometry"]["coordinates"]
            if q["N02_003"] == line and q["N02_004"] == owner and q["N02_005"] in names:
                at[q["N02_005"]] = c[len(c) // 2]
        p = P.route(P.graph(rail, [line], owner), [at[n] for n in names])
        print(name, f"{len(p)} 点、線路 {J.length(p):.1f} km、直線 {P.km(p[0], p[-1]):.1f} km")
        J.save(name, line=dict(path=p, km=J.length(p), straight=P.km(p[0], p[-1]), stations={n: at[n] for n in names}))
    print("大間崎から汐首岬", f"{P.km((140.912947, 41.546473), (140.967953, 41.710333)):.1f} km")
    line = json.loads((P.OUT / "line-shapes-sn-chikushi.json").read_text())["line"]
    water = dams()
    for name, ring in water.items():
        print(name, f"線路から {min(P.km(a, b) for a in line['path'] for b in ring[::4]):.1f} km")
    J.save("sn-chikushi-dams", rings=water)
    g = ground_along(line["path"])
    print("地面の高さ", [v for v in g if v[0] % 2 < 0.05])
    J.save("sn-chikushi-ground", ground=g)
