#!/usr/bin/env bash
# The body's own 3D, from the repository root's tools, under the host's resource caps (finished images are skipped):
#   out/sun3d_eve/   the evening, 15:20 to 16:28 every 2 minutes, from the south-west past the tower (chapter 6)
#   data/model_turntable/  the LOD3 Skytree alone, one slow turn, 240 frames (chapter 8)
# Needs the opening's out/work (scene, photos, sun) and its skytree_lod3.glb: run ../opening/render.sh first.
set -euo pipefail
B=$(cd "$(dirname "$0")" && pwd)
REPO=$(git -C "$B" rev-parse --show-toplevel)
W=$B/../opening/out/work
LIM=(systemd-run --user --scope -q -p MemoryMax=24G -p MemorySwapMax=0 -p CPUQuota=800% --)
PY=(uv run -q --no-project --with numpy python)
cd "$REPO"
GZ=38.63
"${PY[@]}" - "$W/sun_eve.json" <<'PYEOF'
import datetime as dt, json, sys
sys.path.insert(0, "projects/2026/12/16/skytree-shadow/trial")
import numpy as np
from sun import SKYTREE, sun_series
m, az, alt, app = sun_series(dt.date(2026, 12, 22), *SKYTREE, step_min=1 / 6)
mins = list(range(15 * 60 + 20, 16 * 60 + 29, 2))
json.dump({"az": [float(np.interp(x, m, az)) for x in mins], "el": [float(np.interp(x, m, app)) for x in mins],
           "jst_min": mins}, open(sys.argv[1], "w"))
PYEOF
export SUN3D_ORTHO=$W/ortho.png,4500 SUN3D_FAR=$W/far.png,40000 SUN3D_GROUND=$GZ
"${LIM[@]}" blender -b "$W/scene.blend" -P "$B/../opening/sun3d_blender.py" -- "$B/out/sun3d_eve" "$W/sun_eve.json" \
  "900,900,$GZ" "225,24,3300" 64 ""
mkdir -p "$B/data/model_turntable"
"${LIM[@]}" blender -b --factory-startup -P "$B/turntable_blender.py" -- "$W/skytree_lod3.glb" "$B/data/model_turntable" 240 24
echo "== render3d done =="
