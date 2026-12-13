import duckdb,sys,glob
D=sys.argv[1]
c=duckdb.connect('chocho.duckdb'); c.sql("load spatial; set geometry_always_xy=true")
c.sql(f"""create or replace table atp as select regexp_extract(filename,'([a-z_]+)_jp.geojson',1) sp, * exclude(filename) from ST_Read_Multi('{D}/*.geojson') """) if False else None
parts=[]
for f in sorted(glob.glob(D+'/*.geojson')):
    sp=f.split('/')[-1].replace('.geojson','')
    parts.append(f"select '{sp}' sp, \"brand:wikidata\" qid, branch, geom g from ST_Read('{f}')")
c.sql("create or replace table atp as "+" union all ".join(parts))
print(c.sql("select sp, count(*) from atp group by 1").fetchall())
c.sql("create or replace table atpw as select a.*, cho.ward, cho.key from atp a join cho on ST_Contains(cho.g, a.g)")
print(c.sql("select sp, qid, count(*) from atpw group by all order by all").fetchall())
r=c.sql("""with a as (select ward, count(*) filter (where sp='seven_eleven_jp') s, count(*) filter (where sp='familymart_jp') f, count(*) filter (where sp='lawson_jp') l from atpw group by 1)
 select u.ward, a.s, u.seven, a.f, u.fami, a.l, u.lawson from u join a using(ward) order by 1""").fetchall()
for x in r: print(x)
s=[sum(x[i] for x in r) for i in range(1,7)]; print('TOTAL atp7 uub7 atpF uubF atpL uubL', s)
# per chocho: ATP (big3 + ministop + daily) vs OSM same brands
c.sql("""create or replace table osm_big as select k.* from kflag k where not in_station and not defunct and qid in ('Q259340','Q11247682','Q1191685','Q1557223','Q11323850','Q11350960','Q24866804','Q115868119','Q1038929','Q5209392')""")
c.sql("""create or replace table cmp as select cho.key, cho.ward, cho.name,
 (select count(*) from atpw where atpw.key=cho.key) n_atp,
 (select count(*) from osm_big o where ST_Contains(cho.g,o.g)) n_osm from cho""")
print(c.sql("select sum(n_atp), sum(n_osm), corr(n_atp,n_osm), count(*) filter (where n_atp=n_osm), count(*) from cmp").fetchall())
print('osm>>atp', c.sql("select ward,name,n_atp,n_osm from cmp order by n_osm-n_atp desc limit 6").fetchall())
print('atp>>osm', c.sql("select ward,name,n_atp,n_osm from cmp order by n_atp-n_osm desc limit 6").fetchall())
