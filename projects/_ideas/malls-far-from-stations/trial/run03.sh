#!/bin/sh
# リポジトリの根で動かす。第 1 引数は公開データの置き場
systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- python3 -W ignore projects/_ideas/malls-far-from-stations/trial/03_measure.py tmp/.cache/malls-far-from-stations tmp/.cache/lost-rail-cities/n02/N02-25_GML/UTF-8/N02-25_Station.geojson tmp/.cache/farthest-from-expressway/n06/N06-25_GML/UTF-8/N06-25_Joint.geojson "$1/jp-admin-2026-09/data/municipalities.parquet" "$1/estat-census-mesh-500m-2020/data/parquet/T001141.parquet"
