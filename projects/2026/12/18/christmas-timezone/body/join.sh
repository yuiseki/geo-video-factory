#!/usr/bin/env bash
# 冒頭 opening.mp4 と本編 ch01..ch07.mp4 を結合し、body/candidates/full.mp4
# (1920x1080 30fps, H.264 + MP3 stereo 48kHz 192kbps, +faststart) を生成する。
set -euo pipefail
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
here="$(cd "$(dirname "$0")" && pwd)"
parts=("$here/../opening/candidates/opening.mp4")
for n in 01 02 03 04 05 06 07; do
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
# クリスマスの装い (decor.py、上端の電飾と柊) を通しの全体に重ねる。20 秒のループ。
py="${PYTHON:-python3}"
decor="$here/out/decor"
test -s "$decor/0599.png" || "$py" "$here/decor.py"
test -s "$here/out/decor.mov" || ffmpeg -v error -y -framerate 30 -i "$decor/%04d.png" -c:v qtrle -pix_fmt argb "$here/out/decor.mov"
n=${#parts[@]}
args+=(-stream_loop -1 -i "$here/out/decor.mov")
filt+="concat=n=$n:v=1:a=1[cv][a];[$n:v:0]format=rgba[dc];[cv][dc]overlay=0:0:shortest=1:format=auto,format=yuv420p[v]"
mkdir -p "$here/candidates"
ffmpeg -v error -y "${args[@]}" -filter_complex "$filt" -map "[v]" -map "[a]" \
  -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p -r 30 \
  -c:a libmp3lame -b:a 192k -ar 48000 -movflags +faststart \
  "$here/candidates/full.mp4"
ffprobe -v error -show_entries format=duration -of csv=p=0 "$here/candidates/full.mp4"
