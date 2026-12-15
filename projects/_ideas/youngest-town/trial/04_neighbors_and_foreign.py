"""若いマスと高齢のマスが隣り合う場所と、20 代の多い村の外国人の割合を調べる。

データ
- REPO/tmp/.cache/youngest-town/mesh_age_assigned.parquet (02_rankings.py の出力)
- 国勢調査 2020 1 km メッシュ T001100 (外国人人口 T001100031)
方法
- 隣り合う (上下左右と斜めの 8 近傍) 2 マスがともに人口 300 以上で、平均年齢 (公表値) の差が大きい順。
  隣のマスは中心を 1/120 度、1/80 度ずらした点のコードで求める。
- 市区町村ごとの外国人の割合 (マスの中心で割り当て、02 と同じ近似) を、20 代割合の上位の町村について出す。
- 平均年齢の帯ごとに住む人の数 (人口 300 以上のマスの分布)。

使い方
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    uv run --no-project --with 'duckdb>=1.5.5' python -I trial/04_neighbors_and_foreign.py
"""
import pathlib

import duckdb

REPO = pathlib.Path(__file__).resolve().parents[4]
C = REPO / "tmp/.cache/youngest-town"
T100 = "/sata_hdd_24tb/hf_data/__published/estat-census-mesh-2020/data/parquet/T001100.parquet"
con = duckdb.connect()
con.execute("""
create macro mcode(lat, lon) as (
  cast(floor(lat*1.5) as bigint)*1000000 + (cast(floor(lon) as bigint)-100)*10000
  + cast(floor((lat*1.5 - floor(lat*1.5))*8) as bigint)*1000
  + cast(floor((lon - floor(lon))*8) as bigint)*100
  + cast(floor((lat*120 - floor(lat*1.5)*80 - floor((lat*1.5 - floor(lat*1.5))*8)*10)) as bigint)*10
  + cast(floor((lon*80 - floor(lon)*80 - floor((lon - floor(lon))*8)*10)) as bigint))
""")
con.execute(f"create table m as select * from '{C}/mesh_age_assigned.parquet' where flag='0' and age_sum>=300")
chk = con.execute("select count(*), sum(case when mcode(lat,lon)=code then 1 else 0 end) from m").fetchall()
print("mesh code round-trip:", chk)
con.execute("create table d(dy int, dx int)")
con.execute("insert into d select a, b from range(-1,2) t(a), range(-1,2) s(b) where not (a=0 and b=0)")
rows = con.execute("""
select a.pref, a.muni, round(a.lat,4), round(a.lon,4), a.age_sum, a.mean_age,
       b.muni, round(b.lat,4), round(b.lon,4), b.age_sum, b.mean_age, round(b.mean_age-a.mean_age,1) diff
from m a, d join m b on b.code = mcode(a.lat + d.dy/120.0, a.lon + d.dx/80.0)
where b.mean_age > a.mean_age order by diff desc limit 25
""").fetchall()
print("\n## 隣り合うマスの平均年齢の差 (人口300以上どうし)")
for r in rows:
    print(" ", r)

con.execute(f"""
create table f as select cast(KEY_CODE as bigint) code, try_cast(T001100031 as int) foreign_n
from '{T100}' where HTKSYORI <> '2'
""")
con.execute(f"create table all_m as select * from '{C}/mesh_age_assigned.parquet'")
print("\n## 町村の外国人割合 (20代割合の上位などの確認)")
for r in con.execute("""
select pref, muni, sum(pop) pop, sum(coalesce(foreign_n,0)) fn, round(sum(coalesce(foreign_n,0))/sum(pop)*100,1) pct,
  round(sum(a04+a05)/sum(age_sum)*100,1) tw, round(sum(a00+a01+a02)/sum(age_sum)*100,1) kids
from all_m left join f using(code)
where muni in ('大熊町','占冠村','川上村','南牧村','浪速区','大阪市浪速区','福岡市博多区','豊島区','新宮町','長久手市','御蔵島村')
group by all order by tw desc
""").fetchall():
    print(" ", r)
print("\n## 平均年齢の帯ごとの人口 (人口300以上のマス)")
for r in con.execute("""
select floor(mean_age/5)*5 band, count(*), sum(pop) from m group by 1 order by 1
""").fetchall():
    print(" ", r)
