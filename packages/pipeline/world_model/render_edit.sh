#!/usr/bin/env bash
# Old path of video/render_edit.sh (world_model is the old name of plateau_inf): runs that script.
exec bash "$(cd "$(dirname "$0")" && pwd)/../video/render_edit.sh" "$@"
