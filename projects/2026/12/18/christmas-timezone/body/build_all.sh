#!/usr/bin/env bash
# 本編一括ビルド（VOICEVOX 合成 → 章別整音 → 全7章レンダリング → opening+全7章結合）
# 特定の章だけリテイクする場合は:
#   python3 body/narration.py && python3 body/split_chapters.py
#   python3 body/ch03/render.py
#   bash body/join.sh
set -euo pipefail
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
here="$(cd "$(dirname "$0")" && pwd)"

python3 "$here/narration.py"
python3 "$here/split_chapters.py"
for n in 01 02 03 04 05 06 07; do
  python3 "$here/ch$n/render.py"
done
bash "$here/join.sh"
