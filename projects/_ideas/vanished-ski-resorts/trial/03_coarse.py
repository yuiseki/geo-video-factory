"""位置の無い行について、名前の地名の部分を手元の OSM の地名、山、温泉、施設の名前から探す (おおよその位置)。

結果は候補の一覧で、1 か所に決まらないものは人が決めて sites_address.csv に書く。
出力: cache/coarse.json
"""
import json, re, os
from pathlib import Path
import duckdb
import sys; sys.path.insert(0, str(Path(__file__).parent))
from pref import pref_of
REPO = Path(__file__).resolve().parents[4]; C = REPO / 'tmp/.cache/vanished-ski-resorts'; HF = os.environ['HF_PUBLISHED']
c = duckdb.connect(); c.execute("LOAD spatial; SET memory_limit='4GB'")
if not (C / 'osm/names.parquet').exists():
    f = HF + '/osm-japan-src-2026-08/data/parquet/planet_osm_'
    sel = 'select name, coalesce(place,"natural",tourism,highway,amenity,leisure) k, ST_Centroid(way) g'
    c.execute(f"copy (select name,k,ST_X(g) x,ST_Y(g) y from ({sel} from '{f}point.parquet' where name is not null union all {sel} from '{f}polygon.parquet' where name is not null) where length(name)<=30) to '{C}/osm/names.parquet' (format parquet)")
import pyarrow.parquet as pq, math, collections
t = pq.read_table(C / 'osm/names.parquet').to_pydict(); N = collections.defaultdict(list)
for a, k, x, y in zip(t['name'], t['k'], t['x'], t['y']):
    if len(a) > 1: N[a[0]].append((a, k, math.degrees(2 * math.atan(math.exp(y / 6378137)) - math.pi / 2), x / 20037508.34 * 180))
mun = {}
for pref, name, x, y in c.execute(f"select pref,name,rep_lon,rep_lat from '{HF}/jp-admin-2026-09/data/municipalities.parquet'").fetchall(): mun.setdefault(pref, []).append((name, y, x))
G = r'スキー場.*|スキー.*|ファミリー|スノー.*|国際|市営|町営|村営|町民|市民|村民|国設|高原.*|温泉.*|公園|市立|リゾート.*|リフト|休暇村・?|国民|「|」|※.*|⇒.*|→.*|\s'
out = {}
for r in json.loads((C / 'located.json').read_text()):
    if r.get('src'): continue
    want = r['pref']; key = re.sub(G, '', r['name']); key = re.sub(r'^.*[市町](?=..)', '', key) or key
    key = key.replace('ヶ', '%').replace('ケ', '%').replace('が', '%')
    if len(key) < 2: key = re.sub(r'スキー場.*', '', r['name'])
    ms = [(m, y, x) for m, y, x in mun.get(want, []) if re.sub(r'^.*郡', '', m)[:-1] in r['text'] and len(m) > 2]
    rx = re.compile('.'.join(map(re.escape, key.split('%')))) if len(key) > 1 else None
    q = [t for t in N[key[0]] if rx.match(t[0])] if rx else []
    q = [t for t in q if pref_of(round(t[2], 4), round(t[3], 4)) == want]
    if ms: q = [t for t in q if min(((t[2] - m[1]) * 111) ** 2 + ((t[3] - m[2]) * 90) ** 2 for m in ms) < 25 ** 2]
    cl = []
    for t in sorted(q, key=lambda t: ('スキ' not in t[0], (t[1] or 'z') not in ('peak', 'village', 'hamlet', 'locality', 'hot_spring', 'neighbourhood', 'quarter'), len(t[0]))):
        for g in cl:
            if ((t[2] - g['y']) * 111) ** 2 + ((t[3] - g['x']) * 90) ** 2 < 36: g['n'] += 1; break
        else: cl.append(dict(y=round(t[2], 4), x=round(t[3], 4), name=t[0], k=t[1], n=1))
    out[r['id']] = dict(name=r['name'], pref=want, state=r['state'], key=key, mun=[m[0] for m in ms], years=r['years'], cl=cl[:5], nc=len(cl))
(C / 'coarse.json').write_text(json.dumps(out, ensure_ascii=False, indent=0))
for s in ('closed', 'open'):
    v = [o for o in out.values() if o['state'] == s]; print(s, len(v), 'none', sum(o['nc'] == 0 for o in v), 'one', sum(o['nc'] == 1 for o in v))
for i, o in out.items():
    if o['state'] == 'closed': print(i, o['pref'][:3], o['name'], o['years'][:1], ''.join(o['mun']), '|', ' '.join(f"{g['name']}/{g['k']}@{g['y']},{g['x']}x{g['n']}" for g in o['cl'][:3]), o['nc'])
