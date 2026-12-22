#!/usr/bin/env bash
# 冒頭と章を PARTS の順につなぎ、body/candidates/full.mp4 を書く。絵や音は作らない。
# 順番を変える、章を抜く、差し替えるときは PARTS だけを直す。
set -euo pipefail
cd "$(dirname "$0")"

PARTS=(
  ../opening/candidates/opening.mp4
  ch01/candidates/ch01.mp4
  ch02/candidates/ch02.mp4
  ch03/candidates/ch03.mp4
  ch04/candidates/ch04.mp4
  ch05/candidates/ch05.mp4
  ch06/candidates/ch06.mp4
  ch07/candidates/ch07.mp4
  ch08/candidates/ch08.mp4
  ch09/candidates/ch09.mp4
  ch10/candidates/ch10.mp4
)

inputs=()
filter=""
for i in "${!PARTS[@]}"; do
  test -s "${PARTS[$i]}" || { echo "まだ無い: ${PARTS[$i]}" >&2; exit 1; }
  inputs+=(-i "${PARTS[$i]}")
  filter+="[$i:v:0]setpts=PTS-STARTPTS[v$i];[$i:a:0]asetpts=PTS-STARTPTS[a$i];"
done
for i in "${!PARTS[@]}"; do filter+="[v$i][a$i]"; done

mkdir -p candidates
ffmpeg -y -v error "${inputs[@]}" -filter_complex "${filter}concat=n=${#PARTS[@]}:v=1:a=1[v][a]" -map "[v]" -map "[a]" \
  -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -r 30 -c:a libmp3lame -b:a 192k -ar 48000 -ac 2 \
  -movflags +faststart candidates/full.part.mp4
mv candidates/full.part.mp4 candidates/full.mp4
ffprobe -v error -show_entries format=duration -of default=nk=1:nw=1 candidates/full.mp4
