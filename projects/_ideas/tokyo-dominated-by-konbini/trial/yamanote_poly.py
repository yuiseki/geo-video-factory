import duckdb,sys
# Konbini within 200 m / 400 m of each Yamanote line station polygon.
# Station polygon = convex hull of the JR East station segments of 国土数値情報 N02 (鉄道) with the station's name
# that lie within 50 m of the OSM 山手線 track. 京葉線 is dropped: its platform at 東京 is deep underground and only crosses the track in plan. Run after yamanote200.py (tables yn, ytrack, st6677).
# Args: N02 Station.geojson (UTF-8).
F=sys.argv[1]
c=duckdb.connect('chocho.duckdb'); c.sql("load spatial; set geometry_always_xy=true")
c.sql(f"""create or replace table n02 as select N02_003 line, N02_004 op, N02_005 name, ST_Transform(geom,'EPSG:6668','EPSG:6677') g
 from ST_Read('{F}') where N02_004='東日本旅客鉄道'""")
c.sql("""create or replace table ypoly as select y.ord, y.name, count(*) nseg, string_agg(distinct n.line,',') lines,
 ST_ConvexHull(ST_Union_Agg(n.g)) g from yn y join n02 n on n.name=y.name and ST_DWithin(n.g,(select g from ytrack),50) and n.line<>'京葉線' group by 1,2""")
print('stations', c.sql("select count(*) from ypoly").fetchall(), 'missing', c.sql("select name from yn anti join ypoly using(ord)").fetchall())
r=c.sql("""select p.ord, p.name, p.lines, round(ST_Area(ST_Buffer(p.g,200))/1e4) ha200,
  count(*) filter (where k.src='atp' and ST_DWithin(k.g,p.g,200)) atp200,
  count(*) filter (where k.src='atp' and ST_DWithin(k.g,p.g,400)) atp400,
  count(*) filter (where k.src='osm' and k.brand ilike '%newdays%' and ST_DWithin(k.g,p.g,200)) newdays200
 from ypoly p left join st6677 k on ST_DWithin(k.g,p.g,400) group by 1,2,3,4 order by atp200 desc, atp400 desc""").fetchall()
print('ord name lines ha200 atp200 atp400 newdays200')
for x in r: print(*x)
c.sql("copy (select ord,name,lines,ST_AsText(ST_Transform(g,'EPSG:6677','EPSG:4326')) wkt from ypoly order by 1) to 'ypoly.csv'")
