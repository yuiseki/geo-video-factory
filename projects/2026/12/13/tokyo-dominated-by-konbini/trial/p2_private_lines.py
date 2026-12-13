import duckdb,sys
# P2: FamilyMart share of konbini within 400 m of the stations of Seibu lines vs other private railways (whole lines, all prefectures).
# Station shape = the station segment of 国土数値情報 N02 for that line; stores = AllThePlaces (Tomony counted apart).
# Run after p1_chain_rank.py (table atp6677). Args: N02 Station.geojson, output dir.
F,OUT=sys.argv[1:3]
c=duckdb.connect('chocho.duckdb'); c.sql("load spatial; set geometry_always_xy=true")
LINES=[('西武鉄道','池袋線'),('西武鉄道','新宿線'),('東武鉄道','東上本線'),('東武鉄道','伊勢崎線'),('小田急電鉄','小田原線'),
       ('京王電鉄','京王線'),('東急電鉄','東横線'),('東急電鉄','田園都市線'),('京浜急行電鉄','本線'),('京成電鉄','本線')]
c.sql(f"create or replace table n02all as select N02_004 op, N02_003 line, N02_005 st, ST_Transform(geom,'EPSG:6668','EPSG:6677') g from ST_Read('{F}')")
c.sql("create or replace table lines(op varchar, line varchar)"); c.executemany("insert into lines values (?,?)", LINES)
print(c.sql("select l.op, l.line, count(n.st) from lines l left join n02all n using(op,line) group by all").fetchall())
c.sql("""create or replace table p2st as select n.op, n.line, n.st, a.id, a.chain, a.tomony from n02all n join lines using(op,line)
 join atp6677 a on ST_DWithin(a.g, n.g, 400)""")
c.sql("""create or replace table p2 as select op, line, count(distinct st) stations, count(distinct id) total,
 count(distinct id) filter (where chain='familymart' and not tomony) fami, count(distinct id) filter (where tomony) tomony,
 count(distinct id) filter (where chain='seven') seven, count(distinct id) filter (where chain='lawson') lawson,
 round(100.0*count(distinct id) filter (where chain='familymart' and not tomony)/count(distinct id) filter (where not tomony),1) fami_pct_wo_tomony
 from p2st group by 1,2 order by fami_pct_wo_tomony desc""")
for x in c.sql("select * from p2").fetchall(): print(*x)
c.sql(f"copy p2 to '{OUT}/p2_private_lines_400m.csv' (header)")
# per station on the Seibu lines, to see where the share is high (Tokyo side vs Saitama side)
c.sql(f"""copy (select op, line, st, count(distinct id) total, count(distinct id) filter (where chain='familymart' and not tomony) fami,
 count(distinct id) filter (where tomony) tomony from p2st where op='西武鉄道' group by all order by line, st) to '{OUT}/p2_seibu_stations_400m.csv' (header)""")
