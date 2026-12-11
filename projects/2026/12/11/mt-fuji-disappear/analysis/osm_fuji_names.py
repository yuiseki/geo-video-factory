"""Features in Tokyo whose OSM name contains 富士, sorted into kinds.

Usage: OVERPASS_URL=<self-hosted interpreter URL> python analysis/osm_fuji_names.py <out.json>
Writes the classified features to <out.json> and prints a summary. Use a self-hosted Overpass, not a public one.
Chains and companies named after Fuji (富士そば, 富士コンタクト, 富士通 ...) are put in their own kind so they can be left out.
"""
import collections, json, os, re, sys, urllib.parse, urllib.request

Q = '[out:json][timeout:300];area["name"="東京都"]["admin_level"="4"]->.t;nwr["name"~"富士"](area.t);out tags center;'
CHAIN = re.compile(r'富士コンタクト|富士そば|富士通|富士フイルム|富士フィルム|富士ゼロックス|富士銀行|富士薬局|富士電機|富士急|富士重工|富士火災|富士ソフト|富士屋|富士ビル|富士見屋|富士食品|富士産業|富士ネイル')


def kind(t):
    n = t.get('name', '')
    if CHAIN.search(n): return 'chain'
    if t.get('highway') == 'bus_stop' or t.get('public_transport') or t.get('railway'): return 'stop'
    if t.get('highway'): return 'road'
    if t.get('bridge') or t.get('man_made') == 'bridge': return 'bridge'
    if t.get('boundary') or t.get('place'): return 'place'
    if t.get('amenity') == 'place_of_worship' or '富士塚' in n or '浅間' in n: return 'shrine_or_mound'
    if t.get('leisure') in ('park', 'playground', 'garden'): return 'park'
    if t.get('amenity') in ('school', 'kindergarten', 'college', 'university'): return 'school'
    if t.get('shop') or t.get('office') or t.get('craft') or t.get('amenity') in ('restaurant', 'cafe', 'fast_food', 'bar', 'pharmacy', 'bank', 'clinic', 'doctors', 'dentist'): return 'chain'
    if t.get('building'): return 'building'
    return 'other'


def main(out):
    url = os.environ['OVERPASS_URL']
    req = urllib.request.Request(url, data=urllib.parse.urlencode({'data': Q}).encode(), headers={'User-Agent': 'geo-video-factory/0.1'})
    els = json.load(urllib.request.urlopen(req, timeout=400))['elements']
    rows = []
    for e in els:
        c = e.get('center') or {'lon': e.get('lon'), 'lat': e.get('lat')}
        rows.append({'name': e['tags'].get('name'), 'kind': kind(e['tags']), 'osm': f"{e['type']}/{e['id']}", 'lon': c['lon'], 'lat': c['lat']})
    json.dump(rows, open(out, 'w'), ensure_ascii=False, indent=0)
    by = collections.defaultdict(collections.Counter)
    for r in rows: by[r['kind']][r['name']] += 1
    for k, c in sorted(by.items(), key=lambda x: -sum(x[1].values())):
        print(k, sum(c.values()), 'elements', len(c), 'names:', ', '.join(f'{n}({v})' for n, v in c.most_common(15)))


if __name__ == '__main__':
    main(sys.argv[1])
