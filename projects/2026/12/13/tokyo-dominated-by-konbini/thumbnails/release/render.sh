#!/usr/bin/env bash
# thumbnails/release/render.sh: render one still of every work/thumbs/*.json (make_shots.py) to out/thumbs/<name>/,
# then put the words on (compose.mjs) and write the JPGs to thumbnails/candidates/ as w1-...jpg to w6-...jpg.
# Only the thumbnails chosen for the YouTube A/B test are copied to the release folder, by hand.
set -euo pipefail
P=$(cd "$(dirname "$0")/../.." && pwd -P)
R=$(cd "$P/../../../../.." && pwd -P)
LIMIT=(systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% --)
cd "$P"
mkdir -p logs
for j in work/thumbs/*.json; do
  name=$(basename "$j" .json)
  rm -rf "out/thumbs/$name"
  flock work/render.lock "${LIMIT[@]}" timeout 300 node "$R/packages/renderer/dist/src/render.js" "$j" --project "$P" \
    --out "out/thumbs/$name" --from 1.9 --to 1.92 --stills 1 > "logs/thumb-$name.log" 2>&1
  echo "$name"
done
"${LIMIT[@]}" node thumbnails/release/compose.mjs "$P" out/thumbs/png
i=1
for f in out/thumbs/png/*.png; do  # a-raised-question.png becomes thumbnails/candidates/w1-raised-question.jpg
  n=$(basename "$f" .png); ffmpeg -v error -y -i "$f" -q:v 2 "thumbnails/candidates/w$i-${n#?-}.jpg"; i=$((i+1))
done
