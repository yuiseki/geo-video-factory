#!/usr/bin/env bash
# The map half of the opening in 4 s pieces, a fresh browser each, on GPU 1; then compose, join, normalise, release.
# Why pieces: one long run of the map grows blurry after a few seconds (tiles at coarser levels); a fresh browser
# every 4 s keeps every frame sharp (2026-12-18). GPU 1 (PCI 0A:00.0), as GPU 0 is full with the resident LLMs.
set -euo pipefail
G=$(cd "$(dirname "$0")/../../../../../.." && pwd)
P=$G/projects/2026/12/16/roads-to-the-moon; REL=$G/projects/_release/2026-12/2026-12-18-roads-to-the-moon
R=$(realpath $G/packages/renderer); S=${TMPDIR:-/tmp}/roads-opening-segs
cap() { systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% -- "$@"; }
cd $P/opening
N=1390; rm -rf $S; mkdir -p $S out/map/frames; rm -f out/map/frames/*
for ((k=0; k*120<N; k++)); do
  a=$((k*4)); b=$((k*4+4))
  DRI_PRIME=pci-0000_0a_00_0 __NV_PRIME_RENDER_OFFLOAD=1 cap node $R/dist/src/render.js shots/opening.json --project . --out $S/$k --layer map --no-voice --from $a --to $b --workers 1 > $S/$k.log 2>&1
  i=0; for f in $(ls $S/$k/frames | sort); do g=$((k*120+i)); [ $g -lt $N ] && cp $S/$k/frames/$f out/map/frames/$(printf %05d $g).jpg; i=$((i+1)); done
  echo "seg $k: $(ls $S/$k/frames | wc -l) frames $(grep -c retrying $S/$k.log || true) retries"
done
echo "frames $(ls out/map/frames | wc -l)"
cap python3 compose.py > out/compose.log 2>&1
cd $P/body && bash join.sh
m=$(cap ffmpeg -hide_banner -nostats -i candidates/full.mp4 -vn -af loudnorm=I=-15:TP=-1:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
g() { echo "$m" | python3 -c "import json,sys;print(json.load(sys.stdin)['$1'])"; }
cap ffmpeg -v error -y -i candidates/full.mp4 -c:v copy -af loudnorm=I=-15:TP=-1:LRA=11:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset):linear=true,aresample=48000 -c:a libmp3lame -b:a 192k -ar 48000 $REL/video.mp4
cap ffmpeg -hide_banner -nostats -i $REL/video.mp4 -vn -af loudnorm=I=-15:TP=-1:print_format=json -f null - 2>&1 | grep -E '"input_(i|tp)"'
cap ffmpeg -v error -y -i $REL/video.mp4 -vf scale=1280:720 -c:v libx264 -crf 30 -preset medium -c:a libmp3lame -b:a 96k $P/body/out/full-preview.mp4
echo "== done"
