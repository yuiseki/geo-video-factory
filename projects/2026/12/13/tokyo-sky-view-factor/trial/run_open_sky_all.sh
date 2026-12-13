#!/usr/bin/env bash
# Run open_sky.py on all 30 Yamanote stations, two at a time, each under its own memory cap and log.
# usage: run_open_sky_all.sh <pc_dir (lp)> <meshes_lp tsv> [parallel]
# Logs: logs/<OPEN_SKY_OUT or open_sky>_all/<label>.log ("exit N" last) and logs/<same>_all.log ("== all done ==" at the end).
# OPEN_SKY_DECKS=1 OPEN_SKY_OUT=open_sky_decks puts eyes on pedestrian decks too, into out/open_sky_decks/.
set -u
T=$(cd "$(dirname "$0")" && pwd)
PC=$1; TSV=$2; P=${3:-2}
R=${OPEN_SKY_OUT:-open_sky}_all; export R
mkdir -p "$T/logs/$R"
L=$T/logs/$R.log; : > "$L"
python3 -c "import json;g=json.load(open('$T/stations_n02.geojson'));print('\n'.join(f['properties']['name'] for f in sorted(g['features'],key=lambda f:f['properties']['order'])))" |
  xargs -P "$P" -I{} bash -c '
    s="$1"; o="$0/logs/$R/$s.log"
    OVERPASS_URL=https://overpass.yuiseki.net/api/interpreter timeout 1800 systemd-run --user --scope -q -p MemoryMax=20G -p MemorySwapMax=0 -p CPUQuota=400% -- uv run -q --no-project --with laspy --with numpy --with scipy --with pyproj --with shapely --with matplotlib --with pillow --with DracoPy python "$0/open_sky.py" "'"$PC"'" "'"$TSV"'" "$s" > "$o" 2>&1
    echo "exit $?" >> "$o"; echo "$s exit $(tail -1 "$o" | cut -d" " -f2)"' "$T" {} >> "$L"
echo "== all done ==" >> "$L"
