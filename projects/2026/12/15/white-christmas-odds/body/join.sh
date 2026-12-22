#!/usr/bin/env bash
# 冒頭 opening.mp4 と本編 ch01..ch10.mp4 を結合し、body/candidates/full.mp4
# (1920x1080 30fps, H.264 + MP3 stereo 48kHz 192kbps, +faststart) を生成する。
set -euo pipefail
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
here="$(cd "$(dirname "$0")" && pwd)"
parts=("$here/../opening/candidates/opening.mp4")
# 流す順: 題の問い (福岡と東京) の答えと理由を先に置く (2026-12-22)
for n in 01 06 07 02 03 04 05 08 09 10; do
  parts+=("$here/ch$n/candidates/ch$n.mp4")
done
args=()
filt=""
for i in "${!parts[@]}"; do
  test -s "${parts[$i]}" || { echo "missing ${parts[$i]}" >&2; exit 1; }
  args+=(-i "${parts[$i]}")
  filt+="[$i:v:0]fps=30,scale=1920:1080,setsar=1[v$i];[$i:a:0]aresample=48000,aformat=channel_layouts=stereo[a$i];"
done
for i in "${!parts[@]}"; do
  filt+="[v$i][a$i]"
done
filt+="concat=n=${#parts[@]}:v=1:a=1[v][a]"
mkdir -p "$here/candidates"
ffmpeg -v error -y "${args[@]}" -filter_complex "$filt" -map "[v]" -map "[a]" \
  -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p -r 30 \
  -c:a libmp3lame -b:a 192k -ar 48000 -movflags +faststart \
  "$here/candidates/full.mp4"
ffprobe -v error -show_entries format=duration -of csv=p=0 "$here/candidates/full.mp4"
