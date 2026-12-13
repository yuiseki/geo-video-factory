import duckdb,sys
OV=sys.argv[1]
c=duckdb.connect('chocho.duckdb'); c.sql("load spatial; set geometry_always_xy=true")
print(c.sql(f"describe select * from '{OV}'").fetchall())
c.sql(f"create or replace table ov_all as select * from '{OV}'")
c.sql("create or replace table ov_raw as select o.* from ov_all o where exists (select 1 from cho where ST_Contains(cho.g, ST_Point(o.lon,o.lat)))")
print('in 23 wards', c.sql("select count(*) from ov_raw").fetchall())
print('piles (identical coords, >=2 rows): coords, rows', c.sql("select count(*), sum(k) from (select printf('%.7f,%.7f',lat,lon) xy, count(*) k from ov_raw group by 1 having count(*)>=2)").fetchall())
print('biggest piles', c.sql("select printf('%.7f,%.7f',lat,lon) xy, count(*) k, list(name)[1:5] from ov_raw group by 1 having count(*)>=3 order by k desc limit 8").fetchall())
c.sql("""create or replace table ov as select *,
 case when regexp_matches(s,'セブン|7-eleven|7-11|seven') then '7'
      when regexp_matches(s,'ファミリーマート|ファミマ|familymart') then 'F'
      when regexp_matches(s,'ローソン|lawson') then 'L'
      when regexp_matches(s,'ミニストップ|ministop') then 'M'
      when regexp_matches(s,'newdays|ニューデイズ') then 'N'
      when regexp_matches(s,'デイリーヤマザキ|daily yamazaki|ヤマザキ') then 'D'
      else 'other' end chain,
 regexp_matches(s,'atm|共同出張所|銀行') is_atm
 from (select *, lower(coalesce(brand,'')||' '||coalesce(name,'')) s from ov_raw)""")
print(c.sql("select chain, is_atm, count(*) from ov group by all order by all").fetchall())
# dedupe: same chain within 25 m -> keep one (greedy by id)
c.sql("create or replace table ovp as select id, chain, name, ST_Point(lon,lat) g, ST_Transform(ST_Point(lon,lat),'EPSG:4326','EPSG:6677') m from (select * from ov where not is_atm)")
c.sql("create or replace table dup as select distinct b.id from ovp a join ovp b on a.chain=b.chain and a.chain<>'other' and a.id<b.id and ST_DWithin(a.m,b.m,25)")
c.sql("create or replace table ovc as select * from ovp where id not in (select id from dup)")
print('after atm', c.sql("select count(*) from ovp").fetchall(), 'after dedupe', c.sql("select count(*) from ovc").fetchall())
# ward compare with uub
c.sql("create or replace table u as select * from read_csv('uub_23ku.tsv',delim='\t',header=false,columns={'ward':'varchar','seven':'int','fami':'int','lawson':'int','x':'int'})")
r=c.sql("""with o as (select cho.ward, count(*) filter (where chain='7') s, count(*) filter (where chain='F') f, count(*) filter (where chain='L') l, count(*) n
 from cho join ovc on ST_Contains(cho.g, ovc.g) group by 1)
 select u.ward, o.s, u.seven, o.f, u.fami, o.l, u.lawson, round(o.s/u.seven,2), round(o.f/u.fami,2), round(o.l/u.lawson,2), o.n from u join o using(ward) order by 1""").fetchall()
for x in r: print(x)
s=[sum(x[i] for x in r) for i in (1,2,3,4,5,6,10)]
print('TOTAL ov7 uub7 ovF uubF ovL uubL ovAll', s, round(s[0]/s[1],2), round(s[2]/s[3],2), round(s[4]/s[5],2))
# per-chocho counts for agreement with OSM
c.sql("create or replace table ovcho as select cho.key, count(ovc.id) n_ov from cho left join ovc on ST_Contains(cho.g, ovc.g) group by 1")
c.sql("copy (select f.*, n_ov from read_csv('feat2.csv') f join ovcho using(key)) to 'feat3.csv'")
print(c.sql("select corr(n_clean, n_ov), sum(n_clean), sum(n_ov) from read_csv('feat3.csv')").fetchall())
