"""Yamanote line: elevation around the loop and the ground on both sides, 20 m by 20 m.

データ: 01_extract_rail.py の yamanote_{lines,stations}.parquet (OSM 2026-08-31)、
      国土地理院 標高タイル DEM5A (dem5a_png、z15。航空レーザ測量、5 m メッシュ)。欠けは DEM10B (dem_png、z14) で埋める。
方法:
  1. name = '山手線' の線を駅から駅へ最短でつなぎ、大崎から渋谷、新宿への向きに 1 周の線にする。
     比べる線として、京浜東北線 (赤羽〜大森) と中央線の緩行の線 (神田〜新宿の御茶ノ水、四ツ谷経由) も同じにする。
     上りと下りは別の線で、名前の無い数十 m の切れ目もあるので、端どうしを 150 m 以内でつなぐ。並んだ上りと下りも 15 m 以内なら渡れるようにする。
  2. 20 m ごとに、線路の真下の地面の高さ (線の左右 10 m の中央値) を取る。
  3. 線路に直角の向きに、左右それぞれ 300 m までの地面の高さを 10 m おきに取る。
注意: DEM5A は建物と高架橋を取り除いた地面の高さ。盛り土と切り通しは残る。高架橋と橋では、線路の高さでなく下の地面の高さが出る。
      建物の下の地面は、まわりから補間した値である。
出力: REPO/tmp/.cache/route-terrain/yamanote_sections.npz (線ごとの配列) と yamanote_profile.json (駅ごとの値)
使い方: systemd-run --user --scope -q -p MemoryMax=6G -p MemorySwapMax=0 -p CPUQuota=200% -- \
        uv run --no-project --with 'duckdb>=1.5.5' --with numpy --with pillow --with shapely --with scipy python -I 02_profile.py
"""
import json
import math
import pathlib
import sys

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from terrain import REPO, Dem, dist, load_ways, one_track, resample  # noqa: E402

CACHE = REPO / "tmp/.cache/route-terrain"
STEP, REACH = 20.0, 300
LOOP = "大崎 五反田 目黒 恵比寿 渋谷 原宿 代々木 新宿 新大久保 高田馬場 目白 池袋 大塚 巣鴨 駒込 田端 西日暮里 日暮里 鶯谷 上野 御徒町 秋葉原 神田 東京 有楽町 新橋 浜松町 田町 高輪ゲートウェイ 品川 大崎".split()
KEIHIN = "赤羽 東十条 王子 上中里 田端 西日暮里 日暮里 鶯谷 上野 御徒町 秋葉原 神田 東京 有楽町 新橋 浜松町 田町 高輪ゲートウェイ 品川 大井町 大森".split()
CHUO = "御茶ノ水 水道橋 飯田橋 市ケ谷 四ツ谷 信濃町 千駄ケ谷 代々木 新宿".split()
fine, coarse = Dem(15, "dem5a_png"), Dem(14)
filled = [0, 0]


def ground(lon, lat):
    v = fine.sample(lon, lat)
    filled[1] += 1
    if np.isnan(v):
        filled[0] += 1
        v = coarse.sample(lon, lat)
    return v


def stations():
    import duckdb
    from shapely import wkb
    rows = duckdb.connect().execute(f"select name, operator, geom from '{CACHE}/yamanote_stations.parquet' where name is not null").fetchall()
    out = {}
    for name, op, g in rows:
        p = wkb.loads(bytes(g))
        out.setdefault(name.removesuffix("駅"), []).append((p.x, p.y, op or ""))
    return out


def bridge_gaps(ways, reach=150.0):
    """Add short links from way ends to the nearest vertex of another connected piece.

    The two directions are separate pieces, and the name is missing on a few metres at Shinjuku and Akihabara.
    """
    parent = {}

    def find(a):
        while parent.setdefault(a, a) != a:
            a = parent[a]
        return a

    keys = [[(round(x, 7), round(y, 7)) for x, y in c] for c, _ in ways]
    for k in keys:
        for a, b in zip(k, k[1:]):
            parent[find(a)] = find(b)
    verts = sorted({v for k in keys for v in k})
    root = {v: find(v) for v in verts}
    xy = np.array(verts) * [90400, 110940]
    ids = np.array([hash(root[v]) for v in verts])
    pairs = cKDTree(xy).query_pairs(15.0)  # lets the path change between the parallel tracks
    extra = [([verts[a], verts[b]], {"tunnel": False, "bridge": False}) for a, b in pairs]
    for k in keys:
        for e in (k[0], k[-1]):
            d = np.hypot(*(xy - np.array(e) * [90400, 110940]).T)
            near = np.flatnonzero((d < reach) & (ids != hash(root[e])))
            for piece in set(ids[near]):  # one link to each other piece
                j = min(near[ids[near] == piece], key=lambda i: d[i])
                extra.append(([e, verts[j]], {"tunnel": False, "bridge": False}))
    return ways + extra


def build(ways, names, st):
    """Chain the stations; returns the points every STEP metres and the metre mark of each station."""
    verts = [v for coords, _ in ways for v in coords]
    where = {}
    for n in dict.fromkeys(names):  # the station point nearest to this line's own track
        cand = st[n]
        where[n] = min(((min(dist(v, c[:2]) for v in verts), c[:2]) for c in cand))[1]
    track, marks = [], []
    for a, b in zip(names, names[1:]):
        # start where the last piece ended, so that the pieces stay on one track
        start = track[-1][:2] if track else where[a]
        piece = one_track(ways, start, where[b])
        marks.append(sum(dist(p[:2], q[:2]) for p, q in zip(track, track[1:])))
        track += piece[1:] if track else piece
    pts, length = resample(track, STEP)
    marks.append(length)
    return pts, length, marks


def sections(pts):
    lon = np.array([p[1] for p in pts]); lat = np.array([p[2] for p in pts])
    kx, ky = 111320 * math.cos(math.radians(35.7)), 110940
    x, y = lon * kx, lat * ky
    k = 3  # tangent over +-60 m
    i = np.arange(len(x)); a, b = np.maximum(i - k, 0), np.minimum(i + k, len(x) - 1)
    tx, ty = x[b] - x[a], y[b] - y[a]
    n = np.hypot(tx, ty); tx, ty = tx / n, ty / n
    off = np.arange(-REACH, REACH + 1, 10)  # minus: left of travel, plus: right
    z = np.array([[ground((x[j] + o * ty[j]) / kx, (y[j] - o * tx[j]) / ky) for o in off] for j in i])
    return off, z, np.nanmedian(z[:, np.abs(off) <= 10], axis=1), lon, lat


def main():
    st, src, save, report = stations(), CACHE / "yamanote_lines.parquet", {}, {}
    lines = {"yamanote": ("name = '山手線'", LOOP),
             "keihin": ("name in ('京浜東北線', 'JR京浜東北線')", KEIHIN),
             "chuo": ("name in ('中央緩行線')", CHUO)}
    for key, (where, names) in lines.items():
        try:
            pts, length, marks = build(bridge_gaps(load_ways(src, where)), names, st)
        except SystemExit as e:
            print(key, e); continue
        off, z, bed, lon, lat = sections(pts)
        flag = np.array([[p[3]["tunnel"], p[3]["bridge"]] for p in pts])
        save |= {f"{key}_{k}": v for k, v in dict(off=off, z=z, bed=bed, lon=lon, lat=lat, flag=flag, marks=np.array(marks)).items()}
        print(f"\n{key}: {length / 1000:.2f} km、点 {len(pts)}、トンネル {flag[:, 0].mean():.1%}、橋と高架 {flag[:, 1].mean():.1%}")
        print(f"  地面のいちばん高い所 {np.nanmax(bed):.1f} m ({np.nanargmax(bed) * STEP / 1000:.2f} km)、低い所 {np.nanmin(bed):.1f} m ({np.nanargmin(bed) * STEP / 1000:.2f} km)")
        rows = []
        for n, m in zip(names, marks):
            j = min(int(m / STEP), len(bed) - 1)
            near = lambda lo, hi: float(np.nanmedian(z[j, (off >= lo) & (off <= hi)]))  # noqa: E731
            rows.append((n, round(m / 1000, 2), round(float(np.nanmedian(bed[max(j - 2, 0):j + 3])), 1), round(near(-300, -100), 1), round(near(100, 300), 1)))
            print("  %s %.2f km 地面 %.1f 左 %.1f 右 %.1f" % rows[-1])
        report[key] = {"km": length / 1000, "stations": rows}
    print(f"DEM5A の欠けを DEM10B で埋めた割合 {filled[0] / filled[1]:.2%}")
    np.savez_compressed(CACHE / "yamanote_sections.npz", **save)
    (CACHE / "yamanote_profile.json").write_text(json.dumps(report, ensure_ascii=False))


if __name__ == "__main__":
    main()
