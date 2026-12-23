"""一覧の 1 行ごとに位置を探す。位置を見つけた元 (src) を必ず残す。

元の順: wp (記事の座標) → wd (Wikidata, CC0) → osm (名前の一致、ODbL) → gn (GeoNames, CC BY 4.0)
OSM の抽出 (先に 1 回):
  osmium tags-filter japan-260831.osm.pbf w/aerialway w/disused:aerialway w/abandoned:aerialway w/removed:aerialway w/razed:aerialway
    nwr/landuse=winter_sports nwr/disused:landuse=winter_sports nwr/piste:type 'nwr/name=*スキー*' 'nwr/old_name=*スキー*' ... -o osm/ski.osm.pbf
  osmium export --add-unique-id=type_id -f geojsonseq -o osm/ski.geojsonl osm/ski.osm.pbf
Wikidata: P31/P279* Q130003 (スキー場)、P17 日本 の名前と座標を SPARQL で 1 回取り wd.json に置く。
出力: cache/located.json
"""
import json, re, math, unicodedata, collections, glob
from pathlib import Path
import duckdb
from shapely.geometry import shape
REPO = Path(__file__).resolve().parents[4]
C = REPO / 'tmp/.cache/vanished-ski-resorts'
HF = Path(__import__('os').environ.get('HF_PUBLISHED', '/nonexistent'))   # GeoNames の置き場 (環境変数)


def norm(s):
    s = unicodedata.normalize('NFKC', s or '').lower()
    s = re.sub(r'\(.*?\)', '', s)
    s = re.sub(r'スキー場|スキ-場|ski ?(area|resort)|リゾート|スキーリゾート|スノーパーク|ファミリー|[\s・&「」]', '', s)
    s = re.sub(r'^旧', '', s).replace('ヶ', 'ケ').replace('ヵ', 'カ').replace('が', 'ガ').replace('嶽', '岳').replace('ノ', 'の').replace('ケ', 'ガ')
    s = re.sub(r'^(国設|町営|市営|村営|県営|市民|町民|村民)', '', s)
    return s


def box(p):
    if p.get('lat'): return p['lat'], p['lon']
    m = re.search(r'\{\{(?:Coord|ウィキ座標2段度分秒|ウィキ座標度分秒)\|([^{}]*)', p['head'], re.I)
    if not m: return None
    v = m[1].split('|')
    try:
        n = v.index('N'); e = v.index('E')
        f = lambda a: sum(float(x) / 60 ** i for i, x in enumerate(a))
        return f(v[:n]), f(v[n + 1:e])
    except Exception:
        try: return float(v[0]), float(v[1])
        except Exception: return None


PB = {}


def main():
    rows = json.loads((C / 'wp_rows.json').read_text()); pages = json.loads((C / 'wp_pages.json').read_text())
    idx = collections.defaultdict(list)
    for l in open(C / 'osm/ski.geojsonl'):
        f = json.loads(l.strip('\x1e \n')); p = f['properties']
        if p.get('highway') == 'bus_stop': continue
        g = None
        for k in ('name', 'old_name', 'alt_name', 'name:ja', 'official_name'):
            if p.get(k) and ('スキー' in p[k] or p.get('landuse') == 'winter_sports' or p.get('disused:landuse')):
                g = g or shape(f['geometry']).representative_point()
                for q in p[k].split(';'): idx[norm(q)].append(('osm', g.y, g.x, p[k]))
    for x in json.loads((C / 'wd.json').read_text())['results']['bindings']:
        if 'c' in x and 'l' in x:
            m = re.match(r'Point\(([\d.]+) ([\d.]+)\)', x['c']['value'])
            if m: idx[norm(x['l']['value'])].append(('wd', float(m[2]), float(m[1]), x['l']['value']))
    pq = glob.glob(str(HF / 'geonames/data/parquet/20261001/geoname/*.parquet'))
    if pq:
        c = duckdb.connect(); c.execute("SET memory_limit='3GB'")
        cols = [r[0] for r in c.execute(f"describe select * from read_parquet({pq})").fetchall()]
        alt = pq[0].rsplit('/geoname/')[0] + '/alternate_names.parquet'
        for nm, la, lo in c.execute(f"""select a.alternate_name, g.latitude, g.longitude from read_parquet({pq}) g join read_parquet('{alt}') a using(geonameid)
              where g.country_code='JP' and a.alternate_name like '%スキー%'""").fetchall():
            idx[norm(nm)].append(('gn', la, lo, nm))
    from pref import pref_of
    n = collections.Counter(); out = []
    for i, r in enumerate(rows):
        r['id'] = i
        cand = []
        p = pages.get(r['link'] or '')
        if p and box(p) and (norm(p['title']) == norm(r['name']) or 'スキー' in p['title'] or r['state'] == 'open'):
            cand.append(('wp', *box(p), p['title']))
        names = {norm(r['name'])} | {norm(x) for x in re.findall(r'旧[称名]?[:：・ ]*([^）)→、]+)', r['text'])} | ({norm(p['title'])} if p else set())
        for k in names:
            if len(k) >= 2: cand += idx.get(k, [])
        want = r['pref'] if r['region'] != '北海道' else '北海道'
        cand = [x for x in cand if not want or pref_of(x[1], x[2]) == want]
        cand.sort(key=lambda x: ['wp', 'wd', 'osm', 'gn'].index(x[0]))
        if cand: r.update(src=cand[0][0], lat=cand[0][1], lon=cand[0][2], matched=cand[0][3], n_src=len({x[0] for x in cand}))
        r['spread_km'] = max([111 * math.hypot(a[1] - b[1], (a[2] - b[2]) * .8) for a in cand for b in cand] or [0])
        n[r['state'], r.get('src')] += 1; out.append(r)
    (C / 'located.json').write_text(json.dumps(out, ensure_ascii=False, indent=0)); print(n)
    miss = [f"{r['pref']}:{r['name']}{r['years']}" for r in out if r['state'] == 'closed' and not r.get('src')]
    print(len(miss), ' / '.join(miss))
    print('OPEN miss', ' / '.join(f"{r['pref']}:{r['name']}" for r in out if r['state'] == 'open' and not r.get('src')))
    print('spread>3km', [(r['name'], round(r['spread_km'], 1)) for r in out if r['spread_km'] > 3])


if __name__ == '__main__':
    main()
