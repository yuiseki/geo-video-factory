import duckdb,sys
# Konbini within 200 m of each Yamanote line station: from the station point nearest the 山手線 track, and from its platforms.
# Run after chocho.py, daypop.py and atp.py (needs tables atp and kflag in chocho.duckdb). Arg: osm2pgsql parquet dir.
P=sys.argv[1]
c=duckdb.connect('chocho.duckdb'); c.sql("load spatial; set geometry_always_xy=true")
N="東京 有楽町 新橋 浜松町 田町 高輪ゲートウェイ 品川 大崎 五反田 目黒 恵比寿 渋谷 原宿 代々木 新宿 新大久保 高田馬場 目白 池袋 大塚 巣鴨 駒込 田端 西日暮里 日暮里 鶯谷 上野 御徒町 秋葉原 神田".split()
c.sql("create or replace table yn as select unnest(?) name, generate_subscripts(?,1) ord",params=[N,N])
c.sql(f"create or replace table ytrack as select ST_Union_Agg(ST_Transform(way,'EPSG:3857','EPSG:6677')) g from '{P}/planet_osm_line.parquet' where railway='rail' and name like '山手線%'")
c.sql(f"""create or replace table ycand as select y.ord, y.name, p.osm_id, ST_Transform(p.way,'EPSG:3857','EPSG:6677') g
 from yn y join '{P}/planet_osm_point.parquet' p on p.name=y.name where p.railway='station' or p.public_transport='station'""")
c.sql("create or replace table yst as select ord, name, arg_min(g, ST_Distance(g,(select g from ytrack))) g, min(ST_Distance(g,(select g from ytrack))) dtrack from ycand group by 1,2")
print(c.sql("select ord,name,round(dtrack) from yst order by 1").fetchall())
# platforms near the Yamanote track and near the chosen station point
c.sql(f"""create or replace table plat as select ST_Transform(way,'EPSG:3857','EPSG:6677') g from '{P}/planet_osm_line.parquet' where railway='platform' or public_transport='platform'
 union all select ST_Transform(way,'EPSG:3857','EPSG:6677') from '{P}/planet_osm_polygon.parquet' where railway='platform' or public_transport='platform'""")
c.sql("""create or replace table yplat as select s.ord, ST_Union_Agg(p.g) g from yst s join plat p on ST_DWithin(p.g,s.g,350) and ST_DWithin(p.g,(select g from ytrack),12) group by 1""")
# stores: ATP five chains + OSM konbini of other brands (NewDays, Poplar, independents), closed brands excluded
QS="('Q259340','Q11247682','Q1191685','Q1557223','Q11323850','Q11350960','Q24866804','Q115868119','Q1038929','Q5209392')"
c.sql(f"""create or replace table st6677 as
 select 'atp' src, sp brand, ST_Transform(g,'EPSG:4326','EPSG:6677') g from atp
 union all select 'osm', coalesce(name,'(無名)'), ST_Transform(g,'EPSG:4326','EPSG:6677') from kflag where not defunct and (qid is null or qid not in {QS})""")
r=c.sql("""select s.ord, s.name,
  count(*) filter (where k.src='atp' and ST_DWithin(k.g,s.g,200)) atp200,
  count(*) filter (where ST_DWithin(k.g,s.g,200)) all200,
  count(*) filter (where k.src='atp' and ST_DWithin(k.g,s.g,400)) atp400,
  count(*) filter (where k.src='atp' and ST_DWithin(k.g,p.g,200)) atp_plat200,
  count(*) filter (where ST_DWithin(k.g,p.g,200)) all_plat200,
  string_agg(k.brand, ',') filter (where k.src='osm' and ST_DWithin(k.g,s.g,200)) others
 from yst s left join yplat p using(ord) join st6677 k on ST_DWithin(k.g,s.g,900)
 group by 1,2 order by atp400 desc""").fetchall()
for x in r: print(x)
c.sql("copy (select ord,name,ST_AsText(ST_Transform(g,'EPSG:6677','EPSG:4326')) wkt from yst order by 1) to 'yst.csv'")
