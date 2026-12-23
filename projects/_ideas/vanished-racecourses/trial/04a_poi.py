"""駅、役所、川、海岸線を osm/poi.osm.pbf から抜いて poi.json にする (04 と 06 の入力)。キャッシュのフォルダで、osmium の入った python3 で実行する。

先に: osmium tags-filter <japan-260831.osm.pbf> n/railway=station nwr/amenity=townhall w/waterway=river,canal w/natural=coastline -o osm/poi.osm.pbf
S = 駅、C = 役所 (支所と出張所も入る)、R = 川の線の点、L = 海岸線の点
"""
import json
import osmium
S, C, R, L = [], [], [], []
class H(osmium.SimpleHandler):
    def node(self, n):
        t = n.tags
        if t.get('railway') == 'station': S.append((n.location.lon, n.location.lat, t.get('name', '')))
        if t.get('amenity') == 'townhall': C.append((n.location.lon, n.location.lat, t.get('name', '')))
    def way(self, w):
        t = w.tags
        try: a = [(n.lon, n.lat) for n in w.nodes]
        except osmium.InvalidLocationError: return
        if not a: return
        if t.get('amenity') == 'townhall': C.append((sum(x for x, _ in a) / len(a), sum(y for _, y in a) / len(a), t.get('name', '')))
        if t.get('waterway'): R.extend(a[::3])
        if t.get('natural') == 'coastline': L.extend(a[::3])
H().apply_file('osm/poi.osm.pbf', locations=True)
json.dump(dict(S=S, C=C, R=R, L=L), open('poi.json', 'w'), ensure_ascii=False)
