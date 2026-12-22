#!/usr/bin/env bash
# 3D の地形の背景 (音なし) を描いて flyover/assets/<名前>.mp4 に置く。Node のレンダラーと GPU のある機械で実行する。
# 使い方: flyover/render.sh [wall|climb|down]...   常駐の GPU を避けるときは FLYOVER_DISPLAY=:0 を付ける。
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd -P)"
root="$here"; while [ ! -f "$root/AGENTS.md" ]; do root="$(dirname "$root")"; done
[ $# -gt 0 ] || set -- wall climb down
python3 "$here/make_shots.py"
mkdir -p "$here/assets"
for k in "$@"; do
  node "$root/packages/renderer/dist/src/render.js" "$here/shots/$k.json" --project "$here/.." --out "$here/out/$k" --no-voice
  mp4="$(find "$here/out/$k" -maxdepth 1 -name '*.mp4' | head -1)"
  cp "$mp4" "$here/assets/$k.mp4"
done
echo "== flyover done =="
