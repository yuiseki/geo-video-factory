# 橋梁・道路・高架と、東京都の点群

渋谷駅の周り (2026-12、`projects/2026/12/12/shibuya-complex-valley/trial/`) で確かめたこと。

## PLATEAU の橋梁と道路 (東京都 2025 年度)

- 区ごとにある。渋谷区は橋梁 LOD2 と道路 LOD3 の 3D Tiles。URL は PLATEAU のデータカタログ (`https://api.plateauview.mlit.go.jp/datacatalog/plateau-datasets`) の `type_en` が `brid`、`tran` のもの。`plateau_pp/plateau_3d.py` でそのまま切り出せる。
- 橋梁の種類 (`brid_function`) は「不明」が多い (渋谷駅の周りで 39 件中 30 件)。鉄道の高架はこの「不明」に入っている (渋谷駅の北の山手線、幅 20 m、長さ約 500 m)。「鉄道橋」と書かれたものが無いことを、鉄道の高架が無いことと読まない。
- 種類の欄は、GLB の `EXT_structural_metadata` の property table にある。
- 高さは楕円体高。地理院 DEM や点群 (標高) と並べるときはジオイド高を引く。渋谷は 36.87 m (日本のジオイド 2011、PROJ の EPSG:6667 から 6697、`PROJ_NETWORK=ON`)。これで道路の高架は点群の上面と 0.3 m 以内、橋梁は 1.6 m 低い (原因は未確認)。
- 東京メトロ銀座線の渋谷の高架は、PLATEAU に無い。

## 東京都デジタルツインの区部点群 (2023 年計測)

- CC BY 4.0。400 m × 300 m の図郭ごとの LAS 1.2、EPSG:6677、標高、約 50 点/m² (地表 約 10)、RGB 付き。分類は 1 (その他)、2 (地表)、3 の 3 種類だけで、建物と樹木と高架は分かれていない。
- `geo.lidar_ndsm` で地表 (DTM)、上面 (DSM)、地面からの高さ (nDSM) を 1 m 格子で作れる。点群の地表は地理院の 5 m DEM とほぼ同じ (中央値 +0.01 m、建物の下でも)。地理院 DEM は建物を含まない。
- 下を道路が通る高架橋 (銀座線、首都高) は nDSM に出る。銀座線は地面から約 14 m。
- 線路面が地表 (分類 2) に分類された高架橋がある (渋谷駅の北の山手線)。地理院 DEM にも同じ尾根が出る。地形に見える細い尾根は、高架橋を疑う。
- DSM は格子の中のいちばん高い点なので、線路の上の架線 (地面から 5〜9 m のまばらな点) を拾う。

## 点群から鉄道の高架を切り出す (geo.lidar_viaduct)

- `python -m geo.lidar_viaduct <grid.npz> <railways.json> <out dir> --name=<OSM の路線名>` (packages/pipeline から)。入力は geo.lidar_ndsm の npz と、OSM の railway の Overpass JSON (geometry つき)。
- 残すセル: bridge タグのある線から 10 m 以内、地面から 5〜25 m (`--min-height`、`--max-height`)、線に接していて、最大の塊の 1 割以上の大きさの塊。上限は、駅が入る超高層 (渋谷では 230 m) を外すため。1 割の下限は、坑口の先にある小屋を外すため。
- 上面は、9x9 セルの中央値 (`--smooth`) で、架線柱と架線を消したもの。下面は上面の 6 m 下 (`--thickness`) で、地面より下にはしない。そのため、高架の下の道路は空いたまま残る。
- 出力は plateau-3d/1 の manifest (kind viaduct、高さは標高)。shot では `heightOffset: 0`、`appearance: false` にする。レンダラーの建物は地形の強調 (exaggeration) に付いてこないので、強調は 1 で描く。
- 渋谷の銀座線 (`--min-height=3`) の測定値: 渋谷マークシティ側の上面は 27〜31 m、明治通りの上の M 字屋根は約 33.5 m、宮益坂側の高架は約 35 m。地面は約 15 m で、東端の坑口の手前で約 30 m まで上がる。
- 1 m セルの段差の壁に光が当たるので、側面は縦縞に見える。
