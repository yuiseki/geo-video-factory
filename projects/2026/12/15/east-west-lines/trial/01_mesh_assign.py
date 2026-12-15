"""国勢調査 2020 の 1 km メッシュの人口を、市区町村に割り当てる。

データ:
  - /sata_hdd_24tb/hf_data/__published/estat-census-mesh-2020/data/parquet/T001100.parquet (T001100001 = 人口総数)
  - /sata_hdd_24tb/hf_data/__published/jp-admin-2026-09/data/municipalities.parquet (ward IS NULL の行 = 市町村単位)
方法:
  8 桁のメッシュコードから中心の緯度経度を出し、市町村ポリゴンに点で入れる。
  どのポリゴンにも入らないマス (海岸や湖) は、最も近い市町村に寄せる。
出力: REPO/tmp/.cache/east-west-lines/mesh_muni.parquet (key, lon, lat, pop, pref, city, code5)
使い方:
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    uv run --no-project --with 'duckdb>=1.5.5' python -I trial/01_mesh_assign.py
"""
import duckdb, pathlib
REPO = pathlib.Path('/home/yuiseki/Workspaces/repos/__yuiseki/geo-video-factory')
D = '/sata_hdd_24tb/hf_data/__published'
OUT = REPO / 'tmp/.cache/east-west-lines/mesh_muni.parquet'
c = duckdb.connect()
c.execute("install spatial; load spatial; set threads=2; set memory_limit='3GB'")
c.execute(f"""
create table mesh as
select KEY_CODE as key, try_cast(T001100001 as bigint) as pop,
  (k//10000%100) + 100 + (k//100%10)/8.0 + (k%10)/80.0 + 1/160.0 as lon,
  (k//1000000)/1.5 + (k//1000%10)/12.0 + (k//10%10)/120.0 + 1/240.0 as lat
from (select *, cast(KEY_CODE as bigint) k from '{D}/estat-census-mesh-2020/data/parquet/T001100.parquet')
where try_cast(T001100001 as bigint) > 0
""")
c.execute(f"""create table muni as select code5, pref, city, geometry::GEOMETRY as g
 from '{D}/jp-admin-2026-09/data/municipalities.parquet' where ward is null""")
c.execute("""
create table hit as
select m.key, any_value(u.code5) code5 from mesh m join muni u
 on ST_Intersects(u.g, ST_Point(m.lon, m.lat)) group by m.key
""")
c.execute("""
create table miss as select m.* from mesh m anti join hit h on m.key=h.key
""")
print('miss', c.execute('select count(*), sum(pop) from miss').fetchall())
c.execute("""
create table hit2 as
select key, arg_min(code5, d) code5 from (
 select m.key, u.code5, ST_Distance(u.g, ST_Point(m.lon,m.lat)) d
 from miss m join muni u on ST_DWithin(u.g, ST_Point(m.lon,m.lat), 0.1)) group by key
""")
print('still miss', c.execute('select count(*), sum(pop) from miss anti join hit2 using(key)').fetchall())
c.execute(f"""
copy (select m.key, m.lon, m.lat, m.pop, u.code5, u.pref, u.city
 from mesh m join (select * from hit union all select * from hit2) h using(key)
 join (select distinct code5, pref, city from muni) u using(code5)) to '{OUT}' (format parquet)
""")
print(c.execute(f"select count(*), sum(pop) from '{OUT}'").fetchall())
print(c.execute(f"select pref, sum(pop) from '{OUT}' group by pref order by 2 desc limit 5").fetchall())
