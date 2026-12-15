"""Thumbnail background "谷に詰め込んだ": the tinted valley (thumb-bg-valley.json) with every railway and main road drawn on it.

    python3 make_crammed_shot.py   # reads out/pointcloud/railways_osm.json and out/osm/roads.json, writes shots/thumb-bg-crammed.json
"""
import json
from pathlib import Path

here = Path(__file__).parent
RAIL = {  # each line in its own operator colour; the colours say "many lines", not which is which
    '山手線': '#9acd32', '山手貨物線': '#00ac9a', 'JR埼京線': '#00ac9a', '東京メトロ銀座線': '#f39700',
    '東京メトロ半蔵門線': '#8f76d6', '東京メトロ副都心線': '#9c5e31', '東京メトロ千代田線': '#00bb85',
    '東急東横線': '#da0442', '東急田園都市線': '#20a288', '京王電鉄井の頭線': '#b46ad1',
}
shot = json.loads((here / 'shots/thumb-bg-valley.json').read_text())
overlays = []
for w in json.loads((here / 'out/osm/roads.json').read_text())['elements']:
    hw = w['tags'].get('highway')
    coords = [[p['lon'], p['lat']] for p in w['geometry']]
    if hw == 'footway':
        overlays.append({'type': 'line', 'coords': coords, 'color': '#ff6ec7', 'width': 5})
    else:
        overlays.append({'type': 'line', 'coords': coords, 'color': '#ffffff', 'width': 8 if hw == 'motorway' else 6})
for w in json.loads((here / 'out/pointcloud/railways_osm.json').read_text())['elements']:
    colour = RAIL.get(w.get('tags', {}).get('name'))
    if colour and 'geometry' in w:
        overlays.append({'type': 'line', 'coords': [[p['lon'], p['lat']] for p in w['geometry']], 'color': colour, 'width': 7})
shot["shots"][0]["overlays"] = overlays
shot["shots"][0]["from"] = shot["shots"][0]["to"] = {"center": [139.7020, 35.6585], "zoom": 16.35, "pitch": 64, "bearing": 15}
for o in overlays: o["width"] = round(o["width"] * 1.6)
(here / 'shots/thumb-bg-crammed.json').write_text(json.dumps(shot, ensure_ascii=False, indent=1))
print(len(overlays), 'lines')
