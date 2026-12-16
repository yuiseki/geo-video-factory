"""本命の道で、本物の地平線 (地理院の標高 + OSM の建物) を引き、朝日か夕日が道の真正面に来る日を求め直す。

データ:
  道: OSM 日本 2026-08-31 の planet_osm_line (名前で引く道) と、01 の streets.parquet (データで見つけた道)
  建物: 同じ OSM の planet_osm_polygon (building)。高さは height、building:levels x 3.2 m、無ければ 10 m (推定)
  標高: 地理院タイル dem_png (horizon.py)
  太陽: skyfield + DE421 (sun.py、国立天文台の値と照合済み)
方法:
  1. 道の軸: 名前で引く道は、その名前の way の頂点を局所の平面 (正距方位) に置き、主成分で軸を引く。
     両端は軸に射影した頂点の最小と最大。軸からの横ずれ (RMS と最大) と、前半と後半の向きの差も記録する
     (100 m 道路のように上下線が離れた道は、横ずれに道幅の半分が入る)。
     データで見つけた道は、01 の弦の両端をそのまま使う。
  2. 観測者: 朝日は道の西の端、夕日は東の端に立ち (道を全部見通す位置)、向こうの端への方位を道の方位とする。
     参考に、道の中点に立った場合も求める。
  3. 地平線: horizon.py で地形の仰角と、光線が当たる建物の仰角を出し、大きい方を地平線とする。
  4. 並ぶ日: sun.py の align_dates で、太陽の中心が地平線にある (半分の太陽) 日と、下の縁が地平線に
     乗る (まるい太陽) 日を求める。平らな地平線 (0 度) の日も並べる。
使い方:
  systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% -- \
    uv run --no-project --python-preference only-managed --with 'duckdb>=1.5.5' --with skyfield --with pandas \
      --with pyarrow --with pyproj --with shapely --with pillow python -I 03_precise.py
出力: trial/out/precise.csv (1 行 = 道 x 観測者 x 朝夕 x 年 2 回の片方)、REPO/tmp/.cache/street-sunrise-day/bldg_rays.parquet
"""
import math
import pathlib
import sys

import duckdb
import numpy as np
import pandas as pd
from pyproj import Geod, Transformer
from shapely import wkb

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from horizon import building_horizon, elev, terrain_horizon  # noqa: E402
from sun import align_dates  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[3]
C = REPO / "tmp/.cache/street-sunrise-day"
LINE = "/sata_hdd_24tb/hf_data/__published/osm-japan-src-2026-08/data/parquet/planet_osm_line.parquet"
POLY = "/sata_hdd_24tb/hf_data/__published/osm-japan-src-2026-08/data/parquet/planet_osm_polygon.parquet"
GEOD = Geod(ellps="GRS80")

# (ラベル, 名前 (OSM の name) か 01 の行番号 (int) か None (janmar_events.csv の名前で引く), 経度緯度の範囲, 有名か)
# 名前で引く道は、範囲の中の頂点だけで軸を引く (平和大通りは平和大橋で約 3.5 度曲がるので、東西に分けた)
SPECS = [
    ("広島 平和大通り 東 (平和大橋〜鶴見橋)", "平和大通り", (132.4515, 34.380, 132.4685, 34.400), True),
    ("広島 平和大通り 西 (西平和大橋〜平和大橋)", "平和大通り", (132.4365, 34.380, 132.4495, 34.400), True),
    ("札幌 大通 (西20丁目〜西1丁目)", "大通", (141.3155, 43.050, 141.3570, 43.070), True),
    ("名古屋 若宮大通", 3855, None, True),
    ("名古屋 広小路通", 2627, None, True),
    ("京都 四条通 (西大路〜鴨川)", "四条通", (135.731, 34.995, 135.771, 35.010), True),
    ("京都 御池通 (西大路〜鴨川)", "御池通", (135.731, 35.005, 135.771, 35.015), True),
    ("京都 丸太町通 (西大路〜鴨川)", "丸太町通", (135.731, 35.012, 135.771, 35.022), True),
    ("京都 今出川通 (西大路〜鴨川)", "今出川通", (135.731, 35.025, 135.771, 35.035), True),
    ("京都 綾小路通", 611, None, False),
    ("京都 七条通", 928, None, True),
    ("仙台 定禅寺通", "定禅寺通", (140.860, 38.262, 140.885, 38.272), True),
    ("仙台 青葉通", "青葉通", (140.860, 38.255, 140.890, 38.265), True),
    ("東京 行幸通り", "行幸通り", (139.755, 35.678, 139.770, 35.685), True),
    ("大阪 国道43号 (尼崎平野線)", 650, None, False),
    ("大阪 長居公園通", 167, None, False),
    ("東京 井ノ頭通り", 574, None, False),
    ("東京 早稲田通り", None, None, False),
    ("東京 川越街道", None, None, False),
    ("東京 新青梅街道", None, None, False),
    ("東京 葛西橋通り", None, None, False),
    ("札幌 北1条・雁来通", 755, None, False),
    ("福岡 篠栗街道", None, None, False),
    ("名古屋 東海通", None, None, False),
]

st = pd.read_parquet(C / "streets.parquet")
# comp 番号が None のものは、janmar_events.csv の名前で引く (長さが最大のもの)
jm = pd.read_csv(HERE / "out/janmar_events.csv")

con = duckdb.connect()
con.execute("load spatial; set geometry_always_xy=true; set memory_limit='5GB'; set threads=4")


def axis_from_name(name, bb):
    rows = con.execute(f"""
      select ST_AsWKB(ST_Transform(way::GEOMETRY,'EPSG:3857','EPSG:4326')) from '{LINE}'
      where highway is not null and highway not in ('footway','cycleway','path','steps') and name = ?
        and bbox.xmax >= {bb[0]*20037508.34/180} and bbox.xmin <= {bb[2]*20037508.34/180}
    """, [name]).fetchall()
    pts = []
    for (w,) in rows:
        g = wkb.loads(bytes(w))
        if g.bounds[0] > bb[2] or g.bounds[2] < bb[0] or g.bounds[1] > bb[3] or g.bounds[3] < bb[1]:
            continue
        for gp in getattr(g, "geoms", [g]):
            cs = np.array(gp.coords)
            # 頂点を 20 m おきに足して、長い辺が重みを持つようにする
            for a, b in zip(cs[:-1], cs[1:]):
                _, _, d = GEOD.inv(a[0], a[1], b[0], b[1])
                k = max(1, int(d // 20))
                for t in np.linspace(0, 1, k, endpoint=False):
                    pts.append(a + (b - a) * t)
            pts.append(cs[-1])
    pts = np.array(pts)
    pts = pts[(pts[:, 0] >= bb[0]) & (pts[:, 0] <= bb[2]) & (pts[:, 1] >= bb[1]) & (pts[:, 1] <= bb[3])]
    lon0, lat0 = pts.mean(axis=0)
    tr = Transformer.from_crs(4326, f"+proj=aeqd +lat_0={lat0} +lon_0={lon0} +R=6371008", always_xy=True)
    x, y = tr.transform(pts[:, 0], pts[:, 1])
    P = np.c_[x, y]; m = P.mean(axis=0); Q = P - m
    w, v = np.linalg.eigh(Q.T @ Q)
    u = v[:, 1]
    t = Q @ u; off = Q @ np.array([-u[1], u[0]])
    # 前半と後半の向き
    def ang(sel):
        qq = Q[sel] - Q[sel].mean(axis=0)
        ww, vv = np.linalg.eigh(qq.T @ qq)
        return math.degrees(math.atan2(vv[0, 1], vv[1, 1])) % 180
    bend = abs((ang(t < 0) - ang(t >= 0) + 90) % 180 - 90)
    e0, e1 = m + u * t.min(), m + u * t.max()
    inv = Transformer.from_crs(f"+proj=aeqd +lat_0={lat0} +lon_0={lon0} +R=6371008", 4326, always_xy=True)
    (alon, blon), (alat, blat) = inv.transform([e0[0], e1[0]], [e0[1], e1[1]])
    return dict(a=(alon, alat), b=(blon, blat), length_km=(t.max() - t.min()) / 1000, rms_off_m=float(np.sqrt((off**2).mean())),
                max_off_m=float(np.abs(off).max()), bend_deg=bend, n_ways=len(rows))


streets = []
for label, key, bb, famous in SPECS:
    if isinstance(key, str):
        d = axis_from_name(key, bb)
    else:
        if key is None:
            nm = label.split(" ", 1)[1]
            sub = jm[jm.names.fillna("").str.contains(nm.split(" ")[0])].sort_values("length_km", ascending=False)
            r = st[(abs(st.mid_lat - sub.iloc[0].mid_lat) < 1e-4) & (abs(st.mid_lon - sub.iloc[0].mid_lon) < 1e-4)].iloc[0]
        else:
            r = st.iloc[key]  # 01 の出力の行番号 (01 の標準出力の左端の数)
        d = dict(a=(r.start_lon, r.start_lat), b=(r.end_lon, r.end_lat), length_km=r.length_km, rms_off_m=np.nan,
                 max_off_m=r.max_dev_m, bend_deg=np.nan, n_ways=r.n_seg)
    d.update(label=label, famous=famous)
    # 西の端と東の端
    w_, e_ = (d["a"], d["b"]) if d["a"][0] < d["b"][0] else (d["b"], d["a"])
    d["west"], d["east"] = w_, e_
    d["mid"] = ((w_[0] + e_[0]) / 2, (w_[1] + e_[1]) / 2)
    streets.append(d)
    print(f"{label}: {d['length_km']:.2f} km, 西端 {w_[1]:.5f},{w_[0]:.5f} 東端 {e_[1]:.5f},{e_[0]:.5f}, "
          f"横ずれ RMS {d['rms_off_m']:.1f} m 最大 {d['max_off_m']:.1f} m, 前後半の向きの差 {d['bend_deg']:.2f} 度", flush=True)

# 光線: (道, 観測者, 方位, 長さ)
rays = []
for i, d in enumerate(streets):
    for kind, obs, far in (("rise", d["west"], d["east"]), ("set", d["east"], d["west"])):
        az, _, L = GEOD.inv(obs[0], obs[1], far[0], far[1])
        az %= 360
        rays.append(dict(i=i, kind=kind, where="end", lon=obs[0], lat=obs[1], az=az, L=L))
        mid = d["mid"]
        az2, _, L2 = GEOD.inv(mid[0], mid[1], far[0], far[1])
        rays.append(dict(i=i, kind=kind, where="mid", lon=mid[0], lat=mid[1], az=az2 % 360, L=L2))
rays = pd.DataFrame(rays)
rays = rays[rays.az.between(50, 130) | rays.az.between(230, 310)].reset_index(drop=True)

# 建物の切り出し (光線の線分と交わる外形だけ、1 回の走査)
BC = C / "bldg_rays.parquet"
segs = []
for r in rays.itertuples():
    lo2, la2, _ = GEOD.fwd(r.lon, r.lat, r.az, r.L + 6000)
    segs.append((r.Index, r.lon, r.lat, lo2, la2))
con.register("rays", pd.DataFrame(segs, columns=["rid", "x0", "y0", "x1", "y1"]))
con.execute("""create table r as select rid, ST_Transform(ST_MakeLine(ST_Point(x0,y0), ST_Point(x1,y1)),'EPSG:4326','EPSG:3857') g from rays""")
con.execute(f"""
copy (
  select distinct p.osm_id, p.name, json_extract_string(p.tags,'$.height') h, json_extract_string(p.tags,'$."building:levels"') lv,
         ST_AsWKB(ST_Transform(p.way::GEOMETRY,'EPSG:3857','EPSG:4326')) wkb
  from '{POLY}' p join r on p.bbox.xmax >= ST_XMin(r.g) and p.bbox.xmin <= ST_XMax(r.g)
                       and p.bbox.ymax >= ST_YMin(r.g) and p.bbox.ymin <= ST_YMax(r.g)
  where p.building is not null and ST_Intersects(p.way::GEOMETRY, r.g)
) to '{BC}' (format parquet)
""")
bd = con.execute(f"select * from '{BC}'").df()
bldgs = []
for b in bd.itertuples():
    H, src = None, "height"
    try:
        H = float(str(b.h).replace("m", "").strip()) if isinstance(b.h, str) else None
    except ValueError:
        H = None
    if H is None or not np.isfinite(H):
        try:
            H, src = (float(b.lv) * 3.2, "levels") if isinstance(b.lv, str) else (None, None)
        except ValueError:
            H = None
    if H is None or not np.isfinite(H):
        H, src = 10.0, "default10m"
    bldgs.append((wkb.loads(bytes(b.wkb)), H, src, b.name))
print("buildings on rays", len(bldgs), flush=True)

out = []
for r in rays.itertuples():
    d = streets[r.i]
    (t_ang, t_d, t_h), h_obs = terrain_horizon(r.lat, r.lon, r.az)
    first, top, nh = building_horizon(bldgs, r.lat, r.lon, r.az, h_obs, start_m=min(300.0, r.L * 0.3), max_m=r.L + 6000)
    b_ang = top["ang"] if top else -90
    h_app = max(t_ang, b_ang)
    rising = r.kind == "rise"
    res = {}
    for nm, h, limb in (("flat", 0.0, "center"), ("half", h_app, "center"), ("full", h_app, "lower")):
        res[nm] = align_dates(r.lat, r.lon, r.az, h, rising, limb=limb)
    for k in range(len(res["half"])):
        def g(nm):
            return res[nm][k]["time"] if k < len(res[nm]) else None
        out.append(dict(
            label=d["label"], famous=d["famous"], kind=r.kind, observer=r.where, obs_lat=r.lat, obs_lon=r.lon, az=r.az,
            street_km=d["length_km"], view_km=r.L / 1000, rms_off_m=d["rms_off_m"], max_off_m=d["max_off_m"], bend_deg=d["bend_deg"],
            h_obs=h_obs, terrain_deg=t_ang, terrain_km=t_d / 1000, terrain_elev=t_h,
            bldg_deg=b_ang, bldg_km=(top["d"] / 1000 if top else None), bldg_H=(top["H"] if top else None), bldg_src=(top["src"] if top else None),
            bldg_name=(top["name"] if top else None), first_bldg_km=(first["d"] / 1000 if first else None), n_bldg_hits=nh,
            horizon_deg=h_app,
            date_flat=res["flat"][k]["day"] if k < len(res["flat"]) else None,
            date_half=res["half"][k]["day"], event_half=res["half"][k]["event"].strftime("%H:%M:%S"),
            off_half_deg=res["half"][k]["off_deg"], frac_half=f"{res['half'][k]['base']:%m-%d}+{res['half'][k]['frac']:.2f}",
            date_full=res["full"][k]["day"] if k < len(res["full"]) else None,
            event_full=res["full"][k]["event"].strftime("%H:%M:%S") if k < len(res["full"]) else None,
            az_rate_deg_per_day=res["half"][k]["day_rate"],
        ))
    print(r.Index, d["label"], r.kind, r.where, f"az {r.az:.2f} 地形 {t_ang:.2f} 度 ({t_d/1000:.1f} km, {t_h:.0f} m) 建物 {b_ang:.2f} 度",
          [f"{x['day']:%m-%d} {x['event']:%H:%M} ずれ{x['off_deg']:+.2f}" for x in res["half"]], flush=True)
o = pd.DataFrame(out)
o.to_csv(HERE / "out/precise.csv", index=False, float_format="%.4f")
