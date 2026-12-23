#!/bin/bash
# 青函トンネルの線を OSM から抜き、点の列にする。使い方: bash 00_seikan.sh japan.osm.pbf OUT.json (作業の置き場は OUT と同じ所)
set -e
o=$(dirname "$2"); osmium extract -b 140.1,41.15,140.5,41.55 "$1" -o "$o/seikan.osm.pbf" --overwrite
osmium tags-filter "$o/seikan.osm.pbf" w/railway=rail,construction -o "$o/seikan-rail.osm.pbf" --overwrite
osmium export "$o/seikan-rail.osm.pbf" -f geojsonseq -o "$o/seikan.geojsonl" --overwrite
python3 - "$o/seikan.geojsonl" "$2" <<'P'
import json,sys
L=[json.loads(l.strip('\x1e\n')) for l in open(sys.argv[1])]
L=[f for f in L if f['geometry']['type']=='LineString' and f['properties'].get('tunnel')=='yes']
f=max(L,key=lambda f:abs(f['geometry']['coordinates'][0][1]-f['geometry']['coordinates'][-1][1]));c=sorted(f['geometry']['coordinates'],key=lambda p:p[1])
print(f['properties'],c[0],c[-1],len(c));json.dump(c,open(sys.argv[2],'w'))
P
