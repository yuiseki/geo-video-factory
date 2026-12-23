#!/usr/bin/env bash
# 八木新宮線の計算の下準備。リポジトリの根で実行する。
# 使い方: OSM_PBF=<japan-260831.osm.pbf> bash projects/_ideas/longest-bus-route/trial/01_prepare.sh
# 実データを読むので、メモリと CPU の上限を掛けて流す:
#   systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- env OSM_PBF=... bash .../01_prepare.sh
set -euo pipefail
C=tmp/.cache/longest-bus-route/osm
mkdir -p "$C"
osmium extract -b 135.0,33.4,136.9,34.95 -s complete_ways "$OSM_PBF" -o "$C/kii.pbf" --overwrite
osmium tags-filter "$C/kii.pbf" w/railway=rail,light_rail,subway,abandoned \
  w/highway=motorway,trunk,primary,secondary,tertiary,trunk_link,primary_link,secondary_link,tertiary_link,unclassified,residential,service,living_street \
  -o "$C/net.pbf" --overwrite
osmium export "$C/net.pbf" -f geojsonseq --geometry-types=linestring -a type,id -o "$C/net.geojsonl" --overwrite
