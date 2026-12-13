import duckdb,sys
P=sys.argv[1]; M=sys.argv[2]
c=duckdb.connect(); c.sql("install spatial; load spatial; set geometry_always_xy=true")
c.sql(f"""create table kk as select json_extract_string(tags,'$."brand:wikidata"') qid, name, ST_Transform(way,'EPSG:3857','EPSG:6677') g from (
 select tags, way, name from '{P}/planet_osm_point.parquet' where shop='convenience'
 union all select tags, ST_Centroid(way), name from '{P}/planet_osm_polygon.parquet' where shop='convenience')""")
c.sql(f"create table w as select name, ST_Transform(way,'EPSG:3857','EPSG:6677') g from '{P}/planet_osm_polygon.parquet' where boundary='administrative' and admin_level='7' and name like '%区'")
# 250m mesh center from KEY_CODE
c.sql(f"""create table m as select KEY_CODE k, try_cast(T001102001 as int) pop,
 (cast(substr(KEY_CODE,1,2) as int)/1.5 + cast(substr(KEY_CODE,5,1) as int)/12.0 + cast(substr(KEY_CODE,7,1) as int)/120.0
   + ((cast(substr(KEY_CODE,9,1) as int)-1)//2)/240.0 + ((cast(substr(KEY_CODE,10,1) as int)-1)//2)/480.0 + 1/960.0) lat,
 (cast(substr(KEY_CODE,3,2) as int)+100 + cast(substr(KEY_CODE,6,1) as int)/8.0 + cast(substr(KEY_CODE,8,1) as int)/80.0
   + ((cast(substr(KEY_CODE,9,1) as int)-1)%2)/160.0 + ((cast(substr(KEY_CODE,10,1) as int)-1)%2)/320.0 + 1/640.0) lon
 from '{M}' where substr(KEY_CODE,1,4) in ('5339','5340','5439','5440') and HTKSYORI='0'""")
c.sql("create table mg as select m.*, w.name ward, ST_Transform(ST_Point(lon,lat),'EPSG:4326','EPSG:6677') g from m join w on ST_Contains(w.g, ST_Transform(ST_Point(lon,lat),'EPSG:4326','EPSG:6677'))")
print('mesh cells in 23 wards', c.sql("select count(*), sum(pop) from mg").fetchall())
c.sql("""create table res as select mg.k, mg.ward, mg.pop, mg.lat, mg.lon,
 (select count(*) from kk where ST_DWithin(kk.g, mg.g, 400)) n400,
 (select count(distinct case when qid='Q259340' then 's' when qid in ('Q11247682','Q1191685') then 'f' when qid in ('Q1557223','Q11323850','Q11350960','Q24866804') then 'l' end) from kk where ST_DWithin(kk.g, mg.g, 400)) brands,
 (select sum(m2.pop) from mg m2 where ST_DWithin(m2.g, mg.g, 400)) pop400
 from mg""")
print('top n400'); [print(x) for x in c.sql("select ward,lat,lon,n400,pop400 from res order by n400 desc limit 12").fetchall()]
print('zero-konbini cells with pop>=500:', c.sql("select count(*), sum(pop) from res where n400=0 and pop>=500").fetchall())
print('top konbini per 1000 residents (pop400>=3000)'); [print(x) for x in c.sql("select ward,lat,lon,n400,pop400, round(1000.0*n400/pop400,2) r from res where pop400>=3000 order by r desc limit 10").fetchall()]
print('median n400 by ward'); [print(x) for x in c.sql("select ward, median(n400), round(avg(n400),1) from res where pop>0 group by 1 order by 2 desc").fetchall()]
c.sql("copy res to 'res.csv'")
