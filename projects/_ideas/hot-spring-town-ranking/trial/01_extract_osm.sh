#!/bin/bash
# OSM の日本の抽出から、昭和の上位だった温泉街の周り (約 4 km 四方) を切り出す。
# 使い方: リポジトリの一番上で  bash projects/_ideas/hot-spring-town-ranking/trial/01_extract_osm.sh <japan.osm.pbf>
# 必要な物: osmium-tool。出力は tmp/.cache/hot-spring-town-ranking/osm/<名前>.geojson
set -euo pipefail
PBF="$1"; OUT=tmp/.cache/hot-spring-town-ranking/osm; mkdir -p "$OUT"
LIM="systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% --"
python3 - "$OUT" <<'PY'
import json,sys,math
P=dict(beppu=(33.2796,131.5045),hakone=(35.2330,139.1040),atami=(35.0965,139.0735),ito=(34.9720,139.0980),
ibusuki=(31.2290,130.6490),shirahama=(33.6810,135.3450),kinugawa=(36.8260,139.7170),katayamazu=(36.3420,136.3690),
iizaka=(37.8300,140.4500),kusatsu=(36.6228,138.5965),katsuura=(33.6290,135.9430),yugawara=(35.1480,139.0850),
kinosaki=(35.6262,134.8080),gero=(35.8075,137.2420))
json.dump({k:v for k,v in P.items()},open(sys.argv[1]+"/centers.json","w"))
ex=[dict(output=k+".osm.pbf",bbox=[lo-2/(111.32*math.cos(math.radians(la))),la-2/111.0,lo+2/(111.32*math.cos(math.radians(la))),la+2/111.0]) for k,(la,lo) in P.items()]
# 一度に全部を切ると 5 GB の上限を超えるので、2 か所ずつに分ける
for i in range(0,len(ex),2): json.dump(dict(directory=sys.argv[1],extracts=ex[i:i+2]),open(sys.argv[1]+"/cfg%02d.json"%i,"w"))
PY
for c in "$OUT"/cfg[0-9]*.json; do $LIM osmium extract -s complete_ways -c "$c" "$PBF" --overwrite; done
for f in "$OUT"/*.osm.pbf; do
  $LIM osmium export "$f" -f geojson -o "${f%.osm.pbf}.geojson" --overwrite
done
