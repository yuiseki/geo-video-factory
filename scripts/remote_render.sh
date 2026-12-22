#!/usr/bin/env bash
# 手元のプロジェクトを遠隔の描画機へ写し、そこでコマンドを実行して candidates/ を持ち帰る。
# 使い方は docs/setup/remote-render.md。
set -uo pipefail

usage() {
  cat >&2 <<'USAGE'
usage: GEO_RENDER_HOST=<user@host> scripts/remote_render.sh <project-path> \
         [--cache <name>]... [--extra <repo-relative-path>]... -- <command...>
  GEO_RENDER_ROOT  mirror directory on the host (default: geo-video-work/render-mirror)
  GEO_RENDER_VENV  Python venv on the host     (default: geo-video-work/render-venv)
USAGE
  exit 2
}
die() { echo "remote_render: $*" >&2; exit 1; }

# リポジトリの中を指す相対パスだけを受け付ける。末尾の / は取る。
check_path() {
  local p=${1%/}
  [[ -n $p && $p != /* && $p != . && "/$p/" != */../* ]] || die "not a repository-relative path: $1"
  [[ $p =~ ^[^[:space:]\'\"\\\$\`\;\&\|\<\>\*\?]+$ ]] || die "unsupported character in path: $1"
  printf '%s' "$p"
}

[[ -n ${GEO_RENDER_HOST:-} ]] || { echo "remote_render: GEO_RENDER_HOST is not set" >&2; usage; }
HOST=$GEO_RENDER_HOST
ROOT=${GEO_RENDER_ROOT:-geo-video-work/render-mirror}
VENV=${GEO_RENDER_VENV:-geo-video-work/render-venv}
REPO=$(cd "$(dirname "$0")/.." && pwd) || die "cannot locate the repository"

[[ $# -ge 1 && $1 != -* ]] || usage
PROJECT=$(check_path "$1") || exit 1
shift
CACHES=() EXTRAS=()
while [[ $# -gt 0 && $1 != -- ]]; do
  case $1 in
    --cache) [[ $# -ge 2 ]] || usage; p=$(check_path "$2") || exit 1; CACHES+=("tmp/.cache/$p"); shift 2 ;;
    --extra) [[ $# -ge 2 ]] || usage; p=$(check_path "$2") || exit 1; EXTRAS+=("$p"); shift 2 ;;
    *) usage ;;
  esac
done
[[ ${1:-} == -- && $# -ge 2 ]] || usage
shift

cd "$REPO" || die "cannot enter the repository"
[[ -d $PROJECT ]] || die "no such project directory: $PROJECT"

SSH=(ssh -o BatchMode=yes -o ServerAliveInterval=30 "$HOST")
RSYNC=(rsync -a -e "ssh -o BatchMode=yes" --exclude=__pycache__ --exclude=.venv)

SOURCES=(AGENTS.md packages/pipeline scripts "$PROJECT" ${CACHES[@]+"${CACHES[@]}"} ${EXTRAS[@]+"${EXTRAS[@]}"})
MKDIRS=()
for s in "${SOURCES[@]}"; do
  [[ -e $s ]] || die "no such file or directory: $s"
  if [[ -d $s ]]; then MKDIRS+=("$ROOT/$s"); else MKDIRS+=("$ROOT/$(dirname "$s")"); fi
done

# (a) 送る。同時に呼ばれても共有の scripts/ などが混ざらないよう、送信は 1 つずつにする。
upload() {
  "${SSH[@]}" "mkdir -p$(printf " '%s'" "${MKDIRS[@]}")" || return
  local s
  for s in "${SOURCES[@]}"; do
    if [[ $s == "$PROJECT" ]]; then
      # -u: 同じプロジェクトで別の実行が描きかけを持ち帰っていても、その古い写しで
      # 写しの側のできあがり (より新しい) を上書きしない。
      "${RSYNC[@]}" -u "$s/" "$HOST:$ROOT/$s/" || return
    elif [[ -d $s ]]; then
      "${RSYNC[@]}" "$s/" "$HOST:$ROOT/$s/" || return
    else
      "${RSYNC[@]}" "$s" "$HOST:$ROOT/$s" || return
    fi
  done
}
if command -v flock >/dev/null; then
  ( flock 9 && upload ) 9>"${XDG_RUNTIME_DIR:-${TMPDIR:-/tmp}}/geo-remote-render-$(id -u).lock" || die "upload failed"
else
  upload || die "upload failed"
fi

# (b) 実行する。全体を { } で読ませ、コマンドが ssh の標準入力 (この脚本) を食わないようにする。
{
  printf '{\n'
  printf 'venv=$(cd %q && pwd) || exit 97\n' "$VENV"
  printf 'cd %q || exit 97\n' "$ROOT"
  printf 'export PATH="$venv/bin:/opt/homebrew/bin:$PATH" PYTHONUTF8=1 LANG=ja_JP.UTF-8 MPLCONFIGDIR="$venv/mplconfig"\n'
  printf '%q ' "$@"
  printf '\nexit $?\n} </dev/null\n'
} | "${SSH[@]}" bash -s
status=$?
[[ $status -eq 0 ]] || echo "remote_render: remote command FAILED with exit code $status" >&2

# (c) candidates/ を持ち帰る。失敗したコマンドの途中の出力も持ち帰る。
# -u は、描画中に手元で更新したファイルを古い写しで上書きしないため。
if found=$("${SSH[@]}" "cd '$ROOT' && find '$PROJECT' -type d -name candidates -prune"); then
  pull_failed=0
  while IFS= read -r d; do
    [[ -n $d ]] || continue
    mkdir -p "$d" && "${RSYNC[@]}" -u "$HOST:$ROOT/$d/" "$d/" </dev/null || pull_failed=1
  done <<<"$found"
else
  pull_failed=1
fi
if [[ $pull_failed -ne 0 ]]; then
  echo "remote_render: FAILED to fetch candidates/" >&2
  [[ $status -ne 0 ]] || status=1
fi

# (d)
exit "$status"
