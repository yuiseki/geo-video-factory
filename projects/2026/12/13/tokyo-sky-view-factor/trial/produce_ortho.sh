#!/usr/bin/env bash
# The 3D clips with the GSI photo on the ground at 0.6 brightness (chosen 2026-12-13 over grey and full brightness):
# the colour layer per station (sun3d_ortho_trial.sh), then the clip (sun3d.py) into ../scenes/sun3d/<label>.mp4.
# The grey clips are kept in ../scenes/sun3d/grey/.
set -uo pipefail
T=$(cd "$(dirname "$0")" && pwd)
S=$T/../scenes/sun3d
mkdir -p "$S/grey" "$T/logs/body"
export SUN3D_ORTHO_GAIN=0.6
for pair in 渋谷:渋谷 新橋:新橋 東京:東京 新宿:新宿 品川:品川 池袋:池袋 ueno:上野; do
  d=${pair%%:*}; l=${pair##*:}
  if [ ! -f "$T/out/sun3d/${d}_ortho_g0.6/color.png" ]; then
    bash "$T/sun3d_ortho_trial.sh" "$l" > "$T/logs/body/sun3d_ortho_g06_$l.log" 2>&1; echo "ortho $l exit $?"
  fi
  [ -f "$S/$l.mp4" ] && [ ! -f "$S/grey/$l.mp4" ] && mv "$S/$l.mp4" "$S/grey/$l.mp4"
  systemd-run --user --scope -q -p MemoryMax=6G -p MemorySwapMax=0 -p CPUQuota=400% -- python3 "$T/sun3d.py" \
    "$T/out/sun3d/${d}_ortho_g0.6" "$S/$l.mp4" "${l}駅" 12 "$T/out/open_sky/$d/sunlit.npz" > "$T/logs/body/clip_$l.log" 2>&1
  echo "clip $l exit $?"
done
echo "== ortho done =="
