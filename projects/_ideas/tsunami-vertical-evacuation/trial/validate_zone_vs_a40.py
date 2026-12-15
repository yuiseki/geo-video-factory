"""PLATEAU の建物に付いた津波浸水深の属性が、浸水想定区域の全体を覆っているかを、国土数値情報 A40 で確かめる。

データ: 国土数値情報 津波浸水想定 A40 (平成 28 年度、県ごとの shp、https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-A40-2023.html)
  を CACHE/a40/<県>/ に展開したもの。CACHE/bldg/<code>.parquet (PLATEAU)。
方法: 建物の中心が A40 の浸水域ポリゴンに入るかを DuckDB spatial で判定し、PLATEAU の属性の有無と突き合わせる。
  「A40 では区域内なのに PLATEAU に属性が無い」建物が多ければ、analyze_refuge_reach.py の
  「区域の外」(属性の無い建物) は区域の外ではなく、距離を短く見積もっていることになる。
使い方:
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    uv run --no-project --with 'duckdb>=1.5.5' python -I validate_zone_vs_a40.py 22212:22 24203:24 ...
"""
import sys
from pathlib import Path

import duckdb

CACHE = Path(__file__).resolve().parents[4] / "tmp/.cache/tsunami-vertical-evacuation"


def main():
    con = duckdb.connect()
    con.execute("install spatial; load spatial")
    loaded = {}
    for arg in sys.argv[1:]:
        code, pref = arg.split(":")
        if pref not in loaded:
            shp = next((CACHE / "a40" / pref).rglob("*.shp"))
            con.execute(f"create or replace table a40_{pref} as select geom from st_read('{shp}')")
            con.execute(f"create index on a40_{pref} using rtree (geom)") if False else None
            loaded[pref] = True
        b = f"{CACHE}/bldg/{code}.parquet"
        con.execute(f"""create or replace temp table bb as select gml_id, tsunami_depth, st_point(lon, lat) g from '{b}'
                        where lon is not null""")
        con.execute(f"""create or replace temp table box as select st_extent_agg(g) e from bb""")
        con.execute(f"""create or replace temp table zz as select a.geom from a40_{pref} a, box where st_intersects(a.geom, box.e)""")
        r = con.execute("""select
              count(*) filter (where inside and tsunami_depth > 0),
              count(*) filter (where inside and (tsunami_depth is null or tsunami_depth <= 0)),
              count(*) filter (where not inside and tsunami_depth > 0),
              count(*) filter (where not inside and (tsunami_depth is null or tsunami_depth <= 0))
            from (select bb.*, exists (select 1 from zz where st_contains(zz.geom, bb.g)) inside from bb)""").fetchall()[0]
        both, a40_only, pl_only, neither = r
        print(code, f"A40 内で属性あり={both} A40 内で属性なし={a40_only} A40 外で属性あり={pl_only} どちらも外={neither}",
              f"A40 内のうち属性ありの割合={both / max(both + a40_only, 1):.2f}", flush=True)


if __name__ == "__main__":
    main()
