import duckdb,sys
# P1: konbini by chain within 200 m and 400 m of each Yamanote station polygon (AllThePlaces), with FamilyMart share,
# rank without FamilyMart, and checks for station-polygon size, station-internal stores and near-duplicates.
# Run after yamanote_poly.py (tables ypoly, atp in chocho.duckdb). Arg: output directory.
OUT=sys.argv[1]
c=duckdb.connect('chocho.duckdb'); c.sql("load spatial; set geometry_always_xy=true")
c.sql("""create or replace table atp6677 as select row_number() over () id, sp, branch,
 case sp when 'familymart_jp' then 'familymart' when 'seven_eleven_jp' then 'seven' when 'lawson_jp' then 'lawson' else 'other' end chain,
 branch like '%トモニー%' tomony, ST_Transform(g,'EPSG:4326','EPSG:6677') g from atp""")
for d in (200,400):
    c.sql(f"""create or replace table p1_{d} as
     with s as (select p.ord, p.name, a.* exclude(g), ST_Distance(a.g,p.g) dist from ypoly p join atp6677 a on ST_DWithin(a.g,p.g,{d}))
     select p.ord, p.name station, {d} buffer_m, round(ST_Area(ST_Buffer(p.g,{d}))/1e4,1) area_ha,
      count(s.id) total, count(s.id) filter (where chain='familymart') familymart, count(s.id) filter (where chain='seven') seven,
      count(s.id) filter (where chain='lawson') lawson, count(s.id) filter (where chain='other') other,
      count(s.id) filter (where tomony) tomony, count(s.id) filter (where dist=0) inside_station_polygon,
      round(100.0*count(s.id) filter (where chain='familymart')/nullif(count(s.id),0),1) familymart_pct,
      count(s.id) filter (where chain<>'familymart') total_wo_familymart
     from ypoly p left join s using(ord) group by all""")
    c.sql(f"""create or replace table p1_{d} as select *, rank() over (order by total desc) rank_total,
      rank() over (order by total_wo_familymart desc) rank_wo_familymart from p1_{d}""")
    c.sql(f"copy (select * exclude(ord) from p1_{d} order by rank_total, ord) to '{OUT}/p1_yamanote_chain_{d}m.csv' (header)")
    print(f'== {d} m'); print('station ha total fami seven lawson other tomony inside fami% wo_fami rank rank_wo_fami')
    for x in c.sql(f"select station,area_ha,total,familymart,seven,lawson,other,tomony,inside_station_polygon,familymart_pct,total_wo_familymart,rank_total,rank_wo_familymart from p1_{d} order by rank_total, ord").fetchall(): print(*x)
# near-duplicates: same chain within 30 m of each other, within 400 m of any station
print('== same-chain pairs within 30 m near stations')
for x in c.sql("""select p.name, a.chain, a.branch, b.branch, round(ST_Distance(a.g,b.g)) m from atp6677 a join atp6677 b on a.id<b.id and a.chain=b.chain and ST_DWithin(a.g,b.g,30)
  join ypoly p on ST_DWithin(a.g,p.g,400) order by p.ord""").fetchall(): print(*x)
c.sql(f"""copy (select p.name station, a.chain, a.branch, a.tomony, round(ST_Distance(a.g,p.g)) dist_m, ST_Transform(a.g,'EPSG:6677','EPSG:4326') geom
  from ypoly p join atp6677 a on ST_DWithin(a.g,p.g,400)) to '{OUT}/p1_yamanote_stores_400m.geojson' with (format gdal, driver 'GeoJSON')""")
c.sql(f"""copy (select name station, lines, ST_Transform(g,'EPSG:6677','EPSG:4326') geom from ypoly) to '{OUT}/yamanote_station_polygons.geojson' with (format gdal, driver 'GeoJSON')""")
