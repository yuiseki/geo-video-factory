#!/usr/bin/env bash
# 章を 3 本ずつ並列に描く。MacBook で描くときは、これを 1 回の remote_render.sh の中で呼ぶ。
#   body/render_chapters.sh 01 04 10   選んだ章
#   body/render_chapters.sh            全部
# 描きかけは body/out/ に書かれ、できあがってから candidates/ に移る (common.py の encode)。
set -uo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
[ $# -gt 0 ] || set -- 01 02 03 04 05 06 07 08 09 10
bad=0
while [ $# -gt 0 ]; do
  pids=()
  for n in "${@:1:3}"; do
    python3 "ch$n/render.py" & pids+=($!)
  done
  for p in "${pids[@]}"; do wait "$p" || bad=1; done
  shift $(( $# < 3 ? $# : 3 ))
done
exit $bad
