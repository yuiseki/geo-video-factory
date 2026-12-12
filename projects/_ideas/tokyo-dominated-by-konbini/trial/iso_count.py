import duckdb,json,sys
P=sys.argv[1]
c=duckdb.connect(); c.sql("install spatial; load spatial; set geometry_always_xy=true")
g=json.dumps(json.load(open('iso.json'))['features'][0]['geometry'])
c.sql(f"create table kk as select name, ST_Transform(way,'EPSG:3857','EPSG:4326') g from (select name,way from '{P}/planet_osm_point.parquet' where shop='convenience' union all select name,ST_Centroid(way) from '{P}/planet_osm_polygon.parquet' where shop='convenience')")
print(c.sql(f"select count(*), round(ST_Area_Spheroid(ST_GeomFromGeoJSON('{g}'))) from kk where ST_Contains(ST_GeomFromGeoJSON('{g}'), g)").fetchall())
