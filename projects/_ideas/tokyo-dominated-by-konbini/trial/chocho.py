import duckdb,sys
P,B=sys.argv[1],sys.argv[2]
c=duckdb.connect('chocho.duckdb'); c.sql("install spatial; load spatial; set geometry_always_xy=true")
c.sql(f"""create or replace table cho as select KEY_CODE key, any_value(CITY_NAME) ward, any_value(S_NAME) name,
 max(JINKO::int) pop, sum(AREA::double)/1e6 km2, ST_Union_Agg(ST_GeomFromWKB(geometry)) g
 from '{B}' where CITY between '101' and '123' and HCODE='8101' group by 1""")
SC="shop='convenience'"
SH="(shop is not null and shop<>'convenience') or amenity in ('restaurant','cafe','fast_food','bar','pub','izakaya')"
def pts(where):
    return f"""select osm_id, name, tags, ST_Transform(way,'EPSG:3857','EPSG:4326') g from '{P}/planet_osm_point.parquet' where {where}
 union all select osm_id, name, tags, ST_Transform(ST_Centroid(way),'EPSG:3857','EPSG:4326') from '{P}/planet_osm_polygon.parquet' where {where}"""
Q='$."brand:wikidata"'
c.sql(f"create or replace table kk as select *, json_extract_string(tags,'{Q}') qid from ({pts(SC)})")
c.sql(f"create or replace table shops as {pts(SH)}")
c.sql(f"create or replace table offices as {pts('office is not null')}")
c.sql(f"""create or replace table stations as select ST_Transform(way,'EPSG:3857','EPSG:4326') g, name from '{P}/planet_osm_point.parquet'
 where railway='station' or (public_transport='station' and railway is not null)""")
for t in ['cho','kk','shops','offices','stations']: print(t, c.sql(f"select count(*) from {t}").fetchall())
c.sql("""create or replace table kc as select cho.key, count(kk.osm_id) n,
 count(*) filter (where qid='Q259340') n7, count(*) filter (where qid in ('Q11247682','Q1191685')) nf,
 count(*) filter (where qid in ('Q1557223','Q11323850','Q11350960','Q24866804','Q115868119')) nl
 from cho left join kk on ST_Contains(cho.g, kk.g) group by 1""")
c.sql("create or replace table sc as select cho.key, count(s.osm_id) nshop from cho left join shops s on ST_Contains(cho.g, s.g) group by 1")
c.sql("create or replace table oc as select cho.key, count(o.osm_id) noffice from cho left join offices o on ST_Contains(cho.g, o.g) group by 1")
c.sql("""create or replace table st as select cho.key, min(ST_Distance_Sphere(ST_Centroid(cho.g), s.g)) dsta from cho, stations s group by 1""")
c.sql("""create or replace table feat as select cho.key, ward, name, pop, km2, n, n7, nf, nl, nshop, noffice, dsta,
 ST_Y(ST_Centroid(g)) lat, ST_X(ST_Centroid(g)) lon from cho join kc using(key) join sc using(key) join oc using(key) join st using(key)""")
print(c.sql("select count(*), sum(n), sum(pop) from feat").fetchall())
print('top by count'); [print(x) for x in c.sql("select ward,name,n,n7,nf,nl,pop,round(km2,3) from feat order by n desc limit 12").fetchall()]
print('top by density (n>=3)'); [print(x) for x in c.sql("select ward,name,n,round(km2,3),round(n/km2) d,pop from feat where n>=3 order by d desc limit 12").fetchall()]
print('n distribution'); print(c.sql("select n, count(*) from feat group by 1 order by 1").fetchall())
c.sql("copy feat to 'feat.csv'")
