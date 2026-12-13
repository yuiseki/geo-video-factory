"""Walking 5-minute reach of every 250 m mesh cell of the 23 wards, from our own Valhalla (never the public one).

    python walk5_iso.py <OSM parquet dir> <T001102.parquet> <out.jsonl> [<Valhalla URL>]

The default URL is the cluster's NodePort on this host; the public valhalla.yuiseki.net sits behind Cloudflare's
bot check, which refuses scripted clients (403), and that check stays on.

One request at a time. Writes one JSON line per cell as it goes (key, ward, pop, lon, lat, and the isochrone
polygon or the error), and skips cells already in <out.jsonl>, so a stopped run picks up where it left off.
Cells are the 2020 census 250 m mesh (estat-census-mesh-250m-2020, T001102) with HTKSYORI='0', centres inside a ward.
"""
import json, sys, time, urllib.request
from pathlib import Path
import duckdb

P, M, OUT = sys.argv[1:4]
URL = (sys.argv[4] if len(sys.argv) > 4 else 'http://127.0.0.1:30113') + '/isochrone'
c = duckdb.connect()
c.sql("load spatial; set geometry_always_xy=true")
c.sql(f"create table w as select name, ST_Transform(way,'EPSG:3857','EPSG:4326') g from '{P}/planet_osm_polygon.parquet' where boundary='administrative' and admin_level='7' and name like '%区'")
# 250 m mesh centre from KEY_CODE (as in trial.py)
c.sql(f"""create table m as select KEY_CODE k, try_cast(T001102001 as int) pop,
 (cast(substr(KEY_CODE,1,2) as int)/1.5 + cast(substr(KEY_CODE,5,1) as int)/12.0 + cast(substr(KEY_CODE,7,1) as int)/120.0
   + ((cast(substr(KEY_CODE,9,1) as int)-1)//2)/240.0 + ((cast(substr(KEY_CODE,10,1) as int)-1)//2)/480.0 + 1/960.0) lat,
 (cast(substr(KEY_CODE,3,2) as int)+100 + cast(substr(KEY_CODE,6,1) as int)/8.0 + cast(substr(KEY_CODE,8,1) as int)/80.0
   + ((cast(substr(KEY_CODE,9,1) as int)-1)%2)/160.0 + ((cast(substr(KEY_CODE,10,1) as int)-1)%2)/320.0 + 1/640.0) lon
 from '{M}' where substr(KEY_CODE,1,4) in ('5339','5340','5439','5440') and HTKSYORI='0'""")
cells = c.sql("select m.k, w.name, m.pop, round(m.lon,6), round(m.lat,6) from m join w on ST_Contains(w.g, ST_Point(m.lon,m.lat)) order by m.k").fetchall()
done = set()
if Path(OUT).exists():
    done = {json.loads(l)['key'] for l in open(OUT, encoding='utf-8') if l.strip()}
print('cells', len(cells), 'done', len(done), flush=True)
with open(OUT, 'a', encoding='utf-8') as f:
    for i, (k, ward, pop, lon, lat) in enumerate(cells):
        if k in done:
            continue
        body = json.dumps({'locations': [{'lat': lat, 'lon': lon}], 'costing': 'pedestrian', 'contours': [{'time': 5}], 'polygons': True}).encode()
        row = {'key': k, 'ward': ward, 'pop': pop, 'lon': lon, 'lat': lat}
        try:
            r = json.loads(urllib.request.urlopen(urllib.request.Request(URL, data=body, headers={'Content-Type': 'application/json'}), timeout=30).read())
            row['iso'] = r['features'][0]['geometry']
        except Exception as e:  # e.g. a centre in a river or the palace grounds with no walkable edge nearby
            row['error'] = str(e)[:200]
        f.write(json.dumps(row, ensure_ascii=False) + '\n')
        f.flush()
        if i % 500 == 0:
            print(i, len(cells), flush=True)
print('== done ==', flush=True)
