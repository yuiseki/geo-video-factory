import duckdb,sys
P=sys.argv[1]
c=duckdb.connect(); c.sql("install spatial; load spatial")
c.sql(f"""create table kk as select *, json_extract_string(tags,'$."brand:wikidata"') qid from (
 select osm_id, name, brand, tags, way from '{P}/planet_osm_point.parquet' where shop='convenience'
 union all select osm_id, name, brand, tags, ST_Centroid(way) from '{P}/planet_osm_polygon.parquet' where shop='convenience')""")
c.sql(f"create table wards as select name, way from '{P}/planet_osm_polygon.parquet' where boundary='administrative' and admin_level='7' and name like '%区'")
c.sql("create table u as select * from read_csv('uub_23ku.tsv',delim='\t',header=false,columns={'ward':'varchar','seven':'int','fami':'int','lawson':'int','total8':'int'})")
r=c.sql("""with o as (select w.name ward,
 sum((qid='Q259340')::int) seven, sum((qid in ('Q11247682','Q1191685'))::int) fami,
 sum((qid in ('Q1557223','Q11323850','Q11350960','Q24866804','Q115868119'))::int) lawson, count(*) allk
 from kk join wards w on ST_Contains(w.way, kk.way) group by 1)
 select u.ward, o.seven, u.seven, o.fami, u.fami, o.lawson, u.lawson, o.allk, u.total8,
  round(o.seven/u.seven,2), round(o.fami/u.fami,2), round(o.lawson/u.lawson,2)
 from u join o using(ward) order by 12""").fetchall()
print('ward osm7 uub7 osmF uubF osmL uubL osmAll uub8 r7 rF rL')
for x in r: print(*x)
s=[sum(x[i] for x in r) for i in range(1,9)]
print('TOTAL',*s, round(s[0]/s[1],2), round(s[2]/s[3],2), round(s[4]/s[5],2))
