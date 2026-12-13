#!/usr/bin/env bash
# The composed south panorama of a station's first pick: point cloud colours (pc_panorama.py), PLATEAU++ rendered
# from the same eye in Blender (pp_panorama_blender.py, on the CPU), and the two put together (compose_panorama.py).
# usage: panorama.sh <pc_dir> <label>      (out/open_sky/<label>/picks.json and skylines.npz must exist)
set -euo pipefail
T=$(cd "$(dirname "$0")" && pwd)
REPO=$(cd "$T/../../../../../.." && pwd)
PC=$1; LABEL=$2
OUT=$T/out/open_sky/$LABEL
LIM=(systemd-run --user --scope -q -p MemoryMax=16G -p MemorySwapMax=0 -p CPUQuota=800% --)
"${LIM[@]}" uv run -q --no-project --with laspy --with numpy --with scipy --with pyproj python "$T/pc_panorama.py" "$PC" "$LABEL"
read -r LON LAT EYE < <(python3 -c "
import json, numpy as np
p = json.load(open('$OUT/picks.json'))[0]
print(p['lon'], p['lat'], float(np.load('$OUT/panorama_rgba.npz')['eye_z']) + 36.7)")   # orthometric to ellipsoid (GEOID_M)
BOX=$("${LIM[@]}" uv run -q --no-project --with numpy --with pyproj --with shapely --with pillow --with DracoPy python -c "
import sys; sys.path[:0] = ['$T', '$REPO/packages/pipeline']
import svf_trial as tr
from buildings import plateau_pp
print(plateau_pp.cached(tr.bbox_around($LON, $LAT, 400)))" | tail -1)
BLEND=$(mktemp -d)/scene.blend
"${LIM[@]}" blender -b --factory-startup -P "$REPO/packages/pipeline/plateau_inf/pp_scene.py" -- "$BLEND" "$BOX/manifest.json" \
  --origin="$LON,$LAT" --ground-z="$(python3 -c "print($EYE - 1.5)")" --centre=0,0 --radius=350 --baked-look --proxy-lift=36.7
"${LIM[@]}" blender -b "$BLEND" -P "$T/pp_panorama_blender.py" -- "$OUT/panorama_plateau.png" "$EYE" 16 CPU
python3 "$T/compose_panorama.py" "$LABEL" "$OUT/panorama_plateau.png"
echo "== panorama $LABEL done =="
