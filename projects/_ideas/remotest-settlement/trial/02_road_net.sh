#!/bin/sh
# 日本の OSM の抽出 (ODbL) から、車の通る公道の階級だけを抜く。
# 使い方: 02_road_net.sh japan.osm.pbf tmp/.cache/remotest-settlement/osm/roads.osm.pbf
# 入れない物: service (敷地の中の道)、track (林道や農道)、path、船。
set -eu
systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
  osmium tags-filter --overwrite -o "$2" "$1" \
  w/highway=motorway,trunk,primary,secondary,tertiary,unclassified,residential,living_street,motorway_link,trunk_link,primary_link,secondary_link,tertiary_link
