#!/usr/bin/env bash
# Old path of plateau_inf/render_shot_wd.sh (world_model is the old name of plateau_inf): runs that script.
exec bash "$(cd "$(dirname "$0")" && pwd)/../plateau_inf/render_shot_wd.sh" "$@"
