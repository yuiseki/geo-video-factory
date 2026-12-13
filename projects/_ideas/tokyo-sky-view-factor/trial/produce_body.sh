#!/usr/bin/env bash
# The body's material, one after another (each step already caps its own memory and CPU): the composed panoramas of
# the stations shown by map and panorama, then the 3D solstice day over the major stations and 上野.
# usage: produce_body.sh <pc_dir (lp)>      Logs: logs/body/<step>.log ("exit N" last), logs/body.log ("== body done ==").
set -u
T=$(cd "$(dirname "$0")" && pwd)
PC=$1
mkdir -p "$T/logs/body"; L=$T/logs/body.log; : > "$L"
for s in 有楽町 神田 原宿 日暮里; do
  bash "$T/panorama.sh" "$PC" "$s" > "$T/logs/body/panorama_$s.log" 2>&1; echo "panorama $s exit $?" >> "$L"
done
for s in 渋谷 新橋 東京 新宿 品川 池袋 上野; do
  bash "$T/sun3d_station.sh" "$s" > "$T/logs/body/sun3d_$s.log" 2>&1; echo "sun3d $s exit $?" >> "$L"
done
echo "== body done ==" >> "$L"
