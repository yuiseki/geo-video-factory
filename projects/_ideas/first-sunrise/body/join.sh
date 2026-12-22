#!/usr/bin/env bash
# できている mp4 を、並べた順につなぐだけ (描き直しも、声の作り直しもしない)。
# 順番、抜き差し、冒頭の差し替えは、すぐ下の PARTS だけを直す。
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
  body/ch10/candidates/ch10.mp4
)
OUT=body/candidates/full.mp4

set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
mkdir -p body/candidates
in=(); f=''; at=0
for i in "${!PARTS[@]}"; do
  p=${PARTS[$i]}
  [ -f "$p" ] || { echo "無い: $p" >&2; exit 1; }
  s=$(ffprobe -v error -select_streams v:0 -show_entries stream=codec_name,width,height,r_frame_rate,pix_fmt -of csv=p=0 "$p")
  [ "$s" = "h264,1920,1080,yuv420p,30/1" ] || { echo "形式が違う: $p ($s)" >&2; exit 1; }
  d=$(ffprobe -v error -select_streams v:0 -show_entries stream=duration -of csv=p=0 "$p")
  printf '%7.1f 秒から  %6.1f 秒  %s\n' "$at" "$d" "$p"
  at=$(python3 -c "print($at + $d)")
  in+=(-i "$p")
  # 声の長さを映像の長さにそろえてからつなぐ。章を重ねるごとに音がずれないようにするため
  f+="[$i:a]aresample=48000,aformat=channel_layouts=stereo,apad,atrim=0:$d,asetpts=PTS-STARTPTS[a$i];"
done
list=$(mktemp); tmp=body/candidates/full.part
trap 'rm -f "$list" "$tmp".*' EXIT
for p in "${PARTS[@]}"; do echo "file '$PWD/$p'"; done > "$list"
ffmpeg -y -loglevel error -f concat -safe 0 -i "$list" -map 0:v -c copy "$tmp.v.mp4"
f+=$(for i in "${!PARTS[@]}"; do printf '[a%d]' "$i"; done)"concat=n=${#PARTS[@]}:v=0:a=1[a]"
ffmpeg -y -loglevel error "${in[@]}" -filter_complex "$f" -map '[a]' -c:a libmp3lame -b:a 192k "$tmp.a.mp3"
ffmpeg -y -loglevel error -i "$tmp.v.mp4" -i "$tmp.a.mp3" -map 0:v -map 1:a -c copy -movflags +faststart "$tmp.mp4"
mv "$tmp.mp4" "$OUT"
echo "書き出し: $OUT ($(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT") 秒)"
