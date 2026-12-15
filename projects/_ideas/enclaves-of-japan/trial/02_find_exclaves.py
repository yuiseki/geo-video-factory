"""市区町村と都道府県の「本体から離れた部分」を全部数え、島と陸の飛び地に分ける。

データ:
  REPO/tmp/.cache/enclaves-of-japan/units.parquet (01_build_municipalities.py の出力、
    国勢調査 2020 小地域の町丁・字だけを溶かした陸の境界)
  /sata_hdd_24tb/hf_data/__published/estat-boundary-2020/data/parquet/r2ka*.parquet
    (部分ごとの人口を、小地域の人口から面積按分で出すため)

方法:
  1. 各単位 (市区町村 level=muni、政令市の区 level=ward、都道府県 level=pref) の
     マルチポリゴンを部分に分ける。役所 (県庁) の代表点 (アドレス・ベース・レジストリの
     rep_lon, rep_lat) に最も近い部分を本体、ほかを「離れた部分」とする。代表点の無い
     2020 年の浜松市の旧 7 区だけは、いちばん広い部分を本体とする。
  2. 離れた部分の外周 (外側の輪だけ) のうち、ほかの単位の陸に接する長さ S を測る
     (ほかの単位を 2 m 太らせて外周と重ね、重なった長さ)。外周の全長を L とする。
     接していない残り L-S は、海か湖か川 (水面調査区は陸に入れていない) に面している。
  3. 分類:
       enclave  : S/L >= 0.98  ほかの単位の陸に四方を囲まれた、陸の飛び地
       coastal  : S >= 20 m かつ S/L < 0.98  陸でほかの単位に接し、海や湖にも面する飛び地
       island   : それ以外 (S < 20 m)  水で隔てられた部分 (島など)
  3b. 隔て方 sep: 本体との最短の線分 (shapely.shortest_line) が、ほかの単位の陸を
     1 m 以上通れば land (陸で隔てられた本当の飛び地)、通らなければ water
     (川や海の水面で切れているだけ。境界の川の水面が小地域に入っていない所がある)。
  4. 部分ごとに、面積 (km2)、本体との最短距離 (km)、囲んでいる単位の名前と接する長さ、
     代表点、小地域の人口と世帯の面積按分、含まれる小地域の名前を出す。
  座標は経緯度 (JGD2000) を、北緯 36 度 東経 137 度中心のランベルト正積方位図法に
  投影して測る (面積は正確、距離は日本の範囲で 1〜2% 以内の歪み)。

出力:
  REPO/tmp/.cache/enclaves-of-japan/parts.parquet (離れた部分すべて、本体は含まない)
  ../research/parts_nonisland.csv (enclave と coastal だけ、行は面積の大きい順)

使い方:
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    uv run --no-project --with shapely --with pyarrow --with pyproj --with pandas \
    python -I 02_find_exclaves.py
"""
import collections
import csv
import pathlib

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
import pyproj
import shapely

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[3]
CACHE = REPO / "tmp/.cache/enclaves-of-japan"
SRC = pathlib.Path("/sata_hdd_24tb/hf_data/__published/estat-boundary-2020/data/parquet")
ADMIN = "/sata_hdd_24tb/hf_data/__published/jp-admin-2026-09/data/municipalities.parquet"
PREFS = "/sata_hdd_24tb/hf_data/__published/jp-admin-2026-09/data/prefectures.parquet"
EPS = 2.0          # m
MIN_SHARED = 20.0  # m
ENCLAVE_FRAC = 0.98

FWD = pyproj.Transformer.from_crs(
    "EPSG:4612", "+proj=laea +lat_0=36 +lon_0=137 +ellps=GRS80 +units=m", always_xy=True)
INV = pyproj.Transformer.from_crs(
    "+proj=laea +lat_0=36 +lon_0=137 +ellps=GRS80 +units=m", "EPSG:4612", always_xy=True)


def proj(g):
    return shapely.transform(g, lambda xy: np.column_stack(FWD.transform(xy[:, 0], xy[:, 1])))


def unproj_pt(p):
    lon, lat = INV.transform(p.x, p.y)
    return lon, lat


def parts_of(g):
    if g.geom_type == "Polygon":
        return [g]
    out = []
    for p in getattr(g, "geoms", []):
        out.extend(parts_of(p))
    return [p for p in out if p.geom_type == "Polygon" and p.area > 0]


def analyse(units, label, neighbours=None):
    """units: list of dict(code5, name, pref, geom(projected), analyse(bool))
    neighbours: 隣を測る相手の一覧 (省略すると units 自身)。都道府県の段では、
      巨大な県のポリゴンを何千回も切り抜くと遅いので、ほかの県の市町村を相手にする。"""
    nbu = neighbours if neighbours is not None else units
    geoms = [u["geom"] for u in nbu]
    tree = shapely.STRtree(geoms)
    out = []
    for i, u in enumerate(units):
        if i % 200 == 0:
            print(label, "unit", i, "/", len(units), "parts so far", len(out), flush=True)
        if not u["analyse"]:
            continue
        ps = parts_of(u["geom"])
        if len(ps) < 2:
            continue
        ps.sort(key=lambda p: -p.area)
        rep = u.get("rep")
        if rep is not None:
            mi = min(range(len(ps)), key=lambda k: ps[k].distance(rep))
            ps.insert(0, ps.pop(mi))
        main = ps[0]
        largest = max(p.area for p in ps)
        for k, p in enumerate(ps[1:], start=1):
            ext = shapely.LineString(p.exterior.coords)
            L = ext.length
            env = p.envelope.buffer(EPS * 5)
            # 外周から 10 m 以内にある相手だけを候補にする (島はここで候補が空になり速い)
            near = tree.query(p, predicate="dwithin", distance=EPS * 5)
            if neighbours is None:
                cand = [j for j in near if j != i]
            else:
                cand = [j for j in near if nbu[j]["pref"] != u["pref"]]
            shared = {}
            for j in cand:
                nb = shapely.clip_by_rect(geoms[j], *env.bounds)
                if nb.is_empty:
                    continue
                s = shapely.intersection(ext, nb.buffer(EPS)).length
                if s > 0:
                    shared[j] = s
            S = min(sum(shared.values()), L)
            frac = S / L if L else 0
            if frac >= ENCLAVE_FRAC:
                kind = "enclave"
            elif S >= MIN_SHARED:
                kind = "coastal"
            else:
                kind = "island"
            # 本体との最短の線が、ほかの単位の陸を通るか (陸で隔てられているか)
            on_land = 0.0
            # 島 (ほかの単位に接しない部分) は水で隔てられているので測らない
            # (県の本体のような巨大なポリゴンとの最短線を何千回も引くと遅い)
            line = shapely.shortest_line(p, main) if kind != "island" else shapely.LineString()
            for j in (tree.query(line) if kind != "island" else []):
                if neighbours is None and j == i:
                    continue
                if neighbours is not None and nbu[j]["pref"] == u["pref"]:
                    continue
                on_land += shapely.intersection(line, geoms[j]).length
            sep = "land" if on_land >= 1.0 else "water"
            rp = p.representative_point()
            lon, lat = unproj_pt(rp)
            nbs = sorted(shared.items(), key=lambda kv: -kv[1])
            out.append(dict(
                level=label, code5=u["code5"], pref=u["pref"], name=u["name"], part=k,
                n_parts=len(ps), kind=kind, sep=sep, sep_land_m=on_land,
                bigger_than_main=p.area > main.area, main_is_largest=main.area == largest, area_km2=p.area / 1e6,
                main_area_km2=main.area / 1e6,
                dist_km=p.distance(main) / 1000, perimeter_m=L, shared_m=S, shared_frac=frac,
                neighbours="|".join(f"{nbu[j]['pref']}{nbu[j]['name']}:{s:.0f}" for j, s in nbs[:6]),
                lon=lon, lat=lat, wkb=shapely.to_wkb(p),
            ))
    return out


def add_population(parts, level_of_code):
    """小地域の人口を、離れた部分に面積按分で配る。"""
    by_code = collections.defaultdict(list)
    for idx, r in enumerate(parts):
        if r["level"] in ("muni", "ward"):
            by_code[(r["level"], r["code5"])].append(idx)
    for r in parts:
        r["population"] = 0.0
        r["households"] = 0.0
        r["small_areas"] = []
    trees = {}
    for key, idxs in by_code.items():
        gs = [shapely.from_wkb(parts[i]["wkb"]) for i in idxs]
        trees[key] = (shapely.STRtree(gs), gs, idxs)
    for f in range(1, 48):
        t = pq.read_table(SRC / f"r2ka{f:02d}.parquet",
                          columns=["PREF", "CITY", "S_NAME", "HCODE", "JINKO", "SETAI", "geometry"])
        cols = [t[c].to_pylist() for c in t.column_names]
        for pref, city, sname, h, jinko, setai, g in zip(*cols):
            if h != "8101":
                continue
            c5 = pref + city
            keys = [k for k in level_of_code(c5) if k in trees]
            if not keys:
                continue
            sa = proj(shapely.make_valid(shapely.from_wkb(g)))
            if sa.area == 0:
                continue
            for key in keys:
                tree, gs, idxs = trees[key]
                for j in tree.query(sa):
                    inter = shapely.intersection(sa, gs[j]).area
                    if inter <= 0:
                        continue
                    share = inter / sa.area
                    r = parts[idxs[j]]
                    r["population"] += share * int(jinko or 0)
                    r["households"] += share * int(setai or 0)
                    if share > 0.01:
                        r["small_areas"].append(f"{sname or '-'}({share:.2f})")
        print("pop", f, flush=True)
    for r in parts:
        r["small_areas"] = "|".join(r["small_areas"][:8])


def main():
    rows = pq.read_table(CACHE / "units.parquet").to_pylist()
    # 本体 = 役所の代表点 (アドレス・ベース・レジストリ) を含む部分。無ければいちばん広い部分。
    adm = pq.read_table(ADMIN, columns=["code5", "rep_lon", "rep_lat"]).to_pylist()
    rep = {r["code5"]: shapely.Point(*FWD.transform(r["rep_lon"], r["rep_lat"])) for r in adm
           if r["rep_lon"] is not None}
    prep = {r["pref"]: shapely.Point(*FWD.transform(r["rep_lon"], r["rep_lat"]))
            for r in pq.read_table(PREFS, columns=["pref", "rep_lon", "rep_lat"]).to_pylist()}
    for r in rows:
        r["geom"] = proj(shapely.from_wkb(r["wkb"]))
    ward_parent = {}
    designated = set()
    # 区の親: 同じ県で、区の名前が「市名+区名」で始まる市
    munis = [r for r in rows if r["level"] == "muni"]
    for w in (r for r in rows if r["level"] == "ward"):
        for m in munis:
            if m["pref"] == w["pref"] and w["name"].startswith(m["name"]) and w["name"] != m["name"]:
                ward_parent[w["code5"]] = m["code5"]
                designated.add(m["code5"])
                break
    print("wards", len(ward_parent), "designated", len(designated))

    # 市区町村の段
    u_muni = [dict(code5=r["code5"], name=r["name"], pref=r["pref"], geom=r["geom"], rep=rep.get(r["code5"]),
                   analyse=r["level"] == "muni") for r in rows if r["level"] in ("muni", "unassigned")]
    parts = analyse(u_muni, "muni")
    print("muni parts", len(parts), flush=True)
    # 区の段: 区と、政令市でない市町村を並べる
    u_ward = [dict(code5=r["code5"], name=r["name"], pref=r["pref"], geom=r["geom"], rep=rep.get(r["code5"]),
                   analyse=r["level"] == "ward") for r in rows
              if r["level"] in ("ward", "unassigned") or (r["level"] == "muni" and r["code5"] not in designated)]
    wparts = analyse(u_ward, "ward")
    print("ward parts", len(wparts), flush=True)
    # 都道府県の段
    bypref = collections.defaultdict(list)
    for r in rows:
        if r["level"] in ("muni", "unassigned"):
            bypref[r["pref"]].append(r["geom"])
    u_pref = []
    for p, gs in bypref.items():
        try:
            g = shapely.coverage_union_all(gs)
        except shapely.errors.GEOSException:
            g = shapely.union_all(gs)
        u_pref.append(dict(code5="", name="", pref=p, geom=g, analyse=True, rep=prep[p]))
        print("pref union", p, flush=True)
    pparts = analyse(u_pref, "pref", neighbours=u_muni)
    print("pref parts", len(pparts), flush=True)

    allp = parts + wparts + pparts

    def level_of_code(c5):
        ks = []
        if c5 in ward_parent:
            ks.append(("ward", c5))
            ks.append(("muni", ward_parent[c5]))
        else:
            ks.append(("muni", c5))
        return ks

    add_population(allp, level_of_code)
    pq.write_table(pa.Table.from_pylist(allp), CACHE / "parts.parquet")
    keep = [r for r in allp if r["kind"] != "island"]
    keep.sort(key=lambda r: (r["level"], -r["area_km2"]))
    out = HERE.parent / "research/parts_nonisland.csv"
    cols = ["level", "pref", "name", "code5", "part", "n_parts", "kind", "sep", "sep_land_m",
            "bigger_than_main", "main_is_largest", "area_km2", "main_area_km2",
            "dist_km", "shared_frac", "population", "households", "lon", "lat", "neighbours", "small_areas"]
    with open(out, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(cols)
        for r in keep:
            w.writerow([round(r[c], 5) if isinstance(r[c], float) else r[c] for c in cols])
    print(collections.Counter((r["level"], r["kind"]) for r in allp))


if __name__ == "__main__":
    main()
