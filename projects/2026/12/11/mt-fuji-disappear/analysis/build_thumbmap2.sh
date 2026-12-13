#!/bin/bash
# PLATEAU++ for the boxes that widen mapA to Shinjuku and Shibuya (analysis/thumbmap2-boxes.txt, from
# analysis/thumbmap2-boxes.py --write), one box after another. A failed box is logged and the rest go on; the
# failed ones are tried once more at the end. The box dirs it prints go to work/thumbmap2-manifests.txt.
# Env: PY (python with the pipeline deps), OVERPASS_URL (self-hosted), GEO_VIDEO_CACHE (optional),
# LIMIT (the host's resource-limit wrapper, e.g. a systemd-run scope; may be empty).
set -e
P=$(cd "$(dirname "$0")/.." && pwd)
BOXES=$P/analysis/thumbmap2-boxes.txt
MANIFESTS=$P/work/thumbmap2-manifests.txt
cd "$P/../../../../../packages/pipeline"
PY=${PY:-python3}
mkdir -p "$P/work"; : > "$MANIFESTS"
build() {
  local b=$1 t0 out dir
  t0=$(date +%s)
  echo "== box $b $(date +%H:%M:%S)"
  out=$($LIMIT "$PY" -m plateau_pp.plateau_pp --bbox="$b" 2>&1 | tail -2) || true
  echo "$out"
  dir=$(echo "$out" | grep -o '/.*boxes/[0-9a-f]*' | tail -1 || true)
  if [ -n "$dir" ] && [ -f "$dir/manifest.json" ]; then
    echo "$dir" >> "$MANIFESTS"
    echo "== ok $b $(( $(date +%s) - t0 ))s"
  else
    echo "== FAILED $b $(( $(date +%s) - t0 ))s"
    return 1
  fi
}
failed=()
while read -r b; do
  [ -n "$b" ] || continue
  build "$b" || failed+=("$b")
done < "$BOXES"
for b in "${failed[@]}"; do
  echo "== retry $b"
  build "$b" || echo "== FAILED again $b"
done
echo "== done $(date +%H:%M:%S)"
