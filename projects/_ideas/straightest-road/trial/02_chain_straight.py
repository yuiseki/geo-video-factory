"""まっすぐな区間をつないで、全国の「まっすぐな道」と「まっすぐな線路」を探す。

データ: 01_extract_segments.py の出力 REPO/tmp/.cache/straightest-road/segments.parquet

方法:
  1. 隣りあう区間の対を作る。条件は (a) 端点どうしが実距離 GAP_M 以内、(b) 向きの差が ANG_DEG 度以内、
     (c) 相手の両端点が自分の直線から実距離 OFF_M 以内。種類 (road / rail) は混ぜない。
  2. 対を辺として連結成分を取る (少しずつ向きが変わる道もつながってしまうので、次で確かめる)。
  3. 各成分の端点を経度緯度に戻し、成分の中心の心射図法 (gnomonic) に投影する。心射図法では大円 (地表の
     最短経路) が直線になるので、地表で本当にまっすぐかを測れる。成分の長い区間を種にして直線を伸ばし、
     直線から両端点が TOL_M 以内の区間を、切れ目 GAP_M 以下で続く限り集め、端で直線を引き直す。
     最後に両端を結ぶ弦からの最大の横ずれ (max_dev_m) が TOL_M の 1.5 倍以内のものだけ残す。
     (最初の版はしゃくとり法だったが、成分に混じった脇道の区間 1 本で窓が潰れ、国道 12 号が 13.8 km に切れた。)
  4. 長さ (弦の長さ)、区間で覆われた割合 (coverage)、道の種類と名前と ref を記録する。

使い方:
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    uv run --no-project --with 'duckdb>=1.5.5' --with scipy --with pyproj --with pandas python -I 02_chain_straight.py [TOL_M]
出力: REPO/tmp/.cache/straightest-road/straight_runs_tol{TOL}.parquet と標準出力の上位
"""
import math
import pathlib
import sys
from collections import Counter

import duckdb
import numpy as np
import pandas as pd
from pyproj import Transformer
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

REPO = pathlib.Path(__file__).resolve().parents[4]
C = REPO / "tmp/.cache/straightest-road"
TOL_M = float(sys.argv[1]) if len(sys.argv) > 1 else 20.0
GAP_M = 400.0
ANG_DEG = 1.5
OFF_M = 30.0
CELL = 1000.0  # 3857 単位
MAX_SEEDS = 40

con = duckdb.connect()
con.execute("set memory_limit='3GB'; set threads=2; set preserve_insertion_order=false")
con.execute(f"set temp_directory='{C}/duck_tmp'")
con.execute(f"""
create table s as
select row_number() over () - 1 as sid, *,
  (degrees(atan2(y2-y1, x2-x1)) + 360) % 180 as ang
from '{C}/segments.parquet'
""")
con.execute(f"""
create table e as
select sid, kind, ang, k, x1, y1, x2, y2, ex, ey,
  floor(ex/{CELL})::BIGINT as cx, floor(ey/{CELL})::BIGINT as cy
from (
  select *, x1 as ex, y1 as ey from s union all select *, x2 as ex, y2 as ey from s
)
""")
# 近傍 3x3 のセルで結合。短い方 (b) の両端点を、長い方 (a) の直線への距離で測る。
# 短い区間は向きの誤差が大きい (80 m で単純化の許容 3 m なら約 4 度) ので、角度の許容を長さで緩める。
PAIRS = C / f"pairs_g{int(GAP_M)}_a{ANG_DEG}_o{int(OFF_M)}.parquet"
if not PAIRS.exists():
    con.execute(f"""
copy (
with n as (select unnest([-1,0,1]) as d),
e2 as (select e.*, cx+a.d as jx, cy+b.d as jy from e, n a, n b),
j as (
  select a.sid as asid, b.sid as bsid, a.ang as aang, b.ang as bang, a.k,
         a.x1 ax1, a.y1 ay1, a.x2 ax2, a.y2 ay2, b.x1 bx1, b.y1 by1, b.x2 bx2, b.y2 by2,
         sqrt((a.x2-a.x1)^2+(a.y2-a.y1)^2) as alen, sqrt((b.x2-b.x1)^2+(b.y2-b.y1)^2) as blen
  from e a join e2 b on a.cx=b.jx and a.cy=b.jy and a.kind=b.kind and a.sid <> b.sid
  where sqrt((a.ex-b.ex)^2+(a.ey-b.ey)^2)*a.k <= {GAP_M}
)
select distinct least(asid,bsid) as si, greatest(asid,bsid) as sj from j
where (alen > blen or (alen = blen and asid < bsid))
  and least(abs(aang-bang), 180-abs(aang-bang)) <= greatest({ANG_DEG}, degrees(asin(least(1.0, 8.0/(blen*k)))))
  and abs(((bx1-ax1)*(ay2-ay1)-(by1-ay1)*(ax2-ax1))/alen)*k <= {OFF_M}
  and abs(((bx2-ax1)*(ay2-ay1)-(by2-ay1)*(ax2-ax1))/alen)*k <= {OFF_M}
) to '{PAIRS}' (format parquet)
""")
pairs = con.execute(f"select si, sj from '{PAIRS}'").fetchnumpy()
n = con.execute("select count(*) from s").fetchall()[0][0]
i, j = pairs["si"], pairs["sj"]
print("segments", n, "pairs", len(i), flush=True)
g = coo_matrix((np.ones(len(i)), (i, j)), shape=(n, n))
ncomp, lab = connected_components(g, directed=False)
con.register("lab", pd.DataFrame({"sid": np.arange(n), "comp": lab}))
# 弦が 3 km を超えうる成分だけを詳しく見る (区間長の合計で足切り)
s = con.execute("""
select s.*, lab.comp from s join lab using (sid)
where comp in (select comp from s join lab using (sid) group by comp having sum(len_m) >= 3000)
order by comp
""").df()
print("candidate comps", s.comp.nunique(), flush=True)

to_ll = Transformer.from_crs(3857, 4326, always_xy=True)
rows = []
for comp, d in s.groupby("comp"):
    lon1, lat1 = to_ll.transform(d.x1.values, d.y1.values)
    lon2, lat2 = to_ll.transform(d.x2.values, d.y2.values)
    lon0, lat0 = float(np.mean(np.r_[lon1, lon2])), float(np.mean(np.r_[lat1, lat2]))
    gn = Transformer.from_crs(4326, f"+proj=gnom +lat_0={lat0} +lon_0={lon0} +R=6371008", always_xy=True)
    ax, ay = gn.transform(lon1, lat1)
    bx, by = gn.transform(lon2, lat2)
    A = np.c_[ax, ay]; B = np.c_[bx, by]
    seglen = np.hypot(*(B - A).T)
    best = None
    pts = None
    # 種 (seed) にする長い区間から直線を伸ばす。直線から両端点が TOL_M 以内の区間を集め、
    # 切れ目が GAP_M 以下で続く最長の範囲を取り、その範囲の端点で直線を引き直す (3 回)。
    # 最後に、範囲の両端を結ぶ弦から全端点が TOL_M 以内かを確かめ、外れたら許容に入るまで端を削る。
    for si in np.argsort(-seglen)[:MAX_SEEDS]:
        p0, w = A[si], (B[si] - A[si]) / seglen[si]
        for _ in range(4):
            nrm = np.array([-w[1], w[0]])
            da, db = (A - p0) @ nrm, (B - p0) @ nrm
            ok = (np.abs(da) <= TOL_M) & (np.abs(db) <= TOL_M)
            idx = np.where(ok)[0]
            if len(idx) == 0:
                break
            ta, tb = (A[idx] - p0) @ w, (B[idx] - p0) @ w
            lo, hi = np.minimum(ta, tb), np.maximum(ta, tb)
            o = np.argsort(lo); lo, hi, idx = lo[o], hi[o], idx[o]
            # 切れ目で分けて、種を含む連なりを取る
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
                break
            p0, w = e0, v / np.hypot(*v)
        if pts is None or len(idx) == 0:
            continue
        # 弦 e0-e1 からの最大の横ずれ
        nrm = np.array([-w[1], w[0]])
        dev = np.abs((pts - p0) @ nrm).max()
        Lrun = np.hypot(*(e1 - e0))
        if dev > TOL_M * 1.5:
            continue
        if best is None or Lrun > best[0]:
            best = (Lrun, mem, e0, e1, dev)
    if best is None or best[0] < 3000:
        continue
    Lrun, mem, e0, e1, dev = best
    sel = d.iloc[mem]
    w = (e1 - e0) / Lrun
    ta, tb = (A[mem] - e0) @ w, (B[mem] - e0) @ w
    iv = sorted(zip(np.minimum(ta, tb), np.maximum(ta, tb)))
    cov, cs, ce = 0.0, iv[0][0], iv[0][1]
    for a_, b_ in iv[1:]:
        if a_ > ce:
            cov += ce - cs; cs, ce = a_, b_
        else:
            ce = max(ce, b_)
    cov += ce - cs
    inv = Transformer.from_crs(f"+proj=gnom +lat_0={lat0} +lon_0={lon0} +R=6371008", 4326, always_xy=True)
    (slon, elon), (slat, elat) = inv.transform([e0[0], e1[0]], [e0[1], e1[1]])
    rows.append(dict(
        comp=comp, kind=sel.kind.iloc[0], length_km=Lrun / 1000, coverage=cov / Lrun, max_dev_m=dev,
        n_seg=len(sel), lat0=lat0, lon0=lon0,
        start_lon=slon, start_lat=slat, end_lon=elon, end_lat=elat,
        highway=";".join(f"{a}:{round(b/1000,1)}" for a, b in sel.groupby(sel.highway.fillna(sel.railway)).len_m.sum().sort_values(ascending=False).items()),
        refs=";".join(sorted(set(sel.ref.dropna()))[:6]),
        names=";".join([x for x, _ in Counter(sel.name.dropna()).most_common(4)]),
        nat=";".join(sorted(set(sel.nat_name.dropna()))[:4]),
        service=";".join(sorted(set(sel.service.dropna()))[:4]),
    ))
out = pd.DataFrame(rows).sort_values("length_km", ascending=False)
out.to_parquet(C / f"straight_runs_tol{int(TOL_M)}.parquet")
pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 60)
for kind in ["road", "rail"]:
    print(f"== {kind} tol={TOL_M}")
    print(out[out.kind == kind].head(25)[["length_km", "coverage", "max_dev_m", "lat0", "lon0", "highway", "refs", "names", "nat"]].to_string())
