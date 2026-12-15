"""1 km メッシュごとの年齢構成をまとめ、市区町村を割り当てる。

データ
- 国勢調査 2020 の 1 km メッシュ、5 歳階級別人口 T001171 (JGD2000)
  /sata_hdd_24tb/hf_data/__published/estat-census-mesh-2020/data/parquet/T001171.parquet
  「令和2年国勢調査」(総務省統計局) を加工して作成。
- 市区町村の境界 (JGD2000、国勢調査の小地域の合併)
  /sata_hdd_24tb/hf_data/__published/jp-admin-2026-09/data/municipalities.parquet

方法
- HTKSYORI=2 (秘匿されて他のマスに合算された行) を除く。HTKSYORI=1 は合算先で、内訳は合算元を含むので、
  割合の分母は 5 歳階級の合計 (age_sum) にする。
- マスの中心を 8 桁コードから求め、市区町村の多角形 (政令市は区、ward が NULL でない行と
  ward の無い市町村) に点で割り当てる。境界をまたぐマスは中心のある側に入る近似。
- 出力: REPO/tmp/.cache/youngest-town/mesh_age.parquet

使い方
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    uv run --no-project --with 'duckdb>=1.5.5' python -I trial/01_mesh_age.py
"""
import pathlib

import duckdb

HERE = pathlib.Path(__file__).resolve()
REPO = HERE.parents[4]
OUT = REPO / "tmp/.cache/youngest-town/mesh_age.parquet"
MESH = "/sata_hdd_24tb/hf_data/__published/estat-census-mesh-2020/data/parquet/T001171.parquet"
MUNI = "/sata_hdd_24tb/hf_data/__published/jp-admin-2026-09/data/municipalities.parquet"

AGE_COLS = [f"T001171{n:03d}" for n in range(4, 62, 3)]  # 0-4 ... 95+ (19 階級)
MID = [2 + 5 * i for i in range(18)] + [97.5]


def i(c):
    return f"coalesce(try_cast({c} as integer),0)"


con = duckdb.connect()
con.execute("install spatial; load spatial;")
age_sum = " + ".join(i(c) for c in AGE_COLS)
cols = ",\n".join(f"{i(c)} as a{k:02d}" for k, c in enumerate(AGE_COLS))
con.execute(f"""
create table m as
select prefecture, cast(KEY_CODE as bigint) as code, HTKSYORI as flag,
  {i('T001171001')} as pop,
  {cols},
  {age_sum} as age_sum,
  try_cast(T001171064 as double) as mean_age,
  try_cast(T001171065 as double) as median_age
from '{MESH}' where HTKSYORI <> '2'
""")
con.execute("""
create table m2 as select *,
  (code//1000000)/1.5 + (code//1000%10)/12.0 + (code//10%10)/120.0 + 1/240.0 as lat,
  (code//10000%100) + 100 + (code//100%10)/8.0 + (code%10)/80.0 + 1/160.0 as lon
from m
""")
con.execute(f"""
create table muni as select code5, pref, coalesce(city,'') || coalesce(ward,'') as name, geometry
from '{MUNI}' where not (ward is null and geometry_source = 'union of its wards')
""")
con.execute("""
create table out as
select m2.*, u.code5, u.pref, u.name as muni
from m2 left join muni u on st_contains(u.geometry, st_point(m2.lon, m2.lat))
""")
n = con.execute("select count(*), count(code5), sum(pop) from out").fetchall()
print("rows, assigned, pop:", n)
OUT.parent.mkdir(parents=True, exist_ok=True)
con.execute(f"copy out to '{OUT}' (format parquet)")
print("wrote", OUT)
