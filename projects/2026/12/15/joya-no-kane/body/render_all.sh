#!/usr/bin/env bash
# 冒頭と章を 3 つずつ並列に描く。引数で一部だけも選べる: render_all.sh ch03 ch05 opening
set -uo pipefail
cd "$(dirname "$0")/.."
[ $# -gt 0 ] || set -- ch08 ch02 ch07 ch04 ch05 ch03 ch06 ch09 ch01 opening
one() {
  case $1 in opening) f=opening/compose.py ;; *) f=body/$1/render.py ;; esac
  s=$(date +%s)
  python3 "$f" && echo "$1 rendered in $(( $(date +%s) - s )) s" || { echo "FAILED $1" >&2; return 1; }
}
export -f one
printf '%s\n' "$@" | xargs -P "${JOBS:-3}" -I{} bash -c 'one {}'
