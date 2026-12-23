#!/usr/bin/env bash
# 章を 3 本ずつ並列に描く。MacBook で描くときは、これを 1 回の remote_render.sh の中で呼ぶ。
#   body/render_chapters.sh 01 04 07         選んだ章
#   body/render_chapters.sh opening 01 02    冒頭 (opening/compose.py) も一緒に
#   body/render_chapters.sh                  冒頭と全部の章
# 描きかけは body/out/ に書かれ、できあがってから candidates/ に移る (common.py の encode)。
set -uo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
[ $# -gt 0 ] || set -- opening 01 02 03 04 05 06 07
bad=0
while [ $# -gt 0 ]; do
  pids=()
  for n in "${@:1:3}"; do
    if [ "$n" = opening ]; then python3 ../opening/compose.py & else python3 "ch$n/render.py" & fi
    pids+=($!)
  done
  for p in "${pids[@]}"; do wait "$p" || bad=1; done
  shift $(( $# < 3 ? $# : 3 ))
done
exit $bad
