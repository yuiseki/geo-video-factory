"""国土数値情報の行政区域 (N03、2021-01-01 時点) で、02 と同じ飛び地の抜き出しをやり直す。

目的:
  02 は国勢調査 2020 の小地域の境界を溶かして使った。小地域の境界は統計のための線で、
  細かい切れ端を拾いすぎるかもしれない。別の出どころの境界 (N03) で数え直し、
  両方で見つかる飛び地を「確かな飛び地」とする。

データ:
  国土数値情報 行政区域データ N03-20210101 (47 都道府県、GeoJSON、JGD2011)
  https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-N03-2021.html
  REPO/tmp/.cache/enclaves-of-japan/n03/N03-21_XX_210101.geojson に展開しておく
  (dl_n03/ の zip から unzip -j '*.geojson')。

方法:
  - 市区町村ごとに (政令市は区を溶かして市に) まとめ、02_find_exclaves.analyse と
    同じ判定 (役所の代表点の部分が本体、外周の 98% 以上がほかの市町村なら enclave、
    本体との最短の線がほかの市町村の陸を通れば sep=land) をかける。
  - 所属未定地 (N03_007 が空) は隣接の相手としてだけ使う。
  - 都道府県の段は回さない (部分が 10 万を超え、1 時間を超えても終わらなかった)。
  - JGD2011 と JGD2000 の差 (東日本で数十 cm〜数 m) は、ここでの判定 (2 m の太らせと
    20 m の閾値) にはほぼ効かない。

出力:
  REPO/tmp/.cache/enclaves-of-japan/parts_n03.parquet
  (市町村の段だけ。一覧の CSV は 04_summarise.py が出す)

使い方:
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    uv run --no-project --with shapely --with pyarrow --with pyproj python -I 03_n03_exclaves.py
"""
import collections
import csv
import importlib.util
import json
import pathlib

import pyarrow as pa
import pyarrow.parquet as pq
import shapely

HERE = pathlib.Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("fe", HERE / "02_find_exclaves.py")
fe = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fe)

N03 = fe.CACHE / "n03"


def main():
    adm = pq.read_table(fe.ADMIN, columns=["code5", "pref", "city", "ward", "rep_lon", "rep_lat"]).to_pylist()
    rep_by_name = {}
    for r in adm:
        if r["ward"] is None and r["rep_lon"] is not None:
            rep_by_name[(r["pref"], r["city"])] = shapely.Point(*fe.FWD.transform(r["rep_lon"], r["rep_lat"]))
    prep = {r["pref"]: shapely.Point(*fe.FWD.transform(r["rep_lon"], r["rep_lat"]))
            for r in pq.read_table(fe.PREFS, columns=["pref", "rep_lon", "rep_lat"]).to_pylist()}

    groups = collections.defaultdict(list)
    for i in range(1, 48):
        d = json.load(open(N03 / f"N03-21_{i:02d}_210101.geojson"))
        for f in d["features"]:
            p = f["properties"]
            pref, sub, name, code = p["N03_001"], p["N03_003"], p["N03_004"], p["N03_007"]
            if code is None or name is None:
                key = (pref, "所属未定地", "unassigned")
            elif sub and sub.endswith("市"):
                key = (pref, sub, "muni")  # 政令市の区は市にまとめる
            else:
                key = (pref, name, "muni")
            groups[key].append(shapely.geometry.shape(f["geometry"]))
        print("read", i, flush=True)
    units = []
    for (pref, name, lv), gs in groups.items():
        gs = [shapely.make_valid(g) for g in gs]
        try:
            g = shapely.coverage_union_all(gs)
        except shapely.errors.GEOSException:
            g = shapely.union_all(gs, grid_size=1e-7)
        g = shapely.make_valid(g)
        units.append(dict(code5="", name=name, pref=pref, geom=fe.proj(g),
                          analyse=lv == "muni", rep=rep_by_name.get((pref, name))))
    miss = [u["pref"] + u["name"] for u in units if u["analyse"] and u["rep"] is None]
    print("units", len(units), "no rep point", miss)
    parts = fe.analyse(units, "muni")
    # 都道府県の段は、N03 の小さな部分が 10 万を超えて遅すぎるので回さない。
    # 県の飛び地の照合は 04_summarise.py で、N03 の市町村の部分を地点で引いて行う。
    pq.write_table(pa.Table.from_pylist(parts), fe.CACHE / "parts_n03.parquet")
    print(collections.Counter((r["level"], r["kind"], r["sep"]) for r in parts))
    return
    bypref = collections.defaultdict(list)
    for u in units:
        bypref[u["pref"]].append(u["geom"])
    u_pref = []
    for p, gs in bypref.items():
        try:
            g = shapely.coverage_union_all(gs)
        except shapely.errors.GEOSException:
            g = shapely.union_all(gs)
        u_pref.append(dict(code5="", name="", pref=p, geom=g, analyse=True, rep=prep[p]))
    pparts = fe.analyse(u_pref, "pref", neighbours=units)
    allp = parts + pparts
    pq.write_table(pa.Table.from_pylist(allp), fe.CACHE / "parts_n03.parquet")
    keep = sorted([r for r in allp if r["kind"] != "island"], key=lambda r: (r["level"], -r["area_km2"]))
    cols = ["level", "pref", "name", "part", "n_parts", "kind", "sep", "sep_land_m", "bigger_than_main",
            "main_is_largest", "area_km2", "main_area_km2", "dist_km", "shared_frac", "lon", "lat", "neighbours"]
    with open(HERE.parent / "research/parts_n03_nonisland.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(cols)
        for r in keep:
            w.writerow([round(r[c], 5) if isinstance(r[c], float) else r[c] for c in cols])
    print(collections.Counter((r["level"], r["kind"], r["sep"]) for r in allp))


if __name__ == "__main__":
    main()
