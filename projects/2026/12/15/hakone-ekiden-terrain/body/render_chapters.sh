#!/usr/bin/env bash
# 章を描く。body/render_chapters.sh 2 3 6。引数が無ければ全章。同時に 3 章まで。1 章でも失敗したら 0 以外で終わる。
set -uo pipefail
cd "$(dirname "$0")"
[ $# -gt 0 ] || set -- 1 2 3 4 5 6 7 8 9
bad=0
while [ $# -gt 0 ]; do
  pids=""
  for n in "${@:1:3}"; do
    python3 "$(printf 'ch%02d/render.py' "$n")" & pids="$pids $!"
  done
  for p in $pids; do wait "$p" || bad=1; done
  shift $(( $# < 3 ? $# : 3 ))
done
[ $bad = 0 ] && echo "== chapters done ==" || echo "== some chapters FAILED ==" >&2
exit $bad
