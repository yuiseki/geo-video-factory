import duckdb,sys
P=sys.argv[1]
c=duckdb.connect(); c.sql("install spatial; load spatial")
c.sql(f"""create view k as
 select 'n' kind, osm_id, name, brand, tags, way from '{P}/planet_osm_point.parquet' where shop='convenience'
 union all
 select 'p', osm_id, name, brand, tags, ST_Centroid(way) from '{P}/planet_osm_polygon.parquet' where shop='convenience'""")
print(c.sql("select kind,count(*) from k group by 1").fetchall())
print(c.sql("select tags from k limit 2").fetchall())
c.sql("create table kk as select *, json_extract_string(tags,'$.\"brand:wikidata\"') qid from k")
print(c.sql("select qid, any_value(brand), count(*) n from kk group by 1 order by n desc limit 20").fetchall())
c.sql(f"create table wards as select name, way from '{P}/planet_osm_polygon.parquet' where boundary='administrative' and admin_level='7' and name like '%区'")
print(c.sql("select count(*) from wards").fetchall())
r=c.sql("""select w.name, count(*) n,
 sum((qid='Q259340')::int) seven, sum((qid='Q1557223')::int) lawson, sum((qid='Q11247682')::int) fami,
 sum((qid is null)::int) noqid, round(ST_Area(any_value(w.way))/1e6,1) km2_merc
 from kk join wards w on ST_Contains(w.way, kk.way) group by 1 order by n desc""").fetchall()
for x in r: print(x)
print(sum(x[1] for x in r))
