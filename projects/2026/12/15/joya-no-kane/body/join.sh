#!/usr/bin/env bash
# 冒頭と章をつないで candidates/full.mp4 を書く。そこにある mp4 を順につなぐだけで、中身は知らない。
# 順番を変える、章を外す、別の版に替えるときは、この PARTS だけを直す (project からの相対パス)。
set -euo pipefail
cd "$(dirname "$0")/.."
PARTS=(
  opening/candidates/opening.mp4
  body/ch01/candidates/ch01.mp4
  body/ch02/candidates/ch02.mp4
  body/ch03/candidates/ch03.mp4
  body/ch04/candidates/ch04.mp4
  body/ch05/candidates/ch05.mp4
  body/ch06/candidates/ch06.mp4
  body/ch07/candidates/ch07.mp4
  body/ch08/candidates/ch08.mp4
  body/ch09/candidates/ch09.mp4
)
OUT=body/candidates/full.mp4

mkdir -p "$(dirname "$OUT")"
in=(); graph=""; pads=""
for i in "${!PARTS[@]}"; do
  [ -s "${PARTS[$i]}" ] || { echo "missing: ${PARTS[$i]}" >&2; exit 1; }
  in+=(-i "${PARTS[$i]}")
  graph+="[$i:v]fps=30,scale=1920:1080,setsar=1,format=yuv420p[v$i];[$i:a]aresample=48000,aformat=channel_layouts=stereo[a$i];"
  pads+="[v$i][a$i]"
done
ffmpeg -y -loglevel error "${in[@]}" -filter_complex "$graph${pads}concat=n=${#PARTS[@]}:v=1:a=1[v][a]" -map "[v]" -map "[a]" \
  -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -r 30 -c:a libmp3lame -b:a 192k -ar 48000 -ac 2 \
  -movflags +faststart "${OUT%.mp4}.part.mp4"
mv "${OUT%.mp4}.part.mp4" "$OUT"
ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT"
