"""豪雪地帯の人口の 2020 年から 2025 年の増減を、国勢調査 2025 の市区町村別の速報 (表 1-1-3) で見積もる。

データ
- snow_population.py の出力 out/mesh_cls.parquet (500 m メッシュごとの区分 1 豪雪, 2 特別豪雪)
- 国勢調査 2020 500 m メッシュ T001101 (人口)
- jp-admin-2026-09 municipalities.parquet (メッシュを市区町村に振り分ける。政令市は区)
- 国勢調査 2025 人口等基本集計 表 1-1-3 (0004065882): 2020 年の人口 (組替) と 5 年間の人口増減数
  /sata_hdd_24tb/hf_data/estat-census-basic/data/raw/2026-10-06/tables/original/2025/0004065882/

方法
- 市区町村ごとに、2020 年の人口のうち豪雪地帯 (または特別豪雪地帯) に入るメッシュの割合 share を出す。
- 2025 年の豪雪地帯の人口 = sum(share x 2025 年の市区町村人口)。市区町村の中で増減が一様という仮定。

使い方
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    uv run --no-project --with 'duckdb>=1.5.5' python -I snow_trend.py <REPO>
"""
import sys, json, gzip
import duckdb

REPO = sys.argv[1]
OUT = f"{REPO}/tmp/.cache/snow-country/out"
M500 = "/sata_hdd_24tb/hf_data/__published/estat-census-mesh-500m-2020/data/parquet/T001101.parquet"
MUNI = "/sata_hdd_24tb/hf_data/__published/jp-admin-2026-09/data/municipalities.parquet"
T = "/sata_hdd_24tb/hf_data/estat-census-basic/data/raw/2026-10-06/tables/original/2025/0004065882/data-p0001.json.gz"

vals = json.load(gzip.open(T))["GET_STATS_DATA"]["STATISTICAL_DATA"]["DATA_INF"]["VALUE"]
rows = {}
for v in vals:
    if v["@tab"] in ("2025_03", "2025_34"):
        try:
            rows.setdefault(v["@area"], {})[v["@tab"]] = int(v["$"])
        except ValueError:
            pass
c = duckdb.connect()
c.execute("install spatial; load spatial; set threads=2; set memory_limit='3GB'; set geometry_always_xy = true")
c.execute("create table cen(code varchar, p20 bigint, d bigint)")
c.executemany("insert into cen values (?,?,?)", [(k, r.get("2025_03"), r.get("2025_34")) for k, r in rows.items()])
print("全国 2020", c.execute("select p20, d, p20+d from cen where code='00000'").fetchall())

c.execute(f"""
create table mesh as
with m as (select KEY_CODE::bigint k, coalesce(try_cast(T001101001 as bigint),0) pop from '{M500}' where length(KEY_CODE)=9)
select m.k, pop, coalesce(s.cls, 0) cls,
  (m.k//10000000)/1.5 + (m.k//10000%10)/12 + (m.k//100%10)/120 + ((m.k%10-1)//2)/240 + 1/480 as lat,
  (m.k//100000%100)+100 + (m.k//1000%10)/8 + (m.k//10%10)/80 + ((m.k%10-1)%2)/160 + 1/320 as lon
from m left join '{OUT}/mesh_cls.parquet' s on m.k = s.k where pop > 0
""")
c.execute(f"create table mu as select code5, geometry g from '{MUNI}' m where not (ward is null and exists (select 1 from '{MUNI}' w where w.pref = m.pref and w.city = m.city and w.ward is not null))")
c.execute("""
create table mm as
select m.k, m.pop, m.cls, any_value(u.code5) code5
from mesh m left join mu u on st_intersects(st_point(m.lon, m.lat), u.g) group by all
""")
print("市区町村に入らなかったメッシュの人口", c.execute("select sum(pop) from mm where code5 is null").fetchall())
c.execute("""
create table sh as
select code5, sum(pop) p, sum(pop) filter (where cls>=1) ps, sum(pop) filter (where cls=2) pt from mm where code5 is not null group by 1
""")
r = c.execute("""
select sum(coalesce(ps,0)*1.0/p*cen.p20), sum(coalesce(ps,0)*1.0/p*(cen.p20+cen.d)),
       sum(coalesce(pt,0)*1.0/p*cen.p20), sum(coalesce(pt,0)*1.0/p*(cen.p20+cen.d)),
       count(*), count(cen.code)
from sh left join cen on sh.code5 = cen.code
""").fetchall()[0]
nat = c.execute("select p20, p20+d from cen where code='00000'").fetchall()[0]
print(f"結合 {r[5]}/{r[4]} 市区町村")
print(f"豪雪地帯 2020 {r[0]:,.0f} -> 2025 {r[1]:,.0f} ({(r[1]/r[0]-1)*100:+.2f}%), 全国 {(nat[1]/nat[0]-1)*100:+.2f}%")
print(f"  全国に占める割合 2020 {r[0]/nat[0]*100:.2f}% -> 2025 {r[1]/nat[1]*100:.2f}%")
print(f"特別豪雪 2020 {r[2]:,.0f} -> 2025 {r[3]:,.0f} ({(r[3]/r[2]-1)*100:+.2f}%)")
print(f"豪雪地帯の外 2020 {nat[0]-r[0]:,.0f} -> 2025 {nat[1]-r[1]:,.0f} ({((nat[1]-r[1])/(nat[0]-r[0])-1)*100:+.2f}%)")
