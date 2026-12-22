#!/usr/bin/env bash
# 冒頭と全章を描き、つなぐ。章の番号を渡すと、その章だけを描いてつなぐ (例: body/build_all.sh 3 7)。音声は先に作っておく。
set -euo pipefail
cd "$(dirname "$0")"

render() { python3 "ch$(printf %02d "$1")/render.py"; }
export -f render
if [ $# -eq 0 ]; then
  python3 ../opening/compose.py
  set -- 1 2 3 4 5 6 7 8 9 10
fi
printf '%s\n' "$@" | xargs -P 3 -I{} bash -c 'render {}'      # 同時に 3 章まで
./join.sh
