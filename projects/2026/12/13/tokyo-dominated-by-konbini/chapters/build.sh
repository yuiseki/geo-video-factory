#!/usr/bin/env bash
# chapters/build.sh N [stills]: build chapter N's shot JSON (chapters/chNN.py), render it, and copy the video to
# chapters/candidates/chNN.mp4, the place to watch. With "stills", render one frame every 2 s instead (no mp4) and
# copy the contact sheet to chapters/candidates/chNN-stills.jpg, for a quick look at the layout.
# Renders take a lock (work/render.lock), so chapters built at the same time render one after another.
set -euo pipefail
N=$(printf %02d "$1")
P=$(cd "$(dirname "$0")/.." && pwd -P)  # real paths: render.js runs only when argv[1] is its real path
R=$(cd "$P/../../../../.." && pwd -P)
LIMIT=(systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% --)
cd "$P"
"${LIMIT[@]}" uv run -q --with 'duckdb>=1.5.5' python -I "chapters/ch$N.py"
mkdir -p chapters/candidates logs
if [ "${2:-}" = stills ]; then
  rm -rf "out/chapters/ch$N-stills"
  flock work/render.lock "${LIMIT[@]}" node "$R/packages/renderer/dist/src/render.js" "chapters/ch$N.json" --project "$P" \
    --out "out/chapters/ch$N-stills" --stills 2 > "logs/ch$N-stills.log" 2>&1
  cp "out/chapters/ch$N-stills/stills.jpg" "chapters/candidates/ch$N-stills.jpg"
  echo "chapters/candidates/ch$N-stills.jpg"
else
  flock work/render.lock "${LIMIT[@]}" node "$R/packages/renderer/dist/src/render.js" "chapters/ch$N.json" --project "$P" \
    --out "out/chapters/ch$N" > "logs/ch$N.log" 2>&1
  cp "out/chapters/ch$N/ch$N.mp4" "chapters/candidates/ch$N.mp4"
  echo "chapters/candidates/ch$N.mp4"
fi
