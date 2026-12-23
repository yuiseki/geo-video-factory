"""既知の直線 (国道 12 号の美唄〜滝川、室蘭本線の白老〜沼ノ端) が、OSM でどれだけまっすぐかを測る。

データ: OSM 日本の抽出 2026-08-31 の planet_osm_line.parquet (単純化しない元の頂点)

方法:
  1. 対象の way を bbox と ref (道路) または name (鉄道) で選び、頂点を経度緯度に戻す。
  2. 対象の中心の心射図法 (大円が直線になる) に投影し、主軸に沿って並べる。
  3. 指定した 2 点 (始点と終点) を結ぶ弦からの横ずれ (m) を、主軸に沿って 500 m ごとに最大値で出す。
     片側 2 車線で上下線が別の way のときは、上下線の中間ではなく各線の頂点をそのまま測る。
  4. 横ずれが TOL 以内に収まる最長の連続区間も、全頂点から求める。

使い方:
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    uv run --no-project --with 'duckdb>=1.5.5' --with pyproj --with numpy python -I 03_profile_known.py
出力: 標準出力と REPO/tmp/.cache/straightest-road/profile_<name>.csv
"""
import pathlib
import duckdb
import numpy as np
from pyproj import Transformer

REPO = pathlib.Path(__file__).resolve().parents[6]
C = REPO / "tmp/.cache/straightest-road"
P = "/sata_hdd_24tb/hf_data/__published/osm-japan-src-2026-08/data/parquet/planet_osm_line.parquet"

TARGETS = {
    # 名前: (条件の SQL, lon_min, lat_min, lon_max, lat_max)
    "r12_bibai_takikawa": ("highway in ('trunk','trunk_link') and ref='12'", 141.75, 43.25, 141.95, 43.60),
    "muroran_shiraoi_numanohata": ("railway='rail' and name like '%室蘭本線%' and coalesce(json_extract_string(tags,'$.service'),'')=''", 141.30, 42.50, 141.75, 42.70),
}

con = duckdb.connect(); con.execute("load spatial")
merc = Transformer.from_crs(4326, 3857, always_xy=True)
to_ll = Transformer.from_crs(3857, 4326, always_xy=True)
for name, (cond, x0, y0, x1, y1) in TARGETS.items():
    (mx0, mx1), (my0, my1) = merc.transform([x0, x1], [y0, y1])
    rows = con.execute(f"""
      select osm_id, ST_AsWKB(way::GEOMETRY) from '{P}'
      where bbox.xmax >= {mx0} and bbox.xmin <= {mx1} and bbox.ymax >= {my0} and bbox.ymin <= {my1} and {cond}
    """).fetchall()
    import shapely
    pts = []
    for oid, wkb in rows:
        g = shapely.from_wkb(bytes(wkb))
        for x, y in g.coords:
            pts.append((x, y, oid))
    a = np.array([(x, y) for x, y, _ in pts])
    ok = (a[:, 0] >= mx0) & (a[:, 0] <= mx1) & (a[:, 1] >= my0) & (a[:, 1] <= my1)
    a = a[ok]
    lon, lat = to_ll.transform(a[:, 0], a[:, 1])
    lon0, lat0 = float(np.mean(lon)), float(np.mean(lat))
    gn = Transformer.from_crs(4326, f"+proj=gnom +lat_0={lat0} +lon_0={lon0} +R=6371008", always_xy=True)
    X, Y = gn.transform(lon, lat)
    Q = np.c_[X, Y]
    c0 = Q.mean(0)
    u = np.linalg.svd(Q - c0, full_matrices=False)[2][0]
    t = (Q - c0) @ u
    o = np.argsort(t); Q, t, lon, lat = Q[o], t[o], np.asarray(lon)[o], np.asarray(lat)[o]
    print(f"== {name}: ways {len(rows)}, vertices {len(Q)}, span {(t[-1]-t[0])/1000:.1f} km")
    # 最長の、TOL 以内の連続区間 (しゃくとり。弦は区間の最初と最後の頂点)
    for TOL in [5, 10, 20, 50, 100]:
        best = (0, 0, 0); l = 0
        for r in range(len(Q)):
            while l < r:
                v = Q[r] - Q[l]; L = np.hypot(*v); w = v / L
                R = Q[l:r + 1] - Q[l]
                dev = np.abs(R[:, 0] * w[1] - R[:, 1] * w[0]).max()
                if dev <= TOL:
                    break
                l += 1
            if t[r] - t[l] > best[0]:
                best = (t[r] - t[l], l, r)
        L, l, r = best
        print(f"  tol {TOL:>3} m: {L/1000:6.2f} km  from ({lat[l]:.5f},{lon[l]:.5f}) to ({lat[r]:.5f},{lon[r]:.5f})")
        if TOL == 20:
            keep = (l, r)
    # 横ずれの断面 (tol 100 の最長区間の弦に対して)
    l, r = best[1], best[2]
    v = Q[r] - Q[l]; w = v / np.hypot(*v)
    R = Q - Q[l]
    dev = R[:, 0] * w[1] - R[:, 1] * w[0]
    along = R @ w
    with open(C / f"profile_{name}.csv", "w") as f:
        f.write("along_m,dev_m,lat,lon\n")
        for i in range(len(Q)):
            f.write(f"{along[i]:.1f},{dev[i]:.2f},{lat[i]:.6f},{lon[i]:.6f}\n")
    bins = np.floor(along / 1000).astype(int)
    sel = (along >= 0) & (along <= np.hypot(*v))
    prof = {}
    for b, d in zip(bins[sel], dev[sel]):
        prof.setdefault(b, []).append(d)
    print("  km: 横ずれの範囲 (m), tol100 区間の弦に対して")
    print("  " + " ".join(f"{b}:{min(d):.0f}/{max(d):.0f}" for b, d in sorted(prof.items())))
