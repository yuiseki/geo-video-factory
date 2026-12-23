#!/usr/bin/env bash
# 歴史的行政区域データセットβ版 (Geoshape、CODH) の TopoJSON を、使う年だけ、1 つずつ取る。
# 使い方 (リポジトリの直下で): bash projects/_ideas/towns-that-changed-prefecture/trial/00_fetch.sh
set -euo pipefail
D=tmp/.cache/towns-that-changed-prefecture/topo; mkdir -p "$D"
for y in 19201231 19251231 19541231 19571231 19551001 19621231 20230101; do
  [ -s "$D/$y.json" ] && continue
  curl -sfL -A 'Mozilla/5.0' -o "$D/$y.json" "https://geoshape.ex.nii.ac.jp/city/topojson/$y/jp_city.h.topojson"
  sleep 3
done
