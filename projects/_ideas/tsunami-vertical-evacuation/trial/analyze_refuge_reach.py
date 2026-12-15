"""津波の浸水想定区域に住む人が、どれだけ近くに「逃げ込める場所」を持っているかを市町村ごとに比べる。

データ:
  - PLATEAU 建築物モデル LOD1 の属性 (fetch_plateau_buildings.py の出力 CACHE/bldg/<code>.parquet)。
    建物ごとの計測高さ、地上階数、構造、用途、津波浸水想定の浸水深 (県の想定、最大クラス L2)。
  - 国勢調査 2020 の 250 m メッシュ人口 (JGD2011、T001142)。
  - 国土地理院の指定緊急避難場所 (津波) (fetch_gsi_tsunami_shelters.py の出力 CACHE/shelters/<code>.json)。
方法:
  1. 人口を建物に配る: 250 m メッシュごとに、そのメッシュに中心がある住宅系の建物 (用途に「住宅」を含む) へ、
     延床面積の目安 (建築面積 x 階数、階数が無ければ 高さ/3 を階数とする) に比例して人口を配る。
     住宅系の建物が無いメッシュは、全建物に配る。建物が 1 棟も無いメッシュの人口は「未配分」として数える。
  2. 浸水想定区域の内側の人 = 浸水深の属性がある建物に配られた人口。
  3. 逃げ込める先を 3 種類にする。
     a. 区域の外: 浸水深の属性が無い建物のいちばん近いもの (区域の境界の近似)。
     b. 使えそうな高い建物 (厳しい基準): 鉄筋コンクリート造か鉄骨鉄筋コンクリート造、戸建て住宅でない、
        地上階数 >= max(3, ceil(浸水深) + 1)、計測高さ >= 浸水深 + 3 m、区域の内側。
        内閣府「津波避難ビル等に係るガイドライン」(2005) の、RC か SRC で、浸水深 2 m なら 3 階以上、
        3 m なら 4 階以上という目安を一般化した。高さの基準 (上限の目安) は、計測高さ >= max(9 m, 浸水深 + 3 m) で、属性があるときだけ木造・戸建て・工場・倉庫を除く。
        指定されているかどうか、耐震性 (1981 年以降か)、外階段や屋上に出られるかは見ていない。
        構造・階数・用途の属性が無い市町村 (full_attr=False) では、この基準は意味を持たない。
     c. 指定緊急避難場所 (津波) の点 (タワー、築山、高台、指定ビルを含む)。
  4. 住宅系の建物の中心から、各種の先までの直線距離を求め、人口の重みで「何 m 以内に着ける人の割合」を出す。
     直線距離に道のりの係数 1.3 を掛け、歩く速さ 0.5 m/s (高齢者などの想定) と 1.0 m/s で分に直す。
使い方:
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    uv run --no-project --with 'duckdb>=1.5.5' --with scipy --with pyarrow python -I analyze_refuge_reach.py [<code> ...]
  引数が無ければ CACHE/bldg/ の全市町村。出力: trial/out/reach_summary.json と標準出力の要約。
"""
import json
import math
import sys
from pathlib import Path

import duckdb
import numpy as np
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
CACHE = REPO / "tmp/.cache/tsunami-vertical-evacuation"
MESH = "/sata_hdd_24tb/hf_data/__published/estat-census-mesh-250m-2020/data/parquet/T001142.parquet"
DETOUR = 1.3
THRESH_M = [100, 200, 300, 500, 750, 1000, 1500, 2000]


def mesh250_center(code):
    c = int(code[:8])
    p, u, q, r, s, t = c // 1000000, c // 10000 % 100, c // 1000 % 10, c // 100 % 10, c // 10 % 10, c % 10
    lat = p / 1.5 + q / 12 + s / 120
    lon = u + 100 + r / 8 + t / 80
    m1, m2 = int(code[8]), int(code[9])
    lat += (m1 in (3, 4)) / 240 + (m2 in (3, 4)) / 480 + 1 / 960
    lon += (m1 in (2, 4)) / 160 + (m2 in (2, 4)) / 320 + 1 / 640
    return lon, lat


def mesh250_of(lon, lat):
    """10 桁の 250 m メッシュコード (配列で)。"""
    p = np.floor(lat * 1.5).astype(int)
    a = lat * 1.5 - p
    q = np.floor(a * 8).astype(int)
    b = a * 8 - q
    s = np.floor(b * 10).astype(int)
    c_ = b * 10 - s
    u = np.floor(lon - 100).astype(int)
    d = lon - 100 - u
    r = np.floor(d * 8).astype(int)
    e = d * 8 - r
    t = np.floor(e * 10).astype(int)
    f = e * 10 - t
    m1 = 1 + (f >= 0.5) + 2 * (c_ >= 0.5)
    f2 = (f * 2) % 1
    c2 = (c_ * 2) % 1
    m2 = 1 + (f2 >= 0.5) + 2 * (c2 >= 0.5)
    return [f"{p[i]:02d}{u[i]:02d}{q[i]}{r[i]}{s[i]}{t[i]}{m1[i]}{m2[i]}" for i in range(len(lon))]


def xy(lon, lat, lat0):
    return np.c_[lon * 111320.0 * math.cos(math.radians(lat0)), lat * 110950.0]


def analyze(code, con):
    b = con.execute(f"select * from '{CACHE}/bldg/{code}.parquet' where lon is not null").fetchdf()
    if len(b) == 0:
        return None
    lat0 = float(b.lat.mean())
    b["mesh"] = mesh250_of(b.lon.values, b.lat.values)
    st = b.storeys.where(b.storeys.notna() & (b.storeys > 0), (b.height / 3).clip(lower=1))
    b["floor"] = b.footprint.astype(float).fillna(50.0) * st.astype(float)
    b["res"] = b.usage.fillna("").str.contains("住宅")
    meshes = sorted(set(b.mesh))
    pop = dict(con.execute(f"select KEY_CODE, try_cast(T001142001 as double) from '{MESH}' where KEY_CODE in ({','.join(repr(m) for m in meshes)})").fetchall())
    b["pop"] = np.zeros(len(b), dtype=float)
    for m, g in b.groupby("mesh"):
        P = pop.get(m) or 0.0
        if P <= 0:
            continue
        sel = g[g.res] if g.res.any() else g
        w = sel.floor / sel.floor.sum()
        b.loc[sel.index, "pop"] = P * w.values
    inzone = b.tsunami_depth.notna() & (b.tsunami_depth > 0)
    rc = b.structure.isin(["鉄筋コンクリート造", "鉄骨鉄筋コンクリート造"])
    light = b.structure.isin(["木造・土蔵造", "軽量鉄骨造"])
    depth = b.tsunami_depth.fillna(0)
    usage = b.usage.fillna("")
    nofloor = usage.isin(["工場", "運輸倉庫施設", "農林漁業用施設", "供給処理施設"])
    house = usage == "住宅"  # 戸建て (共同住宅や店舗併用は残す)
    # 階数の目安: ガイドライン (2005) の「浸水深 1 m 以下なら 2 階、2 m なら 3 階、3 m なら 4 階」を
    # 階数 >= ceil(浸水深) + 1 と一般化し、最低 3 階とする。高さも浸水深 + 3 m 以上を求める。
    need = np.maximum(3, np.ceil(depth) + 1)
    floors_ok = (b.storeys >= need) & (b.height >= depth + 3)
    # 厳しい基準 (主): RC か SRC、戸建てでない、階数と高さを満たす、区域の内側
    usable_rc = rc & ~house & floors_ok & inzone
    # 高さの基準 (どの市町村でも同じに使える上限の目安): 計測高さ (航空レーザーから、全市町村にある) が
    # max(9 m, 浸水深 + 3 m) 以上。属性があるときだけ、木造・軽量鉄骨、戸建て、工場・倉庫を除き、階数の目安も求める。
    storeys_ok = b.storeys.isna() | (b.storeys >= need)
    usable = (b.height >= np.maximum(9, depth + 3)) & storeys_ok & ~light & ~house & ~nofloor & inzone
    has_structure = bool((b.structure.notna() & (b.structure != "不明")).mean() > 0.5)
    has_storeys = bool(b.storeys.notna().mean() > 0.5)
    has_usage = bool((usage.ne("") & usage.ne("不明")).mean() > 0.5)
    full_attr = has_structure and has_storeys and has_usage
    P = xy(b.lon.values, b.lat.values, lat0)
    res_in = (inzone & (b["pop"] > 0)).values
    pts = P[res_in]
    w = b["pop"].values[res_in]
    out = {"code": code, "buildings": int(len(b)), "buildings_in_zone": int(inzone.sum()),
           "pop_assigned": float(b["pop"].sum()), "pop_in_zone": float(w.sum()),
           "usable_height": int(usable.sum()), "usable_rc": int(usable_rc.sum()),
           "full_attr": full_attr,
           "frac_structure": float((b.structure.notna() & (b.structure != "不明")).mean()),
           "frac_storeys": float(b.storeys.notna().mean()), "frac_usage": float((usage.ne("") & usage.ne("不明")).mean()),
           "frac_storeys_in_zone": float(b.storeys[inzone].notna().mean()) if inzone.any() else None, "has_structure": has_structure, "has_storeys": has_storeys, "has_usage": has_usage,
           "max_depth": float(b.tsunami_depth.max() or 0),
           "depth_src": b.tsunami_src.dropna().unique().tolist()[:3]}
    pz = b.loc[res_in]
    out["pop_weighted_depth"] = float((pz.tsunami_depth * pz["pop"]).sum() / max(pz["pop"].sum(), 1))
    if len(pts) == 0:
        return out
    dist = {}
    outside = P[~inzone.values]
    dist["outside"] = cKDTree(outside).query(pts)[0] if len(outside) else np.full(len(pts), np.inf)
    ub = P[usable.values]
    dist["usable_bldg"] = cKDTree(ub).query(pts)[0] if len(ub) else np.full(len(pts), np.inf)
    sh_path = CACHE / "shelters" / f"{code}.json"
    sh = json.loads(sh_path.read_text()) if sh_path.exists() else []
    out["gsi_shelters"] = len(sh)
    out["gsi_shelters_by_kind"] = {k: sum(1 for s in sh if s["kind"] == k) for k in ("building", "tower_or_mound", "other")}
    if sh:
        S = xy(np.array([s["lon"] for s in sh]), np.array([s["lat"] for s in sh]), lat0)
        dist["gsi_shelter"] = cKDTree(S).query(pts)[0]
    else:
        dist["gsi_shelter"] = np.full(len(pts), np.inf)
    ub2 = P[usable_rc.values]
    dist["usable_rc_bldg"] = cKDTree(ub2).query(pts)[0] if len(ub2) else np.full(len(pts), np.inf)
    dist["outside_or_height"] = np.minimum(dist["outside"], dist["usable_bldg"])
    dist["outside_or_bldg"] = np.minimum(dist["outside"], dist["usable_rc_bldg"])
    dist["outside_or_shelter"] = np.minimum(dist["outside"], dist["gsi_shelter"])
    dist["all"] = np.minimum(dist["outside_or_bldg"], dist["gsi_shelter"])
    dist["all_height"] = np.minimum(dist["outside_or_height"], dist["gsi_shelter"])
    W = w.sum()
    out["share_within"] = {k: {str(t): float(w[d <= t].sum() / W) for t in THRESH_M} for k, d in dist.items()}
    out["median_m"] = {k: float(np.median(np.repeat(d, 1))) for k, d in dist.items()}
    # 人口重みの中央値
    for k, d in dist.items():
        o = np.argsort(d)
        cw = np.cumsum(w[o])
        out.setdefault("wmedian_m", {})[k] = float(d[o][np.searchsorted(cw, W / 2)])
    # 高齢者 0.5 m/s で 10 分 (道のり 300 m、直線 231 m) に届かない人口
    lim = 0.5 * 600 / DETOUR
    out["pop_beyond_10min_elderly"] = {k: float(w[d > lim].sum()) for k, d in dist.items()}
    return out


def main():
    con = duckdb.connect()
    codes = sys.argv[1:] or sorted(p.stem for p in (CACHE / "bldg").glob("*.parquet"))
    res = []
    for c in codes:
        r = analyze(c, con)
        if r is None:
            continue
        res.append(r)
        s = r.get("share_within", {})
        f = lambda k, t: f"{100 * s[k][str(t)]:.0f}%" if s else "-"
        print(c, f"zone_pop={r['pop_in_zone']:.0f}/{r['pop_assigned']:.0f}", f"full={int(r['full_attr'])} rc={r['usable_rc']} h={r['usable_height']}",
              f"gsi={r.get('gsi_shelters', '-')}", "<=200m out", f("outside", 200), "out|bldg", f("outside_or_bldg", 200),
              "out|h", f("outside_or_height", 200), "out|sh", f("outside_or_shelter", 200), "all", f("all", 200), "all_h", f("all_height", 200), "| <=500m out", f("outside", 500), "out|bldg", f("outside_or_bldg", 500), "all", f("all", 500), flush=True)
    od = HERE / "out"
    od.mkdir(exist_ok=True)
    prev = {}
    p = od / "reach_summary.json"
    if p.exists():
        prev = {r["code"]: r for r in json.loads(p.read_text())}
    for r in res:
        prev[r["code"]] = r
    p.write_text(json.dumps(sorted(prev.values(), key=lambda r: r["code"]), ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
