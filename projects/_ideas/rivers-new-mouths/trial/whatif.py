"""もし動かしていなければ: 昔の川筋の上の駅と、昔の川筋の高さを調べる。

昔の川筋は、いま残る細い川 (長瀬川、玉串川、通船川など) の線で代える。昔の川幅そのものではない。
高さは国土地理院の標高タイル dem_png (約 10 m)。川の線に直角な方向へ 40 m おきに測り、中央値をとる。
再現: systemd-run (judge.py と同じ囲い) で lines.py の後に実行。
"""
import json
from math import cos, hypot, radians
import numpy as np
import gsi

L = json.load(open(gsi.CACHE / "lines.json"))
OFF = np.arange(-1000, 1001, 40)


def walk(lines, step=200):
    """線を step m ごとの点と、進む向き (東、北) にする。"""
    for g in lines:
        carry = 0.0
        for a, b in zip(g, g[1:]):
            kx = 111320 * cos(radians(a[1]))
            dx, dy = (b[0] - a[0]) * kx, (b[1] - a[1]) * 110940
            d = hypot(dx, dy)
            while d and carry < d:
                t = carry / d
                yield a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, dx / d, dy / d
                carry += step
            carry -= d


def section(area, names, box):
    lines = [g for n in names for g in L[area]["lines"].get(n, [])]
    pts = [p for p in walk(lines) if box[0] <= p[0] <= box[2] and box[1] <= p[1] <= box[3]]
    h, (x0, y0) = gsi.dem((box[0] - .015, box[1] - .012, box[2] + .015, box[3] + .012))
    rows = []
    for lon, lat, ux, uy in pts:
        r = []
        for o in OFF:
            lo = lon + (-uy * o) / (111320 * cos(radians(lat)))
            la = lat + (ux * o) / 110940
            x, y = gsi.px(lo, la, 14)
            i, j = int(y) - y0, int(x) - x0
            r.append(h[i, j] if 0 <= i < h.shape[0] and 0 <= j < h.shape[1] else np.nan)
        rows.append(r)
    return pts, np.array(rows)


def near(area, names, m):
    pts = [p for n in names for p in walk(L[area]["lines"].get(n, []), 50)]
    got = {}
    for n, lo, la in L[area]["stations"]:
        d = min(hypot((lo - p[0]) * 111320 * cos(radians(la)), (la - p[1]) * 110940) for p in pts)
        if d <= m:
            got[n] = min(round(d), got.get(n, 9999))
    return sorted(got.items(), key=lambda x: x[1])


CASES = [("大和川の昔の本流 長瀬川", "yamato", ["長瀬川"], (135.55, 34.58, 135.64, 34.68)),
         ("大和川の昔の分かれ 玉串川", "yamato", ["玉串川"], (135.59, 34.58, 135.64, 34.68)),
         ("阿賀野川の昔の流れ 通船川", "agano", ["通船川"], (139.06, 37.90, 139.13, 37.95))]
if __name__ == "__main__":
    for name, area, names, box in CASES:
        pts, r = section(area, names, box)
        med = np.nanmedian(r, axis=0)
        c = np.nanmedian(r[:, np.abs(OFF) <= 120], axis=1)
        s = np.nanmedian(r[:, (np.abs(OFF) >= 600)], axis=1)
        d = c - s
        print(name, "点", len(pts), "川筋の高さ中央値 %.2f まわり %.2f 差 %.2f、高い点の割合 %.0f%%" % (
            np.nanmedian(c), np.nanmedian(s), np.nanmedian(d), 100 * np.mean(d[~np.isnan(d)] > 0)))
        print("  断面", [round(float(v), 1) for v in med[::3]])
    for area, names in (("yamato", ["長瀬川", "玉串川"]), ("agano", ["通船川"]), ("ara", ["隅田川"])):
        print(area, names, "300 m 以内の駅", near(area, names, 300))
