import duckdb,sys,json,unicodedata,re
# P3: konbini by chain within 200/400/800 m of FamilyMart's former head office (Sunshine 60, 2008-05 to 2019-02)
# and current head office (msb Tamachi 田町ステーションタワーS, 2019-02 onward), with FamilyMart opening dates
# from locationsdb pages (Toshima 13116, Minato 13103) matched by branch name.
# Opening dates are printed only and kept out of the GeoJSON: locationsdb is a commercial database.
# Run after p1_chain_rank.py (table atp6677). Args: osm parquet dir, locationsdb json dir, output dir.
P,LDB,OUT=sys.argv[1:4]
c=duckdb.connect('chocho.duckdb'); c.sql("load spatial; set geometry_always_xy=true")
c.sql(f"""create or replace table hq as
 select 'サンシャイン60 (2008-2019)' hq, ST_Transform(ST_Point(139.7180675,35.729442),'EPSG:4326','EPSG:6677') g
 union all select 'msb Tamachi 田町ステーションタワーS (2019-)', ST_Transform(ST_Centroid(ST_Transform(way,'EPSG:3857','EPSG:4326')),'EPSG:4326','EPSG:6677')
  from '{P}/planet_osm_polygon.parquet' where osm_id=631442240""")
def norm(s): return re.sub(r'[\s　]','',unicodedata.normalize('NFKC',s)).replace('ファミリーマート','')
rows=[]
for f in ('toshima','minato'):
    for name,date,addr in json.load(open(f'{LDB}/{f}.json')): rows.append((norm(name),date,addr))
c.sql("create or replace table ldb(k varchar, opened varchar, addr varchar)"); c.executemany("insert into ldb values (?,?,?)",rows)
c.create_function('norm', norm, ['VARCHAR'], 'VARCHAR')
c.sql("""create or replace table hqs as select h.hq, a.chain, a.branch, a.tomony, round(ST_Distance(a.g,h.g)) dist_m, l.opened, a.g
 from hq h join atp6677 a on ST_DWithin(a.g,h.g,800) left join ldb l on a.chain='familymart' and l.k=norm(a.branch)""")
for d in (200,400,800):
    print(f'== {d} m')
    for x in c.sql(f"""select hq, count(*) total, count(*) filter (where chain='familymart') fami, count(*) filter (where chain='seven') seven,
      count(*) filter (where chain='lawson') lawson, count(*) filter (where chain='other') other,
      round(100.0*count(*) filter (where chain='familymart')/count(*),1) fami_pct from hqs where dist_m<={d} group by 1 order by 1""").fetchall(): print(*x)
print('== FamilyMart within 800 m, opening dates (locationsdb), unmatched shown as None')
for x in c.sql("select hq, dist_m, branch, opened from hqs where chain='familymart' order by hq, dist_m").fetchall(): print(*x)
print('== opened before / after 2019-02 (within 800 m)')
for x in c.sql("select hq, count(*) filter (where opened<'2019/02'), count(*) filter (where opened>='2019/02'), count(*) filter (where opened is null) from hqs where chain='familymart' group by 1").fetchall(): print(*x)
c.sql(f"copy (select * exclude(g, opened), ST_Transform(g,'EPSG:6677','EPSG:4326') geom from hqs) to '{OUT}/p3_head_office_stores_800m.geojson' with (format gdal, driver 'GeoJSON')")
c.sql(f"copy (select hq, ST_Transform(g,'EPSG:6677','EPSG:4326') geom from hq) to '{OUT}/p3_head_offices.geojson' with (format gdal, driver 'GeoJSON')")
