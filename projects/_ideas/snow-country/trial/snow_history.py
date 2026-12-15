"""豪雪地帯の指定の広がり (1963, 1970, 1980, 1990, 2000, 2016) を、面積と「2020 年の人口で数えた住民数」で比べる。

データ
- 国土数値情報 A22 豪雪地帯 各年版 (KsjTmplt-A22-2016.html の年度別の一覧から取得)
  旧版の shp は A22_009 = 区分 ('01' 豪雪, '02' 特別豪雪 と仮定し、出力で確かめる)。
  文字列の列は CP932 で読めないので、区分とジオメトリだけを読む。
- 国勢調査 2020 500 m メッシュ T001101 (snow_population.py と同じ中心点の式)

方法
- 年版ごとに 500 m メッシュの中心点がポリゴンに入るかを数える。人口は 2020 年で固定
  (指定の範囲の広がりだけを見るため。その年の実人口ではない)。

使い方
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    uv run --no-project --with 'duckdb>=1.5.5' python -I snow_history.py <REPO>
"""
import sys, glob
import duckdb

REPO = sys.argv[1]
CACHE = f"{REPO}/tmp/.cache/snow-country"
M500 = "/sata_hdd_24tb/hf_data/__published/estat-census-mesh-500m-2020/data/parquet/T001101.parquet"
c = duckdb.connect()
c.execute("install spatial; load spatial; set threads=2; set memory_limit='3GB'; set geometry_always_xy = true")
c.execute(f"""
create table mesh as
with m as (select KEY_CODE::bigint k, coalesce(try_cast(T001101001 as bigint),0) pop from '{M500}' where length(KEY_CODE)=9)
select k, pop,
  (k//10000000)/1.5 + (k//10000%10)/12 + (k//100%10)/120 + ((k%10-1)//2)/240 + 1/480 as lat,
  (k//100000%100)+100 + (k//1000%10)/8 + (k//10%10)/80 + ((k%10-1)%2)/160 + 1/320 as lon
from m where pop > 0
""")
tot = c.execute("select sum(pop) from mesh").fetchall()[0][0]
for y in ["63", "70", "80", "90", "00"]:
    files = sorted(glob.glob(f"{CACHE}/dl/x{y}/*.shp"))
    u = " union all ".join(f"select A22_009::varchar cls, st_makevalid(geom) geom from st_read('{f}')" for f in files)
    c.execute(f"create or replace table s as {u}")
    cls = c.execute("select cls, count(*) from s group by 1 order by 1").fetchall()
    area = c.execute("select cls, sum(st_area_spheroid(geom))/1e6 from s group by 1 order by 1").fetchall()
    c.execute("create or replace table h as select m.k, m.pop, max(s.cls) cls from mesh m join s on st_intersects(st_point(m.lon,m.lat), s.geom) group by m.k, m.pop")
    pop = c.execute("select cls, sum(pop) from h group by 1 order by 1").fetchall()
    ptot = sum(p for _, p in pop)
    print(f"19{y}" if y != "00" else "2000", "区分", cls, "面積", [(a, round(b)) for a, b in area],
          "2020人口", pop, f"計 {ptot:,} ({ptot/tot*100:.1f}%)")
