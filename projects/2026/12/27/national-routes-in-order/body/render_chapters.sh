#!/usr/bin/env bash
# 冒頭と章を 4 本ずつ並列に描く。MacBook で描くときは、これを 1 回の remote_render.sh の中で呼ぶ。
#   body/render_chapters.sh opening 01 04   選んだ物 (opening は opening/compose.py)
#   body/render_chapters.sh                 全部 (冒頭と 1〜10 章)
# 描きかけは out/ に書かれ、できあがってから candidates/ に移る (common.py の encode)。
set -uo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
[ $# -gt 0 ] || set -- opening 01 02 03 04 05 06 07 08 09 10
bad=0
while [ $# -gt 0 ]; do
  pids=()
  for n in "${@:1:4}"; do
    if [ "$n" = opening ]; then python3 ../opening/compose.py & else python3 "ch$n/render.py" & fi
    pids+=($!)
  done
  for p in "${pids[@]}"; do wait "$p" || bad=1; done
  shift $(( $# < 4 ? $# : 4 ))
done
exit $bad
