"""The Joetsu Line between Minakami and Echigo-Nakazato: the old line with two loops, and the new line.

データ: shinkansen-sekigahara/trial/01_extract_rail.py の joetsu_lines.parquet (OSM 2026-08-31)、
      国土地理院 標高タイル DEM10B (z14)
方法:
  1. 上越線の線を、水上駅と越後中里駅の間で 1 本にする。古い線 (1931 年、いまの上り線) は、名前が「新」で始まる
     トンネル (新清水、新松川) を除いて探す。新しい線 (1967 年、いまの下り線) は、清水トンネルと松川、湯檜曽の
     古いトンネルを除いて探す。
  2. 20 m ごとに地表の標高を取る。トンネルと橋の中の線路の高さは分からないので、前後の地上の点から
     まっすぐ補間する (線路は急に上下しないとみなす)。100 m の移動平均でならす。
  3. 線が自分自身と交わる所 (ループ) を探し、上の線と下の線の高さの差、1 周の長さを出す。
  4. ループが無かったら: ループの入口と出口をまっすぐ結んだ距離と高さの差から、要る勾配を出す。
注意: 長いトンネルの中の高さは補間なので、清水トンネルの中の頂上 (公称は標高約 677 m) は出ない。
出力: 標準出力と REPO/tmp/.cache/route-terrain/joetsu_loops.json
使い方: systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
        uv run --no-project --with 'duckdb>=1.5.5' --with numpy --with pillow --with shapely python -I 02_loops.py
"""
import json
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from terrain import REPO, Dem, dist, one_track, resample  # noqa: E402

CACHE = REPO / "tmp/.cache/route-terrain"
SRC = CACHE / "joetsu_lines.parquet"
MINAKAMI, NAKAZATO = (138.9699, 36.7786), (138.8470, 36.9014)
NEW_ONLY = "tags like '%\"tunnel:name\": \"新%'"
OLD_ONLY = ("tags like '%\"tunnel:name\": \"清水トンネル%' or tags like '%\"tunnel:name\": \"松川トンネル%' "
            "or tags like '%湯桧曽トンネル%'")


def ways(exclude):
    import duckdb
    from shapely import wkb
    rows = duckdb.connect().execute(
        f"select geom, tunnel, bridge, tags from '{SRC}' where name = '上越線' and not ({exclude})").fetchall()
    out = []
    for g, t, b, tags in rows:
        name = json.loads(tags).get("tunnel:name") if tags else None
        out.append((list(wkb.loads(bytes(g)).coords),
                    {"tunnel": t not in (None, "no"), "bridge": b not in (None, "no"), "name": name}))
    return out


def track_height(pts, dem):
    s = np.array([p[0] for p in pts])
    ground = np.array([dem.sample(p[1], p[2]) for p in pts])
    covered = np.array([p[3]["tunnel"] or p[3]["bridge"] for p in pts])
    z = np.interp(s, s[~covered], ground[~covered])
    k = 5
    return np.convolve(np.pad(z, k // 2, mode="edge"), np.ones(k) / k, mode="valid"), covered


def crossings(pts):
    """Self-intersections of the track: (index of the first pass, index of the second pass)."""
    from shapely.geometry import LineString
    from shapely.strtree import STRtree
    segs = [LineString([pts[i][1:3], pts[i + 1][1:3]]) for i in range(len(pts) - 1)]
    tree, found = STRtree(segs), []
    for i, seg in enumerate(segs):
        for j in tree.query(seg):
            if j > i + 10 and seg.crosses(segs[j]):
                found.append((i, int(j)))
    return found


dem = Dem(14)
out = {"straight_km": dist(MINAKAMI, NAKAZATO) / 1000}
print(f"水上駅と越後中里駅の直線 {out['straight_km']:.1f} km")
for label, exclude in (("古い線 (1931 年、ループあり)", NEW_ONLY), ("新しい線 (1967 年)", OLD_ONLY)):
    pts, length = resample(one_track(ways(exclude), MINAKAMI, NAKAZATO), step=20.0)
    z, covered = track_height(pts, dem)
    tunnel = np.array([p[3]["tunnel"] for p in pts])
    names = sorted({p[3]["name"] for p in pts if p[3]["name"]})
    grade = (z[50:] - z[:-50]) / 1000 * 1000  # per mille over 1 km
    print(f"{label}: {length / 1000:.2f} km、トンネル {tunnel.sum() * 0.02:.2f} km ({'、'.join(names)})")
    print(f"  水上 {z[0]:.0f} m、越後中里 {z[-1]:.0f} m、地上の最高点 {np.max(z[~covered]):.0f} m、1 km の窓の最大勾配 上り {grade.max():.1f}‰ 下り {grade.min():.1f}‰")
    rec = {"km": length / 1000, "tunnel_km": float(tunnel.sum() * 0.02), "loops": [],
           "profile": [[round(p[0] / 1000, 2), round(float(v), 1), bool(t), p[1], p[2]] for p, v, t in zip(pts[::5], z[::5], tunnel[::5])]}
    for i, j in crossings(pts):
        lap = (pts[j][0] - pts[i][0]) / 1000
        chord_in = max(i - 25, 0)   # 500 m before the first pass
        chord_out = min(j + 25, len(pts) - 1)
        direct = dist(pts[chord_in][1:3], pts[chord_out][1:3])
        rise = z[chord_out] - z[chord_in]
        along = pts[chord_out][0] - pts[chord_in][0]
        print(f"  ループ: {pts[i][2]:.4f}N {pts[i][1]:.4f}E で線が交わる。1 周 {lap:.2f} km、上の線 {max(z[i], z[j]):.0f} m、下の線 {min(z[i], z[j]):.0f} m、差 {abs(z[j] - z[i]):.0f} m")
        print(f"    前後 500 m を含めて: 線路 {along / 1000:.2f} km で {rise:+.0f} m ({rise / along * 1000:+.1f}‰)。まっすぐ結ぶと {direct / 1000:.2f} km で {rise / direct * 1000:+.1f}‰")
        rec["loops"].append({"lonlat": pts[i][1:3], "lap_km": lap, "upper_m": float(max(z[i], z[j])), "lower_m": float(min(z[i], z[j])),
                             "track_km": along / 1000, "rise_m": float(rise), "direct_km": direct / 1000})
    out[label] = rec
(CACHE / "joetsu_loops.json").write_text(json.dumps(out, ensure_ascii=False))
