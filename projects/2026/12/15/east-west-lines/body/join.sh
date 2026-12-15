#!/usr/bin/env bash
# Join the opening and the nine chapters (east-west-lines) into one preview: body/candidates/full.mp4 (1080p30, H.264 + MP3 48 kHz 192k).
# Each chapter is rendered alone by body/chNN/render.py; this only concatenates their candidates.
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
# Loudness to -14 LUFS (YouTube), two passes: measure, then apply with linear gain. The video is copied.
m=$(ffmpeg -hide_banner -nostdin -i "$here/candidates/full.mp4" -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
get() { echo "$m" | python3 -c "import json,sys; print(json.load(sys.stdin)['$1'])"; }
ffmpeg -v error -y -i "$here/candidates/full.mp4" -c:v copy \
  -af "loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$(get input_i):measured_TP=$(get input_tp):measured_LRA=$(get input_lra):measured_thresh=$(get input_thresh):offset=$(get target_offset):linear=true" \
  -ar 48000 -c:a libmp3lame -b:a 192k "$here/candidates/full_norm.mp4"
mv "$here/candidates/full_norm.mp4" "$here/candidates/full.mp4"
ffprobe -v error -show_entries format=duration -of csv=p=0 "$here/candidates/full.mp4"
