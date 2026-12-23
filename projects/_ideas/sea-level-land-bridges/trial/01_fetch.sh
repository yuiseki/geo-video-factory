#!/bin/sh
# GEBCO_2026 の標高の格子と種類の格子 (TID) を、日本のまわりだけ切り出す。
# 利用条件: GEBCO Grid は public domain。出典の表示が条件。研究の節は research/findings.md
# 使い方: リポジトリの根で  sh projects/_ideas/sea-level-land-bridges/trial/01_fetch.sh
# 続けて 02 から 06 を番号順に、次の上限を付けて実行する (出力は trial/out/)
#   systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- python3 -I <スクリプト>
set -eu
OUT=tmp/.cache/sea-level-land-bridges/gebco
B=/vsicurl/https://dap.ceda.ac.uk/bodc/gebco/global/gebco_2026
T=n90.0_s0.0_w90.0_e180.0_geotiff.tif
mkdir -p "$OUT"
run() { systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- "$@"; }
run gdal_translate -q -projwin 117 55 155 21 -co COMPRESS=DEFLATE -co TILED=YES "$B/type_identifier_grid/geotiff/gebco_2026_tid_$T" "$OUT/tid.tif"
run gdal_translate -q -projwin 117 55 155 21 -co COMPRESS=DEFLATE -co TILED=YES "$B/ice_surface_elevation/geotiff/gebco_2026_$T" "$OUT/elev.tif"
