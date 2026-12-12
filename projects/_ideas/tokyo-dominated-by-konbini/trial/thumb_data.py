import duckdb,json,sys
# Data for the thumbnail candidates (thumbs.mjs): background map layers from the frozen OSM of the 23 wards, the 200 m
# buffer of the station polygon, AllThePlaces stores, the 山手線 track and station counts. Coordinates are metres in
# EPSG:6677, relative to each view's centre, with y pointing north.
# Run after p1_chain_rank.py (tables ypoly, atp6677 in chocho.duckdb). Args: OSM parquet directory, output JSON.
P,OUT=sys.argv[1:3]
c=duckdb.connect('chocho.duckdb'); c.sql("load spatial; set geometry_always_xy=true")
def osm(t): return f"(select *, ST_Transform(way,'EPSG:3857','EPSG:6677') g from '{P}/planet_osm_{t}.parquet')"
def coords(geom_sql, cx, cy, where='true', src=None):
    rows=c.sql(f"select ST_AsGeoJSON(ST_SimplifyPreserveTopology(ST_Translate({geom_sql},{-cx},{-cy}),1.5)) from {src} where {where}").fetchall()
    out=[]
    for (j,) in rows:
        if j is None: continue
        g=json.loads(j)
        def rnd(a): return [[round(x),round(y)] for x,y in a]
        t=g['type']
        if t=='LineString': out.append(rnd(g['coordinates']))
        elif t=='MultiLineString': out+= [rnd(a) for a in g['coordinates']]
        elif t=='Polygon': out+= [rnd(a) for a in g['coordinates'][:1]]
        elif t=='MultiPolygon': out+= [rnd(p[0]) for p in g['coordinates']]
    return out
def view(name, cx, cy, r):
    box=f"ST_Intersects(g, ST_MakeEnvelope({cx-r},{cy-r},{cx+r},{cy+r}))"
    clip=f"ST_Intersection(g, ST_MakeEnvelope({cx-r},{cy-r},{cx+r},{cy+r}))"
    v={'name':name}
    v['buildings']=coords(clip,cx,cy,f"building is not null and {box}",osm('polygon'))
    v['water']=coords(clip,cx,cy,f"(\"natural\"='water' or waterway is not null) and {box}",osm('polygon'))
    v['parks']=coords(clip,cx,cy,f"(leisure='park' or landuse='grass') and {box}",osm('polygon'))
    v['major']=coords(clip,cx,cy,f"highway in ('motorway','trunk','primary','secondary') and {box}",osm('line'))
    v['minor']=coords(clip,cx,cy,f"highway in ('tertiary','residential','unclassified','living_street','pedestrian') and {box}",osm('line'))
    v['rail']=coords(clip,cx,cy,f"railway='rail' and coalesce(tunnel,'no')='no' and {box}",osm('line'))
    return v
cent=lambda st: c.sql(f"select ST_X(ST_Centroid(g)), ST_Y(ST_Centroid(g)) from ypoly where name='{st}'").fetchall()[0]
data={'views':{}}
for st in ('池袋','田町'):
    cx,cy=cent(st); v=view(st,cx,cy,900)
    v['buffer200']=coords("ST_Buffer(g,200)",cx,cy,f"name='{st}'","ypoly")
    v['station']=coords("ST_Buffer(g,0.5)",cx,cy,f"name='{st}'","ypoly")
    v['stores']=[dict(chain=ch,tomony=t,x=round(x-cx),y=round(y-cy),in200=bool(i)) for ch,t,x,y,i in c.sql(f"""
      select a.chain, a.tomony, ST_X(a.g), ST_Y(a.g), ST_DWithin(a.g,p.g,200) from atp6677 a, ypoly p
      where p.name='{st}' and ST_DWithin(a.g,p.g,600)""").fetchall()]
    data['views'][st]=v
# head offices: Sunshine 60 (Sky Circus point) and msb Tamachi S (OSM polygon 631442240), stores within 800 m
for key,sql in (('sunshine',"select ST_X(g),ST_Y(g) from (select ST_Transform(ST_Point(139.7180675,35.729442),'EPSG:4326','EPSG:6677') g)"),
                ('msb',f"select ST_X(ST_Centroid(g)),ST_Y(ST_Centroid(g)) from {osm('polygon')} where osm_id=631442240")):
    cx,cy=c.sql(sql).fetchall()[0]; v=view(key,cx,cy,950)
    v['stores']=[dict(chain=ch,x=round(x-cx),y=round(y-cy)) for ch,x,y in c.sql(f"""
      select chain, ST_X(g), ST_Y(g) from atp6677 where ST_DWithin(g, ST_Point({cx},{cy}), 800)""").fetchall()]
    data['views'][key]=v
# the 山手線 loop: track and stations with their 200 m counts (p1_200)
cx,cy=c.sql("select ST_X(ST_Centroid(ST_Collect(list(g)))), ST_Y(ST_Centroid(ST_Collect(list(g)))) from ypoly").fetchall()[0]
data['loop']={'track':coords("g",cx,cy,"name like '山手線%' and railway='rail'",osm('line')),
  'stations':[dict(name=n,x=round(x-cx),y=round(y-cy),total=t,fami=f,wo=w,rank=r,rank_wo=rw) for n,x,y,t,f,w,r,rw in c.sql(f"""
    select p.name, ST_X(ST_Centroid(p.g)), ST_Y(ST_Centroid(p.g)), q.total, q.familymart, q.total_wo_familymart, q.rank_total, q.rank_wo_familymart
    from ypoly p join p1_200 q on q.station=p.name""").fetchall()]}
json.dump(data,open(OUT,'w'),ensure_ascii=False)
print({k:{kk:len(vv) for kk,vv in v.items() if isinstance(vv,list)} for k,v in data['views'].items()}, len(data['loop']['track']), len(data['loop']['stations']))
