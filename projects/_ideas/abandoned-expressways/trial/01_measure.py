"""昔の道筋と今の道筋の、長さ、曲がりの半径、高さを比べる (名神の今須、中央道の談合坂)。

手順 (リポジトリの根から):
  1. OSM の日本の抽出から範囲を切り出す (名は tmp/.cache/abandoned-expressways/ の下)
     osmium extract japan.osm.pbf -b 136.39,35.33,136.47,35.37 -o imasu.osm.pbf
     osmium extract japan.osm.pbf -b 139.02,35.60,139.12,35.65 -o dango.osm.pbf
     osmium export <名>.osm.pbf -f geojsonseq -x print_record_separator=false -o <名>.geojsonl
  2. systemd-run --user --scope -q -p MemoryMax=3G -p MemorySwapMax=0 -p CPUQuota=100% -- python3 01_measure.py

昔の道の中心は、地理院の空中写真 1974〜1978 年 (gazo1) の中央分離帯を手でなぞった画素。
今の道は OSM の上りと下りの中心の平均。高さは地理院の標高タイル (dem5a、無ければ dem10b)。
標高は今の地面なので、昔の道が削られたり埋められたりした所は、昔の路面の高さではない。
"""
import csv
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from tiles import tile, to_px  # noqa: E402

ROOT = Path(__file__).resolve().parents[4]
C = ROOT / "tmp/.cache/abandoned-expressways"
OUT = Path(__file__).parent / "out"

# (中心の経度, 緯度, 1500 画素の幅 m, 画素の列)
TRACE = {
    "imasu": [
        (136.4425, 35.3475, 2100, [(0, 872), (100, 890), (200, 913), (300, 938), (400, 963)]),
        (136.4437, 35.3437, 900, [(0, 607), (100, 637), (200, 667), (300, 702), (400, 737), (450, 753), (500, 765), (550, 771), (600, 772), (650, 768), (700, 757), (750, 741), (800, 718), (850, 686), (900, 646), (940, 603), (970, 560), (995, 510), (1010, 460), (1018, 420), (1023, 370), (1025, 320), (1022, 270), (1014, 220)]),
        (136.4465, 35.3500, 900, [(572, 1310), (558, 1230), (545, 1170), (538, 1110), (537, 1060), (540, 1010), (550, 960), (568, 915), (595, 870), (630, 820), (670, 770), (720, 705), (765, 640), (800, 590), (830, 530), (850, 470), (866, 400), (880, 330), (893, 260), (908, 190), (925, 120), (950, 60)]),
        (136.4425, 35.3475, 2100, [(1120, 210), (1150, 180), (1190, 153), (1240, 137), (1290, 130), (1350, 126), (1400, 126), (1500, 130)]),
    ],
    "dango": [
        (139.0738, 35.6326, 900, [(0, 743), (100, 750), (200, 747), (300, 725), (400, 687), (500, 657), (600, 630), (700, 614), (800, 610), (900, 622), (1000, 650), (1100, 680), (1200, 703), (1300, 715), (1400, 713)]),
        (139.0832, 35.6326, 900, [(100, 692), (200, 690), (300, 700), (400, 722), (500, 755), (600, 790), (700, 822), (800, 842), (900, 850), (1000, 845), (1100, 830), (1200, 805), (1300, 768), (1400, 730), (1500, 685)]),
    ],
}


def local(lon, lat, o):
    return np.array([(lon - o[0]) * 111320 * math.cos(math.radians(o[1])), (lat - o[1]) * 110950])


def smooth(p, step=10, s=2.0):
    from scipy.interpolate import splev, splprep
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    keep = np.r_[True, np.diff(d) > 1]
    p, d = p[keep], d[keep]
    tck, _ = splprep(p.T, u=d, s=len(p) * s ** 2, k=3)
    u = np.arange(0, d[-1], step)
    return np.array(splev(u, tck)).T


def radius(p, step=10, win=200):
    """道の向きが、前後 win m の間にどれだけ変わるか (最小二乗の傾き) から半径を出す。
    円の当てはめは、S 字の変わり目で小さい半径を返したので使わない。"""
    h = int(win / step / 2)
    d = np.gradient(p, axis=0)
    ang = np.unwrap(np.arctan2(d[:, 1], d[:, 0]))
    m = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    out = np.full(len(p), np.nan)
    for i in range(h, len(p) - h):
        k = np.polyfit(m[i - h:i + h + 1], ang[i - h:i + h + 1], 1)[0]
        out[i] = min(1 / max(abs(k), 1e-9), 99999)
    return out


def dem(lon, lat):
    for lay, z in (("dem5a_png", 15), ("dem5b_png", 15), ("dem_png", 14)):
        px, py = to_px(lon, lat, z)
        t = tile(lay, z, int(px // 256), int(py // 256))
        if t is None:
            continue
        r, g, b = t.convert("RGB").getpixel((int(px % 256), int(py % 256)))
        v = r * 65536 + g * 256 + b
        if v != 8388608:
            return (v - 16777216 if v > 8388608 else v) / 100
    return float("nan")


def motorway(name, o):
    ways = []
    for line in open(C / f"{name}.geojsonl"):
        f = json.loads(line)
        if f["geometry"]["type"] == "LineString" and f["properties"].get("highway") == "motorway":
            q = np.array([local(*c, o) for c in f["geometry"]["coordinates"]])
            q2 = np.vstack([a + (b - a) * t for a, b in zip(q, q[1:]) for t in np.linspace(0, 1, max(2, int(np.hypot(*(b - a)) / 5)))])
            tun = f["properties"].get("tunnel") == "yes"
            ways.append((q2, q[-1][0] > q[0][0], tun))
    return ways


def main():
    import tiles
    tiles.EXT.update(dem5a_png="png", dem5b_png="png", dem_png="png")
    res = {}
    for name, parts in TRACE.items():
        o = parts[-1][:2]
        old = []
        for lon, lat, w, px in parts:
            k = w / 1500
            old += [local(lon, lat, o) + np.array([(x - 750) * k, (750 - y) * k]) for x, y in px]
        old = smooth(np.array(old))
        ways = motorway(name, o)
        # 今の道: 東向きと西向きの点の雲を、x の順に平均する
        east = np.vstack([w for w, e, _ in ways if e])
        west = np.vstack([w for w, e, _ in ways if not e])
        tun = np.vstack([w for w, _, t in ways if t]) if any(t for *_, t in ways) else np.empty((0, 2))
        east = east[(east[:, 0] > old[0][0] - 50) & (east[:, 0] < old[-1][0] + 50)]
        east = east[np.argsort(east[:, 0])]
        mid = []
        for q in east[::4]:
            d = np.hypot(*(west - q).T)
            j = d.argmin()
            if d[j] < 60:
                mid.append((q + west[j]) / 2)
        mid = np.array(mid)
        mid = mid[np.r_[True, np.hypot(*np.diff(mid, axis=0).T) > 5]]
        new = smooth(mid, s=1.0)
        # 離れ始めと戻り: 昔の中心が今の中心から 15 m より離れる最初と最後
        dist = np.array([np.hypot(*(new - q).T).min() for q in old])
        far = np.where(dist > 15)[0]
        # いちばん長く続く区間を採る
        runs = np.split(far, np.where(np.diff(far) > 3)[0] + 1)
        run = max(runs, key=len)
        a, b = run[0], run[-1]
        na, nb = np.hypot(*(new - old[a]).T).argmin(), np.hypot(*(new - old[b]).T).argmin()
        n0, n1 = sorted((na, nb))
        ro, rn = radius(old), radius(new)
        k = 111320 * math.cos(math.radians(o[1]))
        ll = lambda p: (p[0] / k + o[0], p[1] / 110950 + o[1])
        zo = np.array([dem(*ll(p)) for p in old])
        zn = np.array([dem(*ll(p)) for p in new])
        tn = np.array([len(tun) > 0 and np.hypot(*(tun - p).T).min() < 25 for p in new])
        # トンネルの中は坑口の間を直線で結ぶ
        i = np.arange(len(new))
        zn2 = zn.copy()
        if tn.any():
            zn2[tn] = np.interp(i[tn], i[~tn], zn[~tn])
        res[name] = dict(old=old, new=new, a=a, b=b, n0=n0, n1=n1, ro=ro, rn=rn, zo=zo, zn=zn2, tun=tn, o=o, dist=dist)
        turn = lambda p: np.degrees(np.abs(np.diff(np.unwrap(np.arctan2(*np.diff(p, axis=0).T[::-1])))).sum())
        print(name)
        print("  離れた区間 昔 %d m、今 %d m、いちばん離れた所 %.0f m" % ((b - a) * 10, (n1 - n0) * 10, dist[a:b].max()))
        for lab, s, e in (("昔", a, b), ("今", n0, n1)):
            for win in (100, 150, 200, 300):
                rr = radius(old if lab == "昔" else new, win=win)[s:e + 1]
                print("  %s 半径の最小 (窓 %d m) %.0f m" % (lab, win, np.nanmin(rr)))
        print("  曲がりの合計 昔 %.0f 度、今 %.0f 度" % (turn(old[a:b + 1]), turn(new[n0:n1 + 1])))
        print("  端の高さ 昔 %.1f → %.1f、今 %.1f → %.1f" % (zo[a], zo[b], zn2[n0], zn2[n1]))
        for lab, z, s, e in (("昔", zo, a, b), ("今", zn2, n0, n1)):
            zz = z[s:e + 1]
            g = [abs(zz[i + 30] - zz[i]) / 3 for i in range(len(zz) - 30)]
            print("  %s 300 m ごとの坂 中央 %.1f%%、最大 %.1f%%、全体 %.1f%%、標高 %.0f〜%.0f" % (lab, np.nanmedian(g), np.nanmax(g), abs(zz[-1] - zz[0]) / (len(zz) * 10) * 100, np.nanmin(zz), np.nanmax(zz)))
        with open(C / f"{name}_profile.csv", "w") as f:
            w = csv.writer(f)
            w.writerow(["line", "m", "lon", "lat", "radius_m", "dem_m", "tunnel"])
            for i, p in enumerate(old):
                w.writerow(["old", i * 10, *("%.6f" % v for v in ll(p)), "%.0f" % ro[i], zo[i], 0])
            for i, p in enumerate(new):
                w.writerow(["new", i * 10, *("%.6f" % v for v in ll(p)), "%.0f" % rn[i], round(zn2[i], 2), int(tn[i])])
    return res


if __name__ == "__main__":
    main()
