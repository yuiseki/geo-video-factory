#!/usr/bin/env bash
# 冒頭と章の mp4 を、下の並びのとおりにつなぐだけ。描き直しはしない。順番を変える、章を外すときは ORDER だけを直す。
#   body/join.sh            → body/candidates/full.mp4
set -euo pipefail
cd "$(dirname "$0")"

ORDER=(
  ../opening/candidates/opening.mp4
  ch01/candidates/ch01.mp4   # 217 km を真横から見る
  ch02/candidates/ch02.mp4   # 権太坂は本当に難所なのか
  ch03/candidates/ch03.mp4   # 5 区を 1 km ずつ登る
  ch04/candidates/ch04.mp4   # いちばん差がつく区間
  ch05/candidates/ch05.mp4   # 登り坂が差を広げる理由
  ch06/candidates/ch06.mp4   # 下りの 6 区
  ch07/candidates/ch07.mp4   # 5 区はもっと長かった
  ch08/candidates/ch08.mp4   # なぜ箱根だったのか
  ch09/candidates/ch09.mp4   # まとめ
)

args=() f="" n=0
for m in "${ORDER[@]}"; do
  [ -s "$m" ] || { echo "missing: $m" >&2; exit 1; }
  args+=(-i "$m"); f+="[$n:v][$n:a]"; n=$((n + 1))
done
mkdir -p candidates
ffmpeg -y -v error "${args[@]}" -filter_complex "${f}concat=n=$n:v=1:a=1[v][a]" -map "[v]" -map "[a]" \
  -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -r 30 -c:a libmp3lame -b:a 192k -ar 48000 -ac 2 \
  -movflags +faststart candidates/full.part.mp4
mv candidates/full.part.mp4 candidates/full.mp4

t=0
for m in "${ORDER[@]}"; do
  d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$m")
  awk -v t="$t" -v d="$d" -v m="$m" 'BEGIN{printf "%2d:%05.2f  %6.2f s  %s\n", int(t/60), t%60, d, m}'
  t=$(awk -v t="$t" -v d="$d" 'BEGIN{print t+d}')
done
echo "full.mp4: $(ffprobe -v error -show_entries format=duration -of csv=p=0 candidates/full.mp4) s"
