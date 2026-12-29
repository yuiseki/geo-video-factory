"""rail-metro のショート 3 本の線を取り出し、曲がりを測る。鉄道は国土数値情報 N02-25 (CC BY 4.0)。

リポジトリの直下で、メモリの上限を掛けて流す。
  systemd-run --user --scope -q -p MemoryMax=4G -p MemorySwapMax=0 -p CPUQuota=200% -- python3 projects/_ideas/rail-metro/trial/01_paths.py
出力: projects/2026/12/24/shorts-ideas/out/data/line-shapes-rm-*.json
"""

import importlib.util
import json
from pathlib import Path
import numpy as np

spec = importlib.util.spec_from_file_location("january", Path(__file__).resolve().parents[2] / "line-shapes/trial/04_january.py")
J = importlib.util.module_from_spec(spec)
spec.loader.exec_module(J)
P, METRO = J.P, "東京地下鉄"

JOBS = {
    "rm-hibiya": ("2号線日比谷線", METRO, ["北千住", "上野", "秋葉原", "人形町", "茅場町", "築地", "東銀座", "銀座", "日比谷", "霞ヶ関", "神谷町", "六本木", "広尾", "恵比寿", "中目黒"]),
    "rm-hanzomon": ("11号線半蔵門線", METRO, ["渋谷", "表参道", "青山一丁目", "永田町", "半蔵門", "九段下", "神保町", "大手町", "三越前"]),
    "rm-ginza": ("3号線銀座線", METRO, ["渋谷", "表参道", "青山一丁目", "赤坂見附", "虎ノ門", "新橋", "銀座", "日本橋", "三越前"]),
    "rm-yurikamome": ("東京臨海新交通臨海線", "ゆりかもめ", ["汐留", "竹芝", "日の出", "芝浦ふ頭", "お台場海浜公園", "台場"]),
}


# 新潮の記事が「交差点の下をほぼ直角に曲がる」とした 6 区間
SIX = [("人形町", "茅場町"), ("築地", "東銀座"), ("日比谷", "霞ヶ関"), ("神谷町", "六本木"), ("六本木", "広尾"), ("広尾", "恵比寿")]


def with_loop(p, rail):
    """ゆりかもめの輪を足す。輪は同じ点に戻るので、最短の道をたどると飛ばされる。"""
    c = next(f["geometry"]["coordinates"] for f in rail if f["properties"]["N02_004"] == "ゆりかもめ" and [139.75493, 35.63735] in f["geometry"]["coordinates"])
    c = [tuple(v) for v in c]
    ring = c[c.index(c[-1]) :]
    i = p.index(c[-1])
    m = metres(ring)
    print(f"  輪 {J.length(ring) * 1000:.0f} m、東西の幅 {np.ptp(m[:, 0]):.0f} m、南北の幅 {np.ptp(m[:, 1]):.0f} m")
    return p[:i] + ring + p[i + 1 :], ring


def metres(p):
    p = np.array(p, float)
    c = p.mean(0)
    return (p - c) * [111320 * np.cos(np.radians(c[1])), 110950]


def turns(p, step=20.0, half=100.0):
    """線を 20 m ごとに読み直し、前後 100 m の向きの差 (度) を返す。左曲がりが正。"""
    m = metres(p)
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(m, axis=0).T))]
    s = np.arange(0, d[-1], step)
    q = np.stack([np.interp(s, d, m[:, i]) for i in (0, 1)], 1)
    k = int(half / step)
    a = np.unwrap(np.arctan2(*(q[k:] - q[:-k]).T[::-1]))
    return s[k:-k], np.degrees(a[k:] - a[:-k]), np.degrees(a), s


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
        more = {}
        if name == "rm-yurikamome":
            p, more["ring"] = with_loop(p, rail)
        print(name, f"{len(p)} 点、線路 {J.length(p):.1f} km、直線 {P.km(p[0], p[-1]):.1f} km")
        d = np.r_[0, np.cumsum([P.km(a, b) for a, b in zip(p, p[1:])])] * 1000
        where = {n: d[int(np.argmin([P.km(at[n], v) for v in p]))] for n in names}
        print("  駅の位置 (km)", {n: round(v / 1000, 2) for n, v in where.items()})
        s, t, a, s0 = turns(p)
        if name == "rm-hibiya":
            more["bends"] = []
            for x, y in SIX:  # 駅から 100 m より離れた所で、いちばん曲がる点
                k = np.flatnonzero((s > where[x] + 100) & (s < where[y] - 100))
                b = k[int(np.argmax(np.abs(t[k])))]
                w = np.interp(s[b], d, np.array(p)[:, 0]), np.interp(s[b], d, np.array(p)[:, 1])
                more["bends"].append(w)
                print(f"  {x}と{y}の間 {t[b]:+.0f} 度  {w[1]:.4f}, {w[0]:.4f}")
        J.save(name, line=dict(path=p, km=J.length(p), straight=P.km(p[0], p[-1]), stations={n: at[n] for n in names}), **more)
        while np.abs(t).max() > 40:  # 200 m のうちに 40 度より曲がる所
            i = int(np.argmax(np.abs(t)))
            j = int(np.argmin(np.abs(np.array(d) - s[i])))
            print(f"  {s[i] / 1000:.2f} km で {t[i]:+.0f} 度  {p[j][1]:.4f}, {p[j][0]:.4f}")
            t[np.abs(s - s[i]) < 200] = 0
        if name == "rm-yurikamome":
            k = (s0[: len(a)] > where["芝浦ふ頭"]) & (s0[: len(a)] < where["お台場海浜公園"])
            print(f"  芝浦ふ頭とお台場海浜公園の間の向きの変わり {np.ptp(a[k]):.0f} 度")
