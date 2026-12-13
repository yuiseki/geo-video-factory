import duckdb,sys
F=sys.argv[1]; P=sys.argv[2]
c=duckdb.connect('chocho.duckdb'); c.sql("load spatial; set geometry_always_xy=true")
# 2019 (pre-COVID) average over 12 months, weekday daytime (11-14h) and holiday daytime
c.sql(f"""create or replace table mesh as select mesh1kmid m,
 avg(population) filter (where dayflag='1' and timezone='0') wday,
 avg(population) filter (where dayflag='0' and timezone='0') hday,
 avg(population) filter (where dayflag='2' and timezone='1') night
 from '{F}' where prefcode='13' and year='2019' group by 1""")
c.sql("""create or replace table meshg as select *, ST_MakeEnvelope(
 cast(substr(m,3,2) as int)+100+cast(substr(m,6,1) as int)/8.0+cast(substr(m,8,1) as int)/80.0,
 cast(substr(m,1,2) as int)/1.5+cast(substr(m,5,1) as int)/12.0+cast(substr(m,7,1) as int)/120.0,
 cast(substr(m,3,2) as int)+100+cast(substr(m,6,1) as int)/8.0+cast(substr(m,8,1) as int)/80.0+1/80.0,
 cast(substr(m,1,2) as int)/1.5+cast(substr(m,5,1) as int)/12.0+cast(substr(m,7,1) as int)/120.0+1/120.0) g from mesh""")
c.sql("""create or replace table dp as select cho.key,
 sum(coalesce(wday,0)*ST_Area(ST_Intersection(cho.g, meshg.g))/ST_Area(meshg.g)) dwday,
 sum(coalesce(hday,0)*ST_Area(ST_Intersection(cho.g, meshg.g))/ST_Area(meshg.g)) dhday,
 sum(coalesce(night,0)*ST_Area(ST_Intersection(cho.g, meshg.g))/ST_Area(meshg.g)) dnight
 from cho join meshg on ST_Intersects(cho.g, meshg.g) group by 1""")
# stores inside railway station areas, and defunct brands
c.sql(f"create or replace table stpoly as select ST_Transform(way,'EPSG:3857','EPSG:4326') g from '{P}/planet_osm_polygon.parquet' where railway in ('station','platform') or public_transport in ('station','platform')")
c.sql("""create or replace table kflag as select kk.osm_id, kk.name, kk.qid, kk.g,
 coalesce(qid='Q11234763',false) or lower(coalesce(name,'')||coalesce(json_extract_string(tags,'$.brand'),'')) like '%newdays%' or exists(select 1 from stpoly s where ST_Contains(s.g,kk.g)) in_station,
 coalesce(qid in ('Q16141064'),false) or coalesce(name,'') similar to '(サンクス|am/pm|ampm|サークルK).*' defunct from kk""")
print(c.sql("select in_station, defunct, count(*) from kflag group by all order by all").fetchall())
c.sql("""create or replace table kc2 as select cho.key, count(k.osm_id) n_clean from cho left join kflag k on ST_Contains(cho.g,k.g) and not k.in_station and not k.defunct group by 1""")
c.sql("copy (select f.*, n_clean, coalesce(dwday,0) dwday, coalesce(dhday,0) dhday, coalesce(dnight,0) dnight from feat f join kc2 using(key) left join dp using(key)) to 'feat2.csv'")
print(c.sql("select count(*), round(sum(dwday)), round(sum(dnight)) from dp").fetchall())
print(c.sql("select round(sum(wday)), round(sum(night)) from meshg where ST_Intersects(g, (select ST_Union_Agg(g) from cho))").fetchall())
