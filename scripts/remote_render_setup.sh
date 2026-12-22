#!/usr/bin/env bash
# 遠隔の描画機に、描画用の venv、写しの置き場、母艦と同じ Noto CJK フォントを用意する。
# 母艦で実行する。何度実行してもよい。
set -euo pipefail

if [[ -z "${GEO_RENDER_HOST:-}" ]]; then
  echo "usage: GEO_RENDER_HOST=<user@host> $0" >&2
  exit 2
fi
ROOT=${GEO_RENDER_ROOT:-geo-video-work/render-mirror}
VENV=${GEO_RENDER_VENV:-geo-video-work/render-venv}
PYTHON=${GEO_RENDER_PYTHON:-/opt/homebrew/bin/python3.12}
FONTS=/usr/share/fonts/opentype/noto
HERE=$(cd "$(dirname "$0")" && pwd)
SSH=(ssh -o BatchMode=yes "$GEO_RENDER_HOST")

"${SSH[@]}" "mkdir -p '$ROOT' && { test -x '$VENV/bin/python' || '$PYTHON' -m venv '$VENV'; } && mkdir -p '$VENV/share/linux-fonts/noto'"
rsync -a "$FONTS/" "$GEO_RENDER_HOST:$VENV/share/linux-fonts/noto/"
SITE=$("${SSH[@]}" "'$VENV/bin/python' -c 'import sysconfig; print(sysconfig.get_paths()[\"purelib\"])'")
rsync -a "$HERE/remote_render_requirements.txt" "$GEO_RENDER_HOST:$VENV/requirements.txt"
"${SSH[@]}" "'$VENV/bin/pip' install -q --no-cache-dir -r '$VENV/requirements.txt'"
rsync -a "$HERE/remote_font_redirect.py" "$GEO_RENDER_HOST:$SITE/remote_font_redirect.py"
"${SSH[@]}" "echo 'import remote_font_redirect' > '$SITE/zz_remote_font_redirect.pth' && '$VENV/bin/python' -c 'from PIL import features; assert features.check(\"raqm\"), \"Pillow has no raqm (fribidi missing?)\"'"
echo "== done =="
