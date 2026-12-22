#!/usr/bin/env bash
# Join the opening and the nine chapters into one preview: body/candidates/full.mp4 (1080p30, H.264 + MP3 48 kHz 192k).
# Each chapter is rendered alone by body/chNN/render.py; this only concatenates their candidates
# and lays the Christmas decoration (decor.py, a 20-second loop of transparent PNGs in out/decor/) over the whole.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
parts=("$here/../opening/candidates/opening.mp4")
# the order played (2026-12-22): the three mysteries' answers (01, 04, 06) first, then how it was done
for n in 01 04 06 02 03 05 07 08 09; do parts+=("$here/ch$n/candidates/ch$n.mp4"); done
args=(); filt=""
for i in "${!parts[@]}"; do
  test -s "${parts[$i]}" || { echo "missing ${parts[$i]}" >&2; exit 1; }
  args+=(-i "${parts[$i]}")
  filt+="[$i:v:0]fps=30,scale=1920:1080,setsar=1[v$i];[$i:a:0]aresample=48000,aformat=channel_layouts=stereo[a$i];"
done
for i in "${!parts[@]}"; do filt+="[v$i][a$i]"; done
decor="$here/out/decor"
test -s "$decor/0599.png" || python3 "$here/decor.py"
# one 20-second clip with alpha (qtrle), looped; cheaper to overlay than 600 PNGs
test -s "$here/out/decor.mov" || ffmpeg -v error -y -framerate 30 -i "$decor/%04d.png" -c:v qtrle -pix_fmt argb "$here/out/decor.mov"
n=${#parts[@]}
args+=(-stream_loop -1 -i "$here/out/decor.mov")
filt+="concat=n=$n:v=1:a=1[cv][a];[$n:v:0]format=rgba[dc];[cv][dc]overlay=0:0:shortest=1:format=auto,format=yuv420p[v]"
mkdir -p "$here/candidates"
ffmpeg -v error -y "${args[@]}" -filter_complex "$filt" -map "[v]" -map "[a]" \
  -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p -r 30 -c:a libmp3lame -b:a 192k -ar 48000 "$here/candidates/full.mp4"
ffprobe -v error -show_entries format=duration -of csv=p=0 "$here/candidates/full.mp4"
