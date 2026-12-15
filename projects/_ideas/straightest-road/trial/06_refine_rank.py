"""最終の順位: 候補ごとに弦の向きと位置を最適化し、「幅 2W の帯の中を、道 (または線路) が切れ目 G 以下で
通り続ける最長の長さ」を求める。

データ:
  - 02_chain_straight.py の出力 straight_runs_tol50.parquet (候補。許容を広くとって取りこぼしを減らす)
  - OSM 日本の抽出 2026-08-31 の planet_osm_line.parquet (単純化しない元の線)

定義 (この企画での「まっすぐ」):
  地表の大円 (心射図法の直線) を中心に、片側 W m の帯を置く。帯の中で道が切れずに続く (切れ目が G m 以下。
  交差点で線が途切れる程度は許す) 区間の長さを「直線の長さ」とする。道の種類や名前が途中で変わってもよい。
  W=20 m は 2 車線道路の幅と OSM の位置の誤差を足した程度。W=10 m と W=40 m でも出して、順位が変わるかを見る。

方法:
  1. 候補の始点と終点のまわり (各端から 15% の範囲) の、候補区間の端点を経度緯度で取り、
     始点側と終点側の点の組 (最大 12 x 12) と、横に -W/2, 0, +W/2 ずらした弦を試す。
  2. 各弦で、帯で切り抜いた元の線を弦の向きに射影し、切れ目 G 以下で続く最長の区間を取る。
  3. 帯の中の頂点に最小二乗で当てはめた直線 (3 回の繰り返しの各回) も、同じように試す。
  4. 最長のものを、その候補の値とする。

使い方:
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    uv run --no-project --with 'duckdb>=1.5.5' --with pyproj --with shapely --with pandas --with pyarrow python -I 06_refine_rank.py W G TOPN_ROAD TOPN_RAIL
出力: REPO/tmp/.cache/straightest-road/refined_w{W}_g{G}.csv
"""
import pathlib
import sys

import duckdb
import numpy as np
import pandas as pd
import shapely
from pyproj import Transformer
from shapely.geometry import LineString

REPO = pathlib.Path(__file__).resolve().parents[4]
C = REPO / "tmp/.cache/straightest-road"
P = "/sata_hdd_24tb/hf_data/__published/osm-japan-src-2026-08/data/parquet/planet_osm_line.parquet"
W = float(sys.argv[1]) if len(sys.argv) > 1 else 20.0
G = float(sys.argv[2]) if len(sys.argv) > 2 else 60.0
TOPN_ROAD = int(sys.argv[3]) if len(sys.argv) > 3 else 40
TOPN_RAIL = int(sys.argv[4]) if len(sys.argv) > 4 else 25
EXCL = "('footway','path','steps','cycleway','pedestrian','corridor','proposed','construction','elevator','bridleway','platform','services','rest_area','raceway','abandoned','bus_stop','via_ferrata','emergency_bay','planned')"

runs = pd.read_parquet(C / "straight_runs_tol50.parquet")
cand = pd.concat([runs[runs.kind == "road"].head(TOPN_ROAD), runs[runs.kind == "rail"].head(TOPN_RAIL)])
con = duckdb.connect(); con.execute("load spatial")
merc = Transformer.from_crs(4326, 3857, always_xy=True)


def longest_run(lines, a, b, extra):
    """弦 a-b を両側に extra m 延ばし、帯で切った線の射影から、切れ目 G 以下の最長区間を返す。"""
    L0 = np.hypot(*(b - a)); u = (b - a) / L0
    a2, b2 = a - u * extra, b + u * extra
    chord = LineString([a2, b2]); L = chord.length
    band = chord.buffer(W, cap_style="flat")
    iv = []
    for gg in lines:
        if not gg.intersects(band):
            continue
        cl = gg.intersection(band)
        for part in getattr(cl, "geoms", [cl]):
            if part.is_empty or part.geom_type != "LineString":
                continue
            t = (np.array(part.coords) - a2) @ u
            if t.max() - t.min() > 0.5:
                iv.append((max(0, t.min()), min(L, t.max())))
    if not iv:
        return 0, None, None
    iv.sort()
    best = (0, 0, 0); cs, ce = iv[0]
    for s_, e_ in iv[1:] + [(1e18, 1e18)]:
        if s_ - ce > G:
            if ce - cs > best[0]:
                best = (ce - cs, cs, ce)
            cs, ce = s_, e_
        else:
            ce = max(ce, e_)
    Lr, s0, s1 = best
    return Lr, a2 + u * s0, a2 + u * s1


out = []
for _, c in cand.iterrows():
    lon0, lat0 = (c.start_lon + c.end_lon) / 2, (c.start_lat + c.end_lat) / 2
    crs = f"+proj=gnom +lat_0={lat0} +lon_0={lon0} +R=6371008"
    gn = Transformer.from_crs(4326, crs, always_xy=True)
    m2g = Transformer.from_crs(3857, crs, always_xy=True)
    g2l = Transformer.from_crs(crs, 4326, always_xy=True)
    (ax, bx), (ay, by) = gn.transform([c.start_lon, c.end_lon], [c.start_lat, c.end_lat])
    A0, B0 = np.array([ax, ay]), np.array([bx, by])
    L0 = np.hypot(*(B0 - A0)); u = (B0 - A0) / L0; nrm = np.array([-u[1], u[0]])
    (mx0, mx1), (my0, my1) = merc.transform([min(c.start_lon, c.end_lon), max(c.start_lon, c.end_lon)],
                                            [min(c.start_lat, c.end_lat), max(c.start_lat, c.end_lat)])
    pad = 3000
    cond = f"highway is not null and highway not in {EXCL}" if c.kind == "road" else \
        "highway is null and railway in ('rail','narrow_gauge','light_rail')"
    rows = con.execute(f"""
      select ST_AsWKB(way::GEOMETRY) from '{P}'
      where bbox.xmax >= {mx0-pad} and bbox.xmin <= {mx1+pad} and bbox.ymax >= {my0-pad} and bbox.ymin <= {my1+pad} and {cond}
    """).fetchall()
    probe = LineString([A0 - u * 3000, B0 + u * 3000]).buffer(150, cap_style="flat")
    lines, verts = [], []
    for (wkb,) in rows:
        g = shapely.from_wkb(bytes(wkb))
        xs, ys = m2g.transform(*np.array(g.coords).T)
        gg = LineString(np.c_[xs, ys])
        if gg.intersects(probe):
            lines.append(gg)
            verts.append(np.c_[xs, ys])
    V = np.vstack(verts)
    t = (V - A0) @ u; d = (V - A0) @ nrm
    near = np.abs(d) <= 2 * W
    ends_a = V[near & (t >= -0.05 * L0) & (t <= 0.15 * L0)]
    ends_b = V[near & (t >= 0.85 * L0) & (t <= 1.05 * L0)]
    rng = np.random.default_rng(0)
    def pick(X):
        if len(X) == 0:
            return [None]
        return list(X[rng.choice(len(X), size=min(12, len(X)), replace=False)])
    # 最小二乗の直線も試す: 帯 (片側 2W) の中の頂点に直線を当てはめ、当てはめた直線で頂点を選び直す (3 回)。
    pairs_ls = []
    p0, w = A0, u
    for _ in range(3):
        nn = np.array([-w[1], w[0]])
        tt, dd = (V - p0) @ w, (V - p0) @ nn
        sel = V[(np.abs(dd) <= 2 * W) & (tt >= -0.05 * L0) & (tt <= 1.05 * L0)]
        if len(sel) < 10:
            break
        cc = sel.mean(0)
        w2 = np.linalg.svd(sel - cc, full_matrices=False)[2][0]
        w = w2 if w2 @ w > 0 else -w2
        tt = (sel - cc) @ w
        p0 = cc + w * tt.min()
        pairs_ls.append((cc + w * tt.min(), cc + w * tt.max()))
    best = (0, None, None)
    for pa, pb in pairs_ls:
        for sh in (-W / 2, 0, W / 2):
            nn = np.array([-(pb - pa)[1], (pb - pa)[0]]) / np.hypot(*(pb - pa))
            Lr, s, e = longest_run(lines, pa + nn * sh, pb + nn * sh, 2000)
            if Lr > best[0]:
                best = (Lr, s, e)
    for pa in pick(ends_a) + [A0]:
        for pb in pick(ends_b) + [B0]:
            if pa is None or pb is None:
                continue
            for sh in (-W / 2, 0, W / 2):
                Lr, s, e = longest_run(lines, pa + nrm * sh, pb + nrm * sh, 2000)
                if Lr > best[0]:
                    best = (Lr, s, e)
    Lr, s, e = best
    (slon, elon), (slat, elat) = g2l.transform([s[0], e[0]], [s[1], e[1]])
    out.append(dict(kind=c.kind, refined_km=round(Lr / 1000, 2), chain_km=round(c.length_km, 2),
                    start=f"{slat:.5f},{slon:.5f}", end=f"{elat:.5f},{elon:.5f}",
                    highway=c.highway, refs=c.refs, names=c.names))
    print(out[-1], flush=True)
df = pd.DataFrame(out).sort_values(["kind", "refined_km"], ascending=[False, False])
df.to_csv(C / f"refined_w{int(W)}_g{int(G)}.csv", index=False)
pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 50)
print(df.to_string())
