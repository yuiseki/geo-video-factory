"""市区町村の境界を、国勢調査 2020 の小地域から陸だけで組み直す。

データ:
  /sata_hdd_24tb/hf_data/__published/estat-boundary-2020/data/parquet/r2ka{01..47}.parquet
  (令和2年国勢調査 小地域境界、e-Stat、CC BY 4.0、JGD2000 経緯度)
  /sata_hdd_24tb/hf_data/__published/jp-admin-2026-09/data/municipalities.parquet
  (区の親の市を引くためだけに使う)

方法:
  - HCODE=8101 (町丁・字) だけを使い、8154 (水面調査区、湖など) は捨てる。
    湖の水面を市町村の陸に数えると、琵琶湖の沖島のような湖の島が
    「別の市町村に囲まれた飛び地」に見えてしまうため。
  - KIGO_D=D1 (7 件) も捨てる。ほかの都府県の飛び地がある場所を、囲む側の県のファイルが
    埋めている面 (KEY_CODE は県の 2 桁だけ、N_KEN と N_CITY に飛び地の持ち主)。残すと
    同じ土地を 2 つの市町村が持つ二重どりになる (練馬区西大泉町と新座市など)。
    KIGO_D=D (323 件) は「この小地域はほかの市区町村に囲まれた飛び地」という国勢調査の
    印で、04_summarise.py の照合に使う。
  - PREF+CITY ごとに shapely.coverage_union_all で溶かす。小地域の境界が被覆として
    きれいでない市町村 (位相エラーが出る) は shapely.union_all に切り替える。
  - 政令市は、区 (level=ward) と、区を溶かした市 (level=muni) の両方を出す。
    東京23区は市町村と同格なので level=muni に入る。
  - 東京都 13199 (CITY_NAME が空、中央防波堤の所属未定地) は level=unassigned。

出力:
  REPO/tmp/.cache/enclaves-of-japan/units.parquet
    code5, name, pref, level (muni|ward|unassigned), wkb (EPSG:4612)

使い方:
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    uv run --no-project --with shapely --with pyarrow python -I 01_build_municipalities.py
"""
import collections
import pathlib

import pyarrow as pa
import pyarrow.parquet as pq
import shapely

SRC = pathlib.Path("/sata_hdd_24tb/hf_data/__published/estat-boundary-2020/data/parquet")
ADMIN = "/sata_hdd_24tb/hf_data/__published/jp-admin-2026-09/data/municipalities.parquet"
OUT = pathlib.Path(__file__).resolve().parents[4] / "tmp/.cache/enclaves-of-japan/units.parquet"


def main():
    adm = pq.read_table(ADMIN, columns=["code5", "pref", "city", "ward"]).to_pylist()
    city_code = {}
    for r in adm:
        if r["ward"] is None:
            city_code[(r["pref"], r["city"])] = r["code5"]
    ward_parent = {}
    for r in adm:
        if r["ward"] is not None:
            ward_parent[r["code5"]] = (city_code[(r["pref"], r["city"])], r["city"])
    # 2020 年の浜松市は 7 区 (22131-22137)。2024 年の再編で台帳から消えたので手で足す。
    for c in range(22131, 22138):
        ward_parent[str(c)] = ("22130", "浜松市")

    rows = []
    parent_parts = collections.defaultdict(list)
    for i in range(1, 48):
        t = pq.read_table(SRC / f"r2ka{i:02d}.parquet",
                          columns=["PREF", "CITY", "PREF_NAME", "CITY_NAME", "HCODE", "KIGO_D", "geometry"])
        groups = collections.defaultdict(list)
        names = {}
        for pref, city, pn, cn, h, kd, g in zip(*[t[c].to_pylist() for c in t.column_names]):
            if h != "8101" or kd == "D1":
                continue
            groups[pref + city].append(g)
            names[pref + city] = (pn, cn)
        for code5, gs in groups.items():
            geoms = shapely.from_wkb(gs)
            geoms = shapely.make_valid(geoms)
            try:
                u = shapely.coverage_union_all(geoms)
            except shapely.errors.GEOSException:
                u = shapely.union_all(geoms)
            if not u.is_valid:
                u = shapely.make_valid(u)
            pn, cn = names[code5]
            if cn is None:
                # 13199: 国勢調査 2020 で所属未定の中央防波堤 (江東区と大田区の間)。
                # 隣接の判定には陸として使うが、飛び地の解析には入れない。
                rows.append(dict(code5=code5, name="所属未定地", pref=pn, level="unassigned",
                                 wkb=shapely.to_wkb(u)))
            elif code5 in ward_parent:
                pc, pname = ward_parent[code5]
                rows.append(dict(code5=code5, name=cn, pref=pn, level="ward", wkb=shapely.to_wkb(u)))
                parent_parts[(pc, pname, pn)].append(u)
            else:
                rows.append(dict(code5=code5, name=cn, pref=pn, level="muni", wkb=shapely.to_wkb(u)))
        print(i, len(groups), flush=True)
    for (pc, pname, pn), parts in parent_parts.items():
        u = shapely.union_all(parts)
        if not u.is_valid:
            u = shapely.make_valid(u)
        rows.append(dict(code5=pc, name=pname, pref=pn, level="muni", wkb=shapely.to_wkb(u)))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    pq.write_table(pa.Table.from_pylist(rows), OUT)
    lv = collections.Counter(r["level"] for r in rows)
    print("written", OUT, lv)


if __name__ == "__main__":
    main()
