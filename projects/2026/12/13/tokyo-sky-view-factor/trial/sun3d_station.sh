#!/usr/bin/env bash
# The winter-solstice day over one station in 3D: PLATEAU++ around the station (pp_scene.py), rendered from above
# with the sun of out/open_sky/<dir>/skylines.npz every 10 minutes (pp_sun3d_blender.py) and the walkway eyes of
# sunlit.npz placed in the image. Frames go to out/sun3d/<dir>/; sun3d.py makes the clip.
# usage: sun3d_station.sh <label as in stations_n02.geojson> [cam az,elev,dist]
set -euo pipefail
T=$(cd "$(dirname "$0")" && pwd)
REPO=$(cd "$T/../../../../../.." && pwd)
LABEL=$1; CAM=${2:-160,50,700}
LIM=(systemd-run --user --scope -q -p MemoryMax=16G -p MemorySwapMax=0 -p CPUQuota=800% --)
W=$(mktemp -d)
read -r DIR LON LAT GZ BOX < <("${LIM[@]}" uv run -q --no-project --with numpy --with pyproj --with shapely \
  --with pillow --with DracoPy python "$T/sun3d_prep.py" "$LABEL" "$W" | tail -1)
OUT=$T/out/sun3d/$DIR
mkdir -p "$OUT"
"${LIM[@]}" blender -b --factory-startup -P "$REPO/packages/pipeline/plateau_inf/pp_scene.py" -- "$W/scene.blend" \
  "$BOX/manifest.json" --origin="$LON,$LAT" --ground-z="$GZ" --centre=0,0 --radius=650 --baked-look --proxy-lift=36.7
"${LIM[@]}" blender -b "$W/scene.blend" -P "$T/pp_sun3d_blender.py" -- "$OUT" "$W/sun.json" "0,0,$GZ" "$CAM" 16 "" "" \
  "$W/eyes.json"
cp "$W/sun.json" "$OUT/sun.json"
rm -rf "$W"
echo "== sun3d $LABEL done =="
