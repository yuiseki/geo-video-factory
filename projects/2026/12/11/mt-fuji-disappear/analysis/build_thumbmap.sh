#!/bin/bash
# PLATEAU++ for the whole map-type thumbnail range (analysis/thumbmap-boxes.txt, 28 boxes), one box after another.
# The box dirs it prints go to work/thumbmap-manifests.txt, for analysis/viewshed_map.py --manifests.
# Env: PY (python with the pipeline deps), OVERPASS_URL (self-hosted), GEO_VIDEO_CACHE (optional),
# LIMIT (the host's resource-limit wrapper, e.g. a systemd-run scope; may be empty).
set -e
P=$(cd "$(dirname "$0")/.." && pwd)
cd "$P/../../../../../packages/pipeline"
PY=${PY:-python3}
mkdir -p "$P/work"; : > "$P/work/thumbmap-manifests.txt"
while read -r b; do
  echo "== box $b $(date +%H:%M:%S)"
  out=$($LIMIT "$PY" -m plateau_pp.plateau_pp --bbox="$b" 2>&1 | tail -2)
  echo "$out"
  echo "$out" | grep -o '/.*boxes/[0-9a-f]*' | tail -1 >> "$P/work/thumbmap-manifests.txt"
done < "$P/analysis/thumbmap-boxes.txt"
echo "== done $(date +%H:%M:%S)"
