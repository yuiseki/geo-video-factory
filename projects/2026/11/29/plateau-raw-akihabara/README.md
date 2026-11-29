# PLATEAU raw at Akihabara, Chuo-dori x Kanda-Myojin-dori

The PLATEAU 2025 LOD2 textured tiles as served, with no PLATEAU++ filled-in buildings and no baked look. The crossing of
Chuo-dori and Kanda-Myojin-dori (Bellesalle Akihabara, Bic Camera, Aisan Denki, Daikokuya on its corners) is the
centre, at 139.77140, 35.69969, read off a map.

Run from the repository root with packages/pipeline's Python and blender on PATH, under the host's resource limits:

    python packages/pipeline/buildings/plateau_3d.py https://api.plateauview.mlit.go.jp/datacatalog/3dtiles/13-bldg-lod2-texture-2025/tileset.json \
      --bbox 139.768634 35.697437 139.774166 35.701943 --out projects/2026/11/29/plateau-raw-akihabara/work/plateau_raw
    blender -b --factory-startup -P packages/pipeline/plateau_inf/pp_scene.py -- \
      projects/2026/11/29/plateau-raw-akihabara/work/raw.blend projects/2026/11/29/plateau-raw-akihabara/work/plateau_raw/manifest.json \
      --origin=139.7714,35.69969 --centre=0,0 --radius=400 --ground-z=39.96
    blender -b projects/2026/11/29/plateau-raw-akihabara/work/raw.blend -P projects/2026/11/29/plateau-raw-akihabara/camera_views.py -- \
      projects/2026/11/29/plateau-raw-akihabara/view_cams.json projects/2026/11/29/plateau-raw-akihabara/work/views \
      aerial_sw,aerial_ne,south_on_chuo,se_to_nw_bellesalle,sw_to_ne_biccamera,nw_to_se_aisan,ne_to_sw_daikokuya

The bbox is 500 m by 500 m around the crossing: 21 tiles and 1,105 building ids. The ground height, 39.96 m on the
ellipsoid, is the one the plateau-pp-ultra-before project used for its Akihabara area 140 m to the south.
`view_cams.json` holds two aerial views and five views at eye height: one along Chuo-dori from the south, and one from
each corner of the crossing toward the building on the opposite corner.
