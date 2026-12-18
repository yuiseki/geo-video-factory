set -e
B=https://assets.cms.plateau.reearth.io/assets
for p in "19/b41be6-0ae1-4e9a-90b6-fe059b4d1ade/40130_fukuoka-shi_city_2024_citygml_2_op_bldg_3dtiles_40132_hakata-ku_lod1 hakata" "d4/f3cdf5-d809-4f78-97c8-26d5b8874d2b/40130_fukuoka-shi_city_2024_citygml_2_op_bldg_3dtiles_40137_sawara-ku_lod1 sawara" "c4/b21110-51c3-4e3b-9e72-7bdbfdd45a41/40130_fukuoka-shi_city_2024_citygml_2_op_bldg_3dtiles_40134_minami-ku_lod1 minami" "d2/833c4a-acbd-476c-8fe7-c0cde4d9d579/40130_fukuoka-shi_city_2024_citygml_2_op_bldg_3dtiles_40131_higashi-ku_lod1 higashi" "c2/716542-908e-46dc-958e-3670dc503372/40130_fukuoka-shi_city_2024_citygml_2_op_bldg_3dtiles_40136_jonan-ku_lod1 jonan"; do
 set -- $p
 python3 plateau_tops.py $B/$1/tileset.json 130.30 33.52 130.52 33.68 /home/yuiseki/Workspaces/repos/__yuiseki/geo-video-factory/tmp/.cache/invisible-ceiling/bldg/fukuoka_$2.parquet
done
echo "== done =="
