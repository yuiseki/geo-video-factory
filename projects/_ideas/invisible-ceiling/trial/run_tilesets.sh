# 使い方: bash run_tilesets.sh <tilesets.txt> <prefix> W S E N  (1 行 1 tileset.json URL)
set -e
list=$1; pre=$2; shift 2
C=/home/yuiseki/Workspaces/repos/__yuiseki/geo-video-factory/tmp/.cache/invisible-ceiling/bldg
while read -r url; do
  name=$(basename $(dirname "$url") | sed 's/_bldg_3dtiles//; s/_lod1//')
  [ -s "$C/${pre}_${name}.parquet" ] || python3 plateau_tops.py "$url" "$@" "$C/${pre}_${name}.parquet"
done < "$list"
echo "== done $list =="
