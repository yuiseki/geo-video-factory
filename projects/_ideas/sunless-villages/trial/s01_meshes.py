"""有人の 1 km メッシュの一覧と中心座標を作る。

データ: 国勢調査 2020 の 1 km メッシュ (estat-census-mesh-2020, T001100, 人口総数 T001100001)。
方法: 人口が数字で 1 以上のマスを取り、8 桁コードからマスの中心の緯度経度を出す。'*' (秘匿) は 0 とみなし数に入れない (合算先のマスに含まれる)。
出力: REPO/tmp/.cache/sunless-villages/mesh1km.parquet (code, pref, pop, lat, lon)
使い方: systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- uv run --no-project --with 'duckdb>=1.5.5' python -I s01_meshes.py
"""
import duckdb
P = '/sata_hdd_24tb/hf_data/__published/estat-census-mesh-2020/data/parquet/T001100.parquet'
OUT = '/home/yuiseki/Workspaces/repos/__yuiseki/geo-video-factory/tmp/.cache/sunless-villages/mesh1km.parquet'
c = duckdb.connect()
c.execute(f"""
copy (
  select cast(KEY_CODE as bigint) code, prefecture pref, try_cast(T001100001 as int) pop,
    hh::int hh
  from (select *, try_cast(T001100034 as int) hh from '{P}')
  where try_cast(T001100001 as int) > 0
) to '{OUT}.tmp.parquet' (format parquet)""")
c.execute(f"""
copy (select *,
  (code//1000000)/1.5 + (code//1000%10)/12 + (code//10%10)/120 + 1/240 as lat,
  (code//10000%100) + 100 + (code//100%10)/8 + (code%10)/80 + 1/160 as lon
  from '{OUT}.tmp.parquet') to '{OUT}' (format parquet)""")
import os; os.remove(OUT + '.tmp.parquet')
print(c.execute(f"select count(*), sum(pop), min(lat), max(lat), min(lon), max(lon) from '{OUT}'").fetchall())
print(c.execute(f"select sum(try_cast(T001100001 as bigint)) from '{P}'").fetchall())
