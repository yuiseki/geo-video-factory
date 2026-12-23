"""全国の「長くまっすぐで、両側に人が住む道」を OSM から拾い、向き (方位) を求める。

データ:
  straightest-road の中間データ (OSM 日本 2026-08-31 から作った、まっすぐな区間と、隣り合う区間の対)
    REPO/tmp/.cache/straightest-road/segments.parquet
    REPO/tmp/.cache/straightest-road/pairs_g400_a1.5_o30.parquet
  (作り方は projects/2026/12/23/straightest-road/trial/01_extract_segments.py と 02_chain_straight.py)
  国勢調査 2020 の 500 m マスの人口 (estat-census-mesh-500m-2020 の T001101)

方法:
  1. 区間のうち、街の道 (trunk, primary, secondary, tertiary, unclassified, residential, living_street) だけで
     対のグラフを作り、連結成分ごとに straightest-road の 02 と同じやり方 (心射図法で、直線から片側 TOL_M 以内の
     区間を切れ目 GAP_M 以下で集め、弦を引き直す) で、いちばん長い直線を 1 本取る。下限は 1 km。
  2. 弦の向きを、弦の中点での大円の方位 (真北から時計回り、0 から 180 度に畳んだ軸) で求める。
  3. 弦の上を 250 m おきに取り、500 m マスの人口の平均を「沿道の人口」とする (両側に建物が並ぶかの代わり)。
  4. 上下線が別の線の道 (中央分離帯のある道) は 2 本に出るので、中点が 80 m 以内、向きの差 1 度以内の重複は長い方を残す。

使い方:
  systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% -- \
    uv run --no-project --with 'duckdb>=1.5.5' --with scipy --with pyproj --with pandas --with pyarrow python -I 01_straight_streets.py
出力: REPO/tmp/.cache/street-sunrise-day/streets.parquet と trial/out/streets_top.csv
"""
import math
import pathlib
from collections import Counter

import duckdb
import numpy as np
import pandas as pd
from pyproj import Geod, Transformer
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[3]
SR = REPO / "tmp/.cache/straightest-road"
OUT = REPO / "tmp/.cache/street-sunrise-day"
OUT.mkdir(parents=True, exist_ok=True)
(HERE / "out").mkdir(exist_ok=True)
MESH = "/sata_hdd_24tb/hf_data/__published/estat-census-mesh-500m-2020/data/parquet/T001101.parquet"
TOL_M, GAP_M, MIN_M, MAX_SEEDS = 20.0, 150.0, 1000.0, 30
CLASSES = ("trunk", "primary", "secondary", "tertiary", "unclassified", "residential", "living_street")

con = duckdb.connect()
con.execute("set memory_limit='4GB'; set threads=4; set preserve_insertion_order=false")
con.execute(f"set temp_directory='{OUT}/duck_tmp'")
con.execute(f"create table s as select row_number() over () - 1 as sid, * from '{SR}/segments.parquet'")
keep = con.execute(f"select sid from s where kind='road' and highway in {CLASSES}").fetchnumpy()["sid"]
n = con.execute("select count(*) from s").fetchall()[0][0]
mask = np.zeros(n, bool); mask[keep] = True
pr = con.execute(f"select si, sj from '{SR}/pairs_g400_a1.5_o30.parquet'").fetchnumpy()
ok = mask[pr["si"]] & mask[pr["sj"]]
i, j = pr["si"][ok], pr["sj"][ok]
g = coo_matrix((np.ones(len(i)), (i, j)), shape=(n, n))
_, lab = connected_components(g, directed=False)
lab = np.where(mask, lab, -1)
con.register("lab", pd.DataFrame({"sid": np.arange(n), "comp": lab}))
s = con.execute(f"""
select s.*, lab.comp from s join lab using (sid)
where comp >= 0 and comp in (select comp from s join lab using (sid) where comp >= 0 group by comp having sum(len_m) >= {MIN_M})
order by comp
""").df()
print("segments", len(keep), "candidate comps", s.comp.nunique(), flush=True)

to_ll = Transformer.from_crs(3857, 4326, always_xy=True)
geod = Geod(ellps="GRS80")
rows = []
for comp, d in s.groupby("comp"):
    lon1, lat1 = to_ll.transform(d.x1.values, d.y1.values)
    lon2, lat2 = to_ll.transform(d.x2.values, d.y2.values)
    lon0, lat0 = float(np.mean(np.r_[lon1, lon2])), float(np.mean(np.r_[lat1, lat2]))
    proj = f"+proj=gnom +lat_0={lat0} +lon_0={lon0} +R=6371008"
    gn = Transformer.from_crs(4326, proj, always_xy=True)
    A = np.c_[gn.transform(lon1, lat1)]; B = np.c_[gn.transform(lon2, lat2)]
    seglen = np.hypot(*(B - A).T)
    best = None
    for si in np.argsort(-seglen)[:MAX_SEEDS]:
        p0, w = A[si], (B[si] - A[si]) / seglen[si]
        mem = None
        for _ in range(4):
            nrm = np.array([-w[1], w[0]])
            okk = (np.abs((A - p0) @ nrm) <= TOL_M) & (np.abs((B - p0) @ nrm) <= TOL_M)
            idx = np.where(okk)[0]
            if len(idx) == 0:
                break
            ta, tb = (A[idx] - p0) @ w, (B[idx] - p0) @ w
            lo, hi = np.minimum(ta, tb), np.maximum(ta, tb)
            o = np.argsort(lo); lo, hi, idx = lo[o], hi[o], idx[o]
            runs, cs, ce, members = [], lo[0], hi[0], [idx[0]]
            for a_, b_, k_ in zip(lo[1:], hi[1:], idx[1:]):
                if a_ - ce > GAP_M:
                    runs.append((cs, ce, members)); cs, ce, members = a_, b_, [k_]
                else:
                    ce = max(ce, b_); members.append(k_)
            runs.append((cs, ce, members))
            tm = ((A[si] + B[si]) / 2 - p0) @ w
            run = min(runs, key=lambda r_: 0 if r_[0] <= tm <= r_[1] else min(abs(tm - r_[0]), abs(tm - r_[1])))
            mem = np.array(run[2])
            pts = np.r_[A[mem], B[mem]]
            t = (pts - p0) @ w
            e0, e1 = pts[np.argmin(t)], pts[np.argmax(t)]
            v = e1 - e0
            if np.hypot(*v) == 0:
                mem = None
                break
            p0, w = e0, v / np.hypot(*v)
        if mem is None:
            continue
        nrm = np.array([-w[1], w[0]])
        dev = np.abs((pts - p0) @ nrm).max()
        L = np.hypot(*(e1 - e0))
        if dev <= TOL_M * 1.5 and (best is None or L > best[0]):
            best = (L, mem, e0, e1, dev)
    if best is None or best[0] < MIN_M:
        continue
    L, mem, e0, e1, dev = best
    sel = d.iloc[mem]
    inv = Transformer.from_crs(proj, 4326, always_xy=True)
    (slon, elon), (slat, elat) = inv.transform([e0[0], e1[0]], [e0[1], e1[1]])
    mlon, mlat = inv.transform((e0[0] + e1[0]) / 2, (e0[1] + e1[1]) / 2)
    # 中点での大円の方位: 中点から両端への方位の平均 (逆向きを 180 度で畳む)
    fa, _, _ = geod.inv(mlon, mlat, elon, elat)
    fb, _, _ = geod.inv(mlon, mlat, slon, slat)
    v1 = np.exp(2j * np.radians(fa)) + np.exp(2j * np.radians(fb))
    axis = (np.degrees(np.angle(v1)) / 2) % 180
    rows.append(dict(
        comp=comp, length_km=L / 1000, max_dev_m=dev, n_seg=len(sel),
        start_lon=slon, start_lat=slat, end_lon=elon, end_lat=elat, mid_lon=mlon, mid_lat=mlat, axis_deg=axis,
        highway=";".join(f"{a}:{round(b/1000,1)}" for a, b in sel.groupby("highway").len_m.sum().sort_values(ascending=False).items()),
        refs=";".join(sorted(set(sel.ref.dropna()))[:6]),
        names=";".join([x for x, _ in Counter(sel.name.dropna()).most_common(4)]),
    ))
st = pd.DataFrame(rows)
print("runs >= 1 km", len(st), flush=True)


def mesh500(lat, lon):
    p = np.floor(lat * 1.5); u = np.floor(lon - 100)
    a = lat * 1.5 - p; b = lon - 100 - u
    q = np.floor(a * 8); v = np.floor(b * 8)
    a2 = a * 8 - q; b2 = b * 8 - v
    r = np.floor(a2 * 10); w = np.floor(b2 * 10)
    a3 = a2 * 10 - r; b3 = b2 * 10 - w
    m = 1 + (a3 >= 0.5) * 2 + (b3 >= 0.5)
    return (p * 1e7 + u * 1e5 + q * 1e4 + v * 1e3 + r * 100 + w * 10 + m).astype(np.int64)


pop = con.execute(f"""
select try_cast(KEY_CODE as BIGINT) as code, coalesce(try_cast(T001101001 as DOUBLE), 0) as pop
from '{MESH}' where HTKSYORI is null or HTKSYORI <> '2'
""").df().groupby("code").pop.sum()
popd = pop.to_dict()
pops = []
for r in st.itertuples():
    k = max(2, int(r.length_km * 4) + 1)
    lons, lats = np.linspace(r.start_lon, r.end_lon, k), np.linspace(r.start_lat, r.end_lat, k)
    codes = mesh500(lats, lons)
    pops.append(float(np.mean([popd.get(int(c), 0.0) for c in codes])))
st["pop500_mean"] = pops

# 上下線の重複を除く
st = st.sort_values("length_km", ascending=False).reset_index(drop=True)
keepi, kept = [], []
for r in st.itertuples():
    dup = False
    for k in kept:
        dx = (r.mid_lon - k.mid_lon) * 111320 * math.cos(math.radians(r.mid_lat)); dy = (r.mid_lat - k.mid_lat) * 110940
        da = abs((r.axis_deg - k.axis_deg + 90) % 180 - 90)
        if math.hypot(dx, dy) < max(80, 0.25 * k.length_km * 1000) and da < 1.0:
            dup = True; break
    if not dup:
        keepi.append(r.Index); kept.append(r)
st = st.loc[keepi].reset_index(drop=True)
st.to_parquet(OUT / "streets.parquet")
print("after dedupe", len(st))
for th in (1000, 2000, 4000):
    print(f"pop500_mean >= {th}:", int((st.pop500_mean >= th).sum()))
urban = st[st.pop500_mean >= 2000].sort_values("length_km", ascending=False)
urban.head(300).to_csv(HERE / "out/streets_top.csv", index=False, float_format="%.5f")
pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 40)
print(urban.head(40)[["length_km", "axis_deg", "pop500_mean", "mid_lat", "mid_lon", "highway", "names"]].to_string())
