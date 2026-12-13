#!/usr/bin/env bash
# sun3d_station.sh with the GSI photo on the ground (ortho_ground.py), the colour layer only: the shadows do not change,
# so light_*.png and eyes_px.json are copied from out/sun3d/<dir>/. Writes out/sun3d/<dir>_ortho/.
# With SUN3D_RES=<w>,<h> (another size and camera) every layer is rendered into <dir>_ortho[_g..]_<w>x<h>_<cam>/.
# usage: [SUN3D_ORTHO_GAIN=0.6] [SUN3D_RES=960,1080] sun3d_ortho_trial.sh <label> [half m] [cam az,elev,dist]  (a gain writes <dir>_ortho_g<gain>/)
set -euo pipefail
T=$(cd "$(dirname "$0")" && pwd)
REPO=$(cd "$T/../../../../../.." && pwd)
LABEL=$1; HALF=${2:-900}; CAM=${3:-160,50,700}
LIM=(systemd-run --user --scope -q -p MemoryMax=16G -p MemorySwapMax=0 -p CPUQuota=800% --)
W=$(mktemp -d)
read -r DIR LON LAT GZ BOX < <("${LIM[@]}" uv run -q --no-project --with numpy --with pyproj --with shapely \
  --with pillow --with DracoPy python "$T/sun3d_prep.py" "$LABEL" "$W" | tail -1)
OUT=$T/out/sun3d/${DIR}_ortho${SUN3D_ORTHO_GAIN:+_g$SUN3D_ORTHO_GAIN}${SUN3D_RES:+_${SUN3D_RES/,/x}_${CAM//,/_}}
WHICH=0                 # same camera and size as out/sun3d/<dir>: only the colour layer, the shadows are copied
[ -n "${SUN3D_RES:-}" ] && WHICH=""
mkdir -p "$OUT"
"${LIM[@]}" uv run -q --no-project --with numpy --with pillow python "$T/ortho_ground.py" "$LON" "$LAT" "$HALF" "$W/ortho.png"
"${LIM[@]}" blender -b --factory-startup -P "$REPO/packages/pipeline/plateau_inf/pp_scene.py" -- "$W/scene.blend" \
  "$BOX/manifest.json" --origin="$LON,$LAT" --ground-z="$GZ" --centre=0,0 --radius=650 --baked-look --proxy-lift=36.7
SUN3D_ORTHO="$W/ortho.png,$HALF" "${LIM[@]}" blender -b "$W/scene.blend" -P "$T/pp_sun3d_blender.py" -- "$OUT" \
  "$W/sun.json" "0,0,$GZ" "$CAM" 16 "$WHICH" "" "$W/eyes.json"
cp "$W/ortho.png" "$OUT/ortho_ground.png"
if [ -z "${SUN3D_RES:-}" ]; then
  cp "$T/out/sun3d/$DIR/eyes_px.json" "$OUT/"
  for f in "$T/out/sun3d/$DIR"/light_*.png; do cp --update=none "$f" "$OUT/"; done
fi
rm -rf "$W"
echo "== sun3d ortho $LABEL done =="
