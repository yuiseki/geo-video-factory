"""Print each hole with its OSM identity, dropping administrative/historic/region polygons.

Data: trial/out/voids_identity.json (04_identify.py), trial/out/voids_terrain.csv if present.
Usage: python3 -I trial/04b_summarize.py > trial/out/voids_named.txt
"""
import json, csv, os
H = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(f'{H}/out/voids_identity.json'))
ter = {}
if os.path.exists(f'{H}/out/voids_terrain.csv'):
    ter = {r['id']: r for r in csv.DictReader(open(f'{H}/out/voids_terrain.csv'))}
d.sort(key=lambda x: -x['props']['hole_km2'])
for x in d:
    p = x['props']
    keep = []
    for o in x['osm']:
        t = dict(o['tags'])
        if set(t) <= {'boundary', 'place'} and t.get('boundary') not in ('protected_area', 'national_park'):
            continue
        keep.append(f"{o['name']} {t} {o['share']} ({o['osm_area_ha']}ha)")
    tr = ter.get(str(p['id']), {})
    print(f"{p['hole_km2']:.2f}km2 r{p['r_max_m']}m enc{p['enclosure']} cov{p['coverage_band']} edge{int(p['edge'])} {p['circle_lat']},{p['circle_lon']} {tr.get('kind','')}{tr.get('relief_m','')}")
    for k in keep[:5]:
        print('    ', k)
