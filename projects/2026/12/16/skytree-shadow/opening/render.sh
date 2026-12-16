#!/usr/bin/env bash
# The 3D layers of the opening, from the repository root's tools, under the host's resource caps.
#   opening/render.sh            # all steps; finished images are skipped (sun3d_blender.py keeps what exists)
# Writes out/work/ (scene, photos, sun), out/sun3d_b/ (the morning past the tower) and out/sun3d_day/ (the day from above).
set -euo pipefail
O=$(cd "$(dirname "$0")" && pwd)
REPO=$(git -C "$O" rev-parse --show-toplevel)
LIM=(systemd-run --user --scope -q -p MemoryMax=24G -p MemorySwapMax=0 -p CPUQuota=800% --)
PY=(uv run -q --no-project --with numpy --with pyproj --with shapely --with pillow --with DracoPy python)
W=$O/out/work
mkdir -p "$W"
cd "$REPO"
TIMES=$(python3 -c "print(','.join(f'{m//60}:{m%60:02d}' for m in range(6*60+52, 9*60+41, 3)))")
read -r LON LAT GZ BOX < <("${LIM[@]}" "${PY[@]}" "$O/prep.py" "$W" 3000 "$TIMES" | tail -1)
[ -f "$O/out/kanto_photo.png" ] || "${LIM[@]}" "${PY[@]}" "$O/kanto_base.py"
[ -f "$W/far.png" ] || "${LIM[@]}" "${PY[@]}" "$O/far_ground.py" "$W"
[ -f "$W/ortho.png" ] || "${LIM[@]}" "${PY[@]}" projects/2026/12/13/tokyo-sky-view-factor/trial/ortho_ground.py "$LON" "$LAT" 4500 "$W/ortho.png" 0.8
[ -f "$W/scene.blend" ] || "${LIM[@]}" blender -b --factory-startup -P packages/pipeline/scene/pp_scene.py -- "$W/scene.blend" \
  "$BOX/manifest.json" --origin="$LON,$LAT" --ground-z="$GZ" --centre=0,0 --radius=3000 --baked-look --proxy-lift=36.7
# the day's sun, every 10 minutes from 8:10 to 15:50
"${PY[@]}" - "$W/sun_day.json" <<'PYEOF'
import datetime as dt, json, sys
sys.path.insert(0, "projects/2026/12/16/skytree-shadow/trial")
import numpy as np
from sun import SKYTREE, sun_series
m, az, alt, app = sun_series(dt.date(2026, 12, 22), *SKYTREE, step_min=1 / 6)
mins = list(range(8 * 60 + 10, 15 * 60 + 51, 10))
json.dump({"az": [float(np.interp(x, m, az)) for x in mins], "el": [float(np.interp(x, m, app)) for x in mins],
           "jst_min": mins}, open(sys.argv[1], "w"))
PYEOF
# the LOD3 Skytree (always rebuilt: it is quick, and the model may have changed)
(cd packages/pipeline && "${LIM[@]}" "${PY[@]}" -m landmarks.tokyo_skytree.build "$W/skytree_lod3.glb")
# its opaque width seen from the morning sun, for the map's visible shadow (compose.py)
(cd packages/pipeline && "${LIM[@]}" "${PY[@]}" - "$W/tower_width_az125.csv" <<'PYEOF'
import sys
import numpy as np
from landmarks.tokyo_skytree import silhouette
hs = np.arange(0, 634.5, 1.0)
op, ou = silhouette.opaque_width(125.0, hs), silhouette.outer_width(125.0, hs)
with open(sys.argv[1], "w") as f:
    f.write("height_m,opaque_m,outline_m\n")
    f.writelines(f"{h:.0f},{a:.3f},{b:.3f}\n" for h, a, b in zip(hs, op, ou))
PYEOF
)
export SUN3D_ORTHO=$W/ortho.png,4500 SUN3D_FAR=$W/far.png,40000
# the morning, 7:25 to 9:40 (indices 11.. of sun.json), from the south-east past the tower
SUN3D_POINTS=$W/points.json "${LIM[@]}" blender -b "$W/scene.blend" -P "$O/sun3d_blender.py" -- "$O/out/sun3d_b" "$W/sun.json" \
  "-900,900,$GZ" "135,24,3300" 64 "$(seq -s, 11 56)"
# the day from above
"${LIM[@]}" blender -b "$W/scene.blend" -P "$O/sun3d_blender.py" -- "$O/out/sun3d_day" "$W/sun_day.json" \
  "0,450,$GZ" "170,60,3000" 32 ""
echo "== render done =="
