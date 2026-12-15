"""02 (国勢調査の小地域) と 03 (国土数値情報 N03) の飛び地を突き合わせ、数と順位を出す。

データ:
  REPO/tmp/.cache/enclaves-of-japan/parts.parquet      (02 の出力)
  REPO/tmp/.cache/enclaves-of-japan/parts_n03.parquet  (03 の出力)
  REPO/tmp/.cache/enclaves-of-japan/units.parquet      (01 の出力、重なりの検査に使う)

方法:
  - 陸の飛び地 = kind が enclave (外周の 98% 以上がほかの単位)、または kind が coastal で
    本体との最短の線がほかの単位の陸を通る (sep=land) もの。
  - 二重どり (overlap): 飛び地の面積の 50% 以上が、ほかの単位のポリゴンとも重なっているもの。
    小地域の境界で、隣どうしの市町村が同じ土地を両方持っている所。飛び地から外す。
  - 点で接するだけ (dist_km < 0.001) のものは pinched として別に数える。
  - N03 との照合: 同じ県の同じ名前の市町村の N03 の部分 (島を除く) と、面積の重なりが
    小さいほうの 30% 以上あれば both (両方の地図で飛び地)。県の飛び地は、代表点を含む
    N03 の市町村が同じ県なら both とする (N03 の県の段は 03 で回していないため)。
  - 国勢調査の印との照合: 小地域の KIGO_D=D (ほかの市区町村に囲まれた飛び地の印) の面が
    飛び地の面積に占める割合 d_flag_share。逆に、D の面のうち、この方法の飛び地に
    半分以上入るものの数も出す。
  - 面積の閾値ごと (0、100 m2、1,000 m2、10,000 m2) に数を出す。

出力:
  ../research/summary.txt (数と順位、findings.md の元)
  ../research/exclaves_land.csv (陸の飛び地の一覧、国勢調査側、照合の列つき)

使い方:
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    uv run --no-project --with shapely --with pyarrow --with pyproj python -I 04_summarise.py
"""
import collections
import csv
import importlib.util
import json
import pathlib

import pyarrow.parquet as pq
import shapely
import shapely.geometry

HERE = pathlib.Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("fe", HERE / "02_find_exclaves.py")
fe = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fe)


_n03_cache = {}


def n03_pref_at(lon, lat):
    """N03 で、その地点を含む市町村の県の名前 (無ければ None)。"""
    if not _n03_cache:
        for i in range(1, 48):
            d = json.load(open(fe.CACHE / f"n03/N03-21_{i:02d}_210101.geojson"))
            gs = [shapely.geometry.shape(f["geometry"]) for f in d["features"]]
            _n03_cache[i] = (shapely.STRtree(gs), gs, [f["properties"]["N03_001"] for f in d["features"]])
    pt = shapely.Point(lon, lat)
    for tree, gs, names in _n03_cache.values():
        for j in tree.query(pt, predicate="intersects"):
            return names[j]
    return None


def is_land_exclave(r):
    return r["kind"] == "enclave" or (r["kind"] == "coastal" and r["sep"] == "land")


def main():
    units = pq.read_table(fe.CACHE / "units.parquet").to_pylist()
    ug = [fe.proj(shapely.from_wkb(u["wkb"])) for u in units]
    utree = shapely.STRtree(ug)
    parts = [r for r in pq.read_table(fe.CACHE / "parts.parquet").to_pylist() if r["kind"] != "island"]
    n03 = [r for r in pq.read_table(fe.CACHE / "parts_n03.parquet").to_pylist() if r["kind"] != "island"]
    n03g = [shapely.from_wkb(r["wkb"]) for r in n03]
    n03tree = shapely.STRtree(n03g)

    # 国勢調査の飛び地の印 (KIGO_D=D) の小地域
    dpol = []
    for f in range(1, 48):
        t = pq.read_table(fe.SRC / f"r2ka{f:02d}.parquet",
                          columns=["PREF", "CITY", "PREF_NAME", "CITY_NAME", "S_NAME", "KIGO_D", "N_KEN",
                                   "N_CITY", "JINKO", "geometry"]).to_pylist()
        for x in t:
            if x["KIGO_D"] == "D":
                x["g"] = fe.proj(shapely.make_valid(shapely.from_wkb(x["geometry"])))
                dpol.append(x)
    dtree = shapely.STRtree([x["g"] for x in dpol])
    dhit = [0.0] * len(dpol)

    for r in parts:
        g = shapely.from_wkb(r["wkb"])
        da = 0.0
        for j in dtree.query(g):
            a = shapely.intersection(g, dpol[j]["g"]).area
            da += a
            if r["level"] == "muni":
                dhit[j] = max(dhit[j], a / dpol[j]["g"].area)
        r["d_flag_share"] = da / g.area if g.area else 0
        ov = 0.0
        for j in utree.query(g):
            u = units[j]
            if r["level"] == "pref":
                if u["pref"] == r["pref"] or u["level"] == "ward":
                    continue
            elif r["level"] == "muni":
                if u["level"] == "ward" or (u["code5"] == r["code5"]):
                    continue
            else:  # ward: 自分と、自分を含む親の市は相手にしない
                if u["code5"] == r["code5"]:
                    continue
                if u["level"] == "muni" and u["pref"] == r["pref"] and r["name"].startswith(u["name"]):
                    continue
            ov = max(ov, shapely.intersection(g, ug[j]).area)
        r["overlap_frac"] = ov / g.area if g.area else 0
        # 自分の単位のほかのどの部分 (島を含む) までの最短距離。島の多い市町村では、
        # 役所のある本体までの距離 dist_km より、こちらが「孤立の度合い」をよく表す。
        r["dist_own_km"] = r["dist_km"]
        if r["level"] in ("muni", "ward"):
            for j in utree.query(g.buffer(r["dist_km"] * 1000 + 1)):
                u = units[j]
                if u["code5"] == r["code5"] and u["level"] == r["level"]:
                    others = [q for q in fe.parts_of(ug[j]) if not q.equals(g) and q.area > 0]
                    others = [q for q in others if abs(q.area - g.area) > 1e-3 or q.distance(g) > 0]
                    if others:
                        r["dist_own_km"] = min(q.distance(g) for q in others) / 1000
        r["overlap"] = r["overlap_frac"] >= 0.5
        r["pinched"] = r["dist_km"] < 0.001
        best = 0.0
        if r["level"] == "pref":
            r["n03_match"] = n03_pref_at(r["lon"], r["lat"]) == r["pref"]
            r["n03_match"] = 1.0 if r["n03_match"] else 0.0
            continue
        for j in n03tree.query(g):
            q = n03[j]
            if q["pref"] != r["pref"]:
                continue
            if r["level"] == "muni" and q["name"] != r["name"]:
                continue
            a = shapely.intersection(g, n03g[j]).area
            best = max(best, a / min(g.area, n03g[j].area))
        r["n03_match"] = best

    out = []
    p = out.append
    p("== 国勢調査の飛び地の印 (KIGO_D=D)")
    p(f"  小地域 {len(dpol)} 件、人口 {sum(int(x['JINKO'] or 0) for x in dpol)}、"
      f"持つ市区町村 {len({x['PREF'] + x['CITY'] for x in dpol})}")
    rec = sum(h >= 0.5 for h in dhit)
    p(f"  うち、この方法の陸の飛び地 (市町村の段、島以外) に面積の半分以上が入るもの: {rec}")
    miss = [x for x, h in zip(dpol, dhit) if h < 0.5]
    p("  入らないものの例 (面積の大きい順):")
    for x in sorted(miss, key=lambda x: -x["g"].area)[:15]:
        p(f"    {x['PREF_NAME']}{x['CITY_NAME']} {x['S_NAME']} {x['g'].area:.0f} m2 人口 {x['JINKO']} "
          f"囲む={x['N_KEN']}{x['N_CITY']}")
    for level in ("muni", "ward", "pref"):
        rs = [r for r in parts if r["level"] == level]
        land = [r for r in rs if is_land_exclave(r)]
        p(f"== level={level}")
        p(f"  ほかの単位に接する離れた部分 (島以外): {len(rs)}")
        p(f"  kind/sep: {dict(collections.Counter((r['kind'], r['sep']) for r in rs))}")
        p(f"  陸の飛び地の候補: {len(land)}  うち二重どり {sum(r['overlap'] for r in land)}"
          f"  点で接するだけ {sum(r['pinched'] for r in land)}")
        good = [r for r in land if not r["overlap"] and not r["pinched"]]
        for th in (0, 100, 1000, 10000, 100000, 1000000):
            g = [r for r in good if r["area_km2"] * 1e6 >= th]
            both = [r for r in g if r["n03_match"] >= 0.3]
            munis = {(r["pref"], r["name"]) for r in g}
            munis_b = {(r["pref"], r["name"]) for r in both}
            dd = [r for r in g if r["d_flag_share"] >= 0.5]
            p(f"  面積 >= {th:>7} m2: 国勢調査の D 印が半分以上 {len(dd):4d} (持つ単位 {len({(r['pref'], r['name']) for r in dd}):3d})")
            p(f"  面積 >= {th:>7} m2: 飛び地 {len(g):4d} (持つ単位 {len(munis):3d})"
              f"  N03 でも飛び地 {len(both):4d} (持つ単位 {len(munis_b):3d})"
              f"  人が住む {sum(r['population'] >= 0.5 for r in g):3d}")
        n03l = [q for q in n03 if is_land_exclave(q) and q["dist_km"] >= 0.001]
        if level == "muni":
            p(f"  N03 側の陸の飛び地: {len(n03l)} (持つ単位 {len({(q['pref'], q['name']) for q in n03l})})"
              f"  >=1000 m2: {sum(q['area_km2'] >= 0.001 for q in n03l)}")
        if level == "muni":
            p("  -- 面積の大きい順 (二重どりと点接触を除く)")
            for r in sorted(good, key=lambda r: -r["area_km2"])[:30]:
                p(f"    {r['pref']}{r['name']} {r['area_km2']:.3f} km2 本体まで {r['dist_km']:.2f} km "
                  f"人口 {r['population']:.0f} 本体より広い={r['bigger_than_main']} N03={r['n03_match']:.2f} D={r['d_flag_share']:.2f} "
                  f"[{r['small_areas'][:40]}] 囲む={r['neighbours'][:40]}")
            p("  -- 自分のほかの部分 (島を含む) からの距離の遠い順 (括弧は役所のある本体まで)")
            for r in sorted(good, key=lambda r: -r["dist_own_km"])[:15]:
                p(f"    {r['pref']}{r['name']} {r['dist_own_km']:.2f} km ({r['dist_km']:.2f} km) {r['area_km2']:.3f} km2 人口 {r['population']:.0f} "
                  f"N03={r['n03_match']:.2f} [{r['small_areas'][:40]}]")
            p("  -- 人口の多い順")
            for r in sorted(good, key=lambda r: -r["population"])[:20]:
                p(f"    {r['pref']}{r['name']} 人口 {r['population']:.0f} 世帯 {r['households']:.0f} "
                  f"{r['area_km2']:.3f} km2 本体まで {r['dist_km']:.2f} km N03={r['n03_match']:.2f} [{r['small_areas'][:40]}]")
            p("  -- 飛び地の数の多い市町村 (>= 1000 m2)")
            c = collections.Counter(f"{r['pref']}{r['name']}" for r in good if r["area_km2"] >= 0.001)
            p("    " + ", ".join(f"{k} {v}" for k, v in c.most_common(20)))
            c = collections.Counter(r["pref"] for r in good if r["area_km2"] >= 0.001)
            p("  -- 都道府県別 (>= 1000 m2): " + ", ".join(f"{k} {v}" for k, v in c.most_common()))
            p("  -- いちばん小さい飛び地 (>= 100 m2、N03 でも飛び地)")
            for r in sorted([r for r in good if r["n03_match"] >= 0.3], key=lambda r: r["area_km2"])[:10]:
                p(f"    {r['pref']}{r['name']} {r['area_km2'] * 1e6:.0f} m2 人口 {r['population']:.0f} "
                  f"[{r['small_areas'][:40]}] 囲む={r['neighbours'][:30]}")
            p("  -- 本体より広い飛び地")
            for r in [r for r in good if r["bigger_than_main"]]:
                p(f"    {r['pref']}{r['name']} 飛び地 {r['area_km2']:.2f} km2 > 本体 {r['main_area_km2']:.2f} km2 "
                  f"人口 {r['population']:.0f} [{r['small_areas'][:40]}]")
        if level in ("pref", "ward"):
            for r in sorted(land, key=lambda r: -r["area_km2"]):
                p(f"    {r['pref']}{r['name']} {r['kind']}/{r['sep']} {r['area_km2'] * 1e6:.0f} m2 本体まで {r['dist_km']:.2f} km"
                  f" 二重どり={r['overlap_frac']:.2f} N03={r['n03_match']:.2f} 人口 {r['population']:.0f} "
                  f"({r['lon']:.4f}, {r['lat']:.4f}) 囲む={r['neighbours'][:50]}")
    txt = "\n".join(out)
    (HERE.parent / "research/summary.txt").write_text(txt + "\n")
    print(txt)
    cols = ["level", "pref", "name", "code5", "kind", "sep", "area_km2", "main_area_km2", "dist_km", "dist_own_km",
            "population", "households", "bigger_than_main", "overlap_frac", "n03_match", "d_flag_share", "lon", "lat",
            "neighbours", "small_areas"]
    with open(HERE.parent / "research/exclaves_land.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(cols)
        for r in sorted([r for r in parts if is_land_exclave(r) and not r["pinched"]],
                        key=lambda r: (r["level"], -r["area_km2"])):
            w.writerow([round(r[c], 6) if isinstance(r[c], float) else r[c] for c in cols])


if __name__ == "__main__":
    main()
