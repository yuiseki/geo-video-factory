#!/bin/bash
# まだ音声の無い作品の音声を、4 つに分けて同時に作る。
cd "$(dirname "$0")" || exit 1
grep -oE '^[a-z0-9-]+/[a-z0-9-]+' stories.txt | while read -r s; do [ -f "out/$s/mix.mp3" ] || echo "$s"; done | xargs -P 4 -n 1 python3 voices.py
