#!/bin/bash
# For each slope in thumbnail/slopes.json: the viewshed toward Fuji's summit around the slope, with and without
# buildings (analysis/viewshed_map.py on a small grid: the slope +-600 m, and 3.2 km toward Fuji).
# Env: PY, LIMIT as in build_thumbmap.sh. Needs work/all-manifests.txt (thumbmap and slope boxes).
set -e
P=$(cd "$(dirname "$0")/.." && pwd); cd "$P"
PY=${PY:-python3}
"$PY" - <<'PYEOF' > work/slope-grids.txt
import json
d = json.load(open('thumbnail/slopes.json'))
for i, s in enumerate(d['slopes']):
    lo, la = s['at']
    print(i, f'{lo-0.042:.4f},{la-0.020:.4f},{lo+0.0066:.4f},{la+0.0054:.4f}', f'{lo-0.006:.4f},{la-0.005:.4f},{lo+0.006:.4f},{la+0.005:.4f}')
PYEOF
while read -r i dsm map; do
  for m in with without; do
    nb=""; [ $m = without ] && nb="--no-buildings"
    echo "== slope $i $m $(date +%H:%M:%S)"
    $LIMIT "$PY" analysis/viewshed_map.py --res=4 --manifests=work/all-manifests.txt --dsm=$dsm --map=$map --out=work/slope-views/$i-$m $nb 2>&1 | tail -1
  done
done < work/slope-grids.txt
echo "== done $(date +%H:%M:%S)"
