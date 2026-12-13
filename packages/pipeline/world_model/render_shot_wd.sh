#!/usr/bin/env bash
# Old path of scene/render_shot_wd.sh (world_model is the old name of plateau_inf): runs that script.
exec bash "$(cd "$(dirname "$0")" && pwd)/../scene/render_shot_wd.sh" "$@"
