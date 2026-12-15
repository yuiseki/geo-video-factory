#!/usr/bin/env bash
# Join the opening and the nine chapters into one preview: body/candidates/full.mp4 (1080p30, H.264 + MP3 48 kHz 192k).
# Each chapter is rendered alone by body/chNN/render.py; this only concatenates their candidates.
# The ending (the bridge to roads-to-the-moon) is held by the owner (2026-12-15) and is not part of the preview yet.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
parts=("$here/../opening/candidates/opening.mp4")
for n in 01 02 03 04 05 06 07 08 09; do parts+=("$here/ch$n/candidates/ch$n.mp4"); done
args=(); filt=""
for i in "${!parts[@]}"; do
  test -s "${parts[$i]}" || { echo "missing ${parts[$i]}" >&2; exit 1; }
  args+=(-i "${parts[$i]}")
  filt+="[$i:v:0]fps=30,scale=1920:1080,setsar=1[v$i];[$i:a:0]aresample=48000,aformat=channel_layouts=stereo[a$i];"
done
for i in "${!parts[@]}"; do filt+="[v$i][a$i]"; done
filt+="concat=n=${#parts[@]}:v=1:a=1[v][a]"
mkdir -p "$here/candidates"
ffmpeg -v error -y "${args[@]}" -filter_complex "$filt" -map "[v]" -map "[a]" \
  -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p -r 30 -c:a libmp3lame -b:a 192k -ar 48000 "$here/candidates/full.mp4"
ffprobe -v error -show_entries format=duration -of csv=p=0 "$here/candidates/full.mp4"
