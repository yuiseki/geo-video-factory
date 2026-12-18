#!/usr/bin/env bash
# PLATEAU++ 3D カットを共通レンダラーで書き出す (GPU 1 使用、ホスト資源制限適用)。
#
# Usage:
#   bash projects/_ideas/height-cliffs/opening/render_3d.sh --stills   # 構図検品 (2秒ごと)
#   bash projects/_ideas/height-cliffs/opening/render_3d.sh            # 本番全フレーム (1920x1080 30fps)
set -euo pipefail
export PATH="$HOME/.local/bin:/usr/local/bin:$PATH"
export XDG_RUNTIME_DIR="${XDG_RUNTIME_DIR:-/run/user/$(id -u)}"

HERE="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$HERE/../../../.." && pwd)"
RENDERER="$(realpath "$REPO/packages/renderer/dist/src/render.js")"

MODE="${1:-full}"
TARGETS="${TARGETS:-azabudai shinjuku finale}"

cap() {
  if command -v systemd-run >/dev/null 2>&1; then
    systemd-run --user --scope -q -p MemoryMax=16G -p MemorySwapMax=0 -p CPUQuota=400% -- "$@"
  else
    "$@"
  fi
}

cd "$REPO"
python3 "$HERE/make_shots.py"

for name in $TARGETS; do
  if [ "$MODE" = "--stills" ]; then
    echo "=== STILLS: $name ==="
    DRI_PRIME=pci-0000_0a_00_0 __NV_PRIME_RENDER_OFFLOAD=1 \
      cap node "$RENDERER" "$HERE/shots/${name}.json" \
        --project "$HERE" \
        --out "$HERE/out/${name}-stills" \
        --stills 2 --no-voice
  else
    echo "=== RENDER FULL: $name ==="
    DRI_PRIME=pci-0000_0a_00_0 __NV_PRIME_RENDER_OFFLOAD=1 \
      cap node "$RENDERER" "$HERE/shots/${name}.json" \
        --project "$HERE" \
        --out "$HERE/out/${name}" \
        --no-voice --workers 1
    echo "frames ($name): $(ls "$HERE/out/${name}/frames" | wc -l)"
  fi
done
echo "=== DONE ($MODE) ==="
