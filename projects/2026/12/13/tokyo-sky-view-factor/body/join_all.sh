#!/usr/bin/env bash
# The whole video in the order of structure.md: opening, then the body sections, re-encoded into one file
# (the sections' MP3 tracks differ in rate and channels). Writes body/out/full.mp4.
# Section 8 is cut after 目白 so that 上野's 3D comes 3rd, between 目白 and 原宿.
# CRF (default 20) sets the quality; the release uses CRF=17.
# usage: join_all.sh [opening mp4, default opening/candidates/opening4-5.mp4]
set -euo pipefail
B=$(cd "$(dirname "$0")" && pwd)
OPEN=${1:-$B/../opening/candidates/opening4-5.mp4}
PARTS=("$OPEN" "$B/out/sec2_method.mp4" "$B/out/sec3_ring.mp4" "$B/out/sec4_shade.mp4" "$B/out/sec5_low_sun.mp4"
       "$B/out/sec6_major.mp4" "$B/out/sec7_law.mp4" "$B/out/sec8a.mp4" "$B/out/sec8_ueno.mp4" "$B/out/sec8b.mp4"
       "$B/out/sec9_common.mp4" "$B/out/sec10_limits.mp4" "$B/out/sec11_ending.mp4")
# sec8_sunny holds 駒込 and 目白 (its first two scenes, 646 frames), then 原宿 and 日暮里; 上野 (3rd) goes between
CUT=$(python3 -c "print(646 / 30)")
systemd-run --user --scope -q -p MemoryMax=4G -p MemorySwapMax=0 -p CPUQuota=400% -- bash -c "
  ffmpeg -v error -y -i '$B/out/sec8_sunny.mp4' -t $CUT -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a libmp3lame -b:a 192k '$B/out/sec8a.mp4' &&
  ffmpeg -v error -y -ss $CUT -i '$B/out/sec8_sunny.mp4' -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a libmp3lame -b:a 192k '$B/out/sec8b.mp4'"
IN=(); F=""
for i in "${!PARTS[@]}"; do
  IN+=(-i "${PARTS[$i]}")
  F+="[$i:v]fps=30,scale=1920:1080,setsar=1,format=yuv420p[v$i];[$i:a]aresample=44100,aformat=channel_layouts=stereo[a$i];"
done
for i in "${!PARTS[@]}"; do F+="[v$i][a$i]"; done
F+="concat=n=${#PARTS[@]}:v=1:a=1[v][a]"
systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=600% -- \
  ffmpeg -v error -y "${IN[@]}" -filter_complex "$F" -map "[v]" -map "[a]" -c:v libx264 -preset slow -crf "${CRF:-20}" \
  -pix_fmt yuv420p -c:a libmp3lame -b:a 192k "$B/out/full.mp4"
ffprobe -v error -show_entries format=duration -of csv=p=0 "$B/out/full.mp4"
