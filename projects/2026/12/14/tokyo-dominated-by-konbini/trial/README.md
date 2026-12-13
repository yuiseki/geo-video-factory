# コンビニの試算 (2026-12-12)

`../feasibility.md` の数字を出したスクリプト。どれもリポジトリのルートから、ホストの資源制限 (systemd-run の MemoryMax と CPUQuota) を掛けて、DuckDB 1.5.5 以上で流す。

```sh
uv run --with 'duckdb>=1.5.5' python -I <スクリプト> <OSM の parquet のディレクトリ> [<メッシュの parquet>]
```

- `konbini_count.py`: `shop=convenience` の件数を、点と面、`brand:wikidata`、区ごとに数える。
- `cover.py`: 区ごとの大手 3 社の件数を、店舗検索の集計と比べる。比べる相手は `uub_23ku.tsv` (区名、セブン、ファミマ、ローソン、8 チェーン合計の 5 列、タブ区切り) で、uub.jp の「コンビニエンスストア 市区町村データランキング」の表から作る。第三者のページの写しなので commit しない。
- `trial.py`: 国勢調査 2020 の 250 m メッシュ (T001102、JGD2000) の中心から直線 400 m 以内の店の数、大手の会社の数、人口を出し、`res.csv` に書く。
- `iso_count.py`: Valhalla の徒歩 5 分の到達圏 (`iso.json`) の中の店を数える。

入力:

- OSM: 東京 23 区の凍結データ (planet-260831 から切り出し、osm2pgsql の列構成の parquet)
- 人口: e-Stat の国勢調査 2020 の 250 m メッシュ (CC BY 4.0 互換)
- 到達圏: 自前の Valhalla の `/isochrone`、`costing=pedestrian`、`contours=[{"time":5}]`

町丁・字ごとの異常 (追記):

- `chocho.py`: 町丁・字の境界 (estat-boundary-2020 の東京都の parquet) ごとに、店、店と飲食店、事務所の数と、最寄り駅までの距離を数える。`chocho.duckdb` と `feat.csv` に書く。
- `daypop.py`: 人流オープンデータ (mlit-1km-fromto-2022-01 の `monthly_mdp_mesh1km.parquet`) の 2019 年の平均を町丁に面積で配り、駅の中の店と閉店した銘柄に印を付けて `feat2.csv` に書く。
- `anomaly2.py`: 負の二項回帰で町丁ごとの店の数を予想し、多すぎる町丁と少なすぎる町丁を並べる。`--with pandas --with statsmodels --with scipy --with numexpr --with bottleneck` で流す。

店の位置の照合 (追記):

- `ov_compare.py`: Overture Maps places (release 2026-10-21.0、`poi-insights` の `poi_extract.py` で `--category convenience_store` を取り出したもの) の、同じ座標の山、ATM の行、25 m 以内の重複を数え、区ごとに店舗検索と比べる。
- `atp.py`: AllThePlaces の日本のコンビニ 5 スパイダー (`seven_eleven_jp`、`familymart_jp`、`lawson_jp`、`ministop_jp`、`daily_yamazaki_jp`) の GeoJSON を区と町丁に入れ、店舗検索と OSM と比べる。取得元は `https://alltheplaces-data.openaddresses.io/runs/<run_id>/output/<spider>.geojson`、run_id は 2026-12-05-13-32-33。
- `anomaly4.py`: 店の数を AllThePlaces で数えた `anomaly2.py`。
- 取得したデータはプロジェクトの `work/` に置き、commit しない。

## yamanote200.py

山手線 30 駅の周りのコンビニを数える。駅の位置は、同じ名前の駅の点のうち OSM の「山手線」の線路に一番近いもの。数えるのは、駅の点から 200 m と 400 m、山手線のホームから 200 m の 3 通り。チェーン店は AllThePlaces、それ以外 (NewDays など) は OSM で数える。chocho.py、daypop.py、atp.py の後に流す。

## yamanote_poly.py

山手線 30 駅の駅ポリゴンから 200 m と 400 m の範囲のコンビニを数える。駅ポリゴンは、国土数値情報の鉄道データ (N02、令和 7 年版) にある JR 東日本の同じ名前の駅の線のうち、OSM の山手線の線路から 50 m 以内のものの凸包。東京駅の京葉線は地下で平面上だけ線路と交わるので外す。OSM の駅ポリゴンは駅舎の建物で、30 駅中 20 駅にしか無く大きさも揃わないので使わない。yamanote200.py の後に流す。引数は N02 の Station.geojson。

## why_ikebukuro.py

山手線 30 駅で、駅ポリゴンから 200 m の店の数を乗降客数 (国土数値情報 S12、2024 年度、乗換駅のまとまりで全社を合計) の Poisson 回帰で予想し、チェーンごとの内訳と並べる。区ごとのチェーンの割合も出す。yamanote_poly.py の後に流す。引数は S12 の NumberOfPassengers.geojson。

## p1_chain_rank.py、p2_private_lines.py、p3_head_office.py

池袋とファミリーマートの追加調査 (research_ikebukuro_familymart.md) のスクリプト。結果は `results/` に書き出す。
- p1_chain_rank.py: 山手線の駅ポリゴンから 200 m と 400 m のチェーン別の店数、ファミリーマートの割合、ファミリーマートを除いた順位。引数は出力先。
- p2_private_lines.py: 私鉄 10 路線の駅 (N02 の駅の線) から 400 m のファミリーマートの割合。トモニーは別に数える。引数は N02 の Station.geojson と出力先。
- p3_head_office.py: 旧本社 (サンシャイン60) と現本社 (msb Tamachi 田町ステーションタワーS) から 200 m、400 m、800 m のチェーン別の店数。locationsdb のページから取った開店日を店名で突き合わせて表示する。開店日は販売用のデータベースから取ったものなので、GeoJSON には入れない。引数は OSM の parquet の場所、locationsdb の JSON の場所、出力先。

## thumb_data.py、thumbs.mjs

サムネイルの候補 (thumbs.md) を描く。thumb_data.py は、池袋、田町、サンシャイン60、msb Tamachi のまわりの OSM の建物、道路、線路と、AllThePlaces の店、駅ポリゴンの 200 m の範囲、山手線の線路と駅ごとの店の数を、1 つの JSON に書き出す。座標は EPSG:6677 のメートルで、それぞれの中心からの差。thumbs.mjs は、その JSON から SVG の地図と文字を組み、Playwright で 1280x720 の PNG にする。

## make_opening_shot.py

冒頭のダイジェスト (opening.md) の 8 つのショットを `trial/shots/opening.json` に書き出し、立ち上げるメッシュの GeoJSON を `work/opening/cells.geojson` に書く。walk5_*.py の後、chocho.duckdb のある所で `python make_opening_shot.py <このプロジェクトのディレクトリ> <出力 JSON>` と流す。動きの秒は、手元の VOICEVOX (127.0.0.1:50021) に各セリフを読ませて測った長さから決める。写真は `work/photos/` を読む。書き出しはリポジトリの根から `node packages/renderer/dist/src/render.js <プロジェクト>/trial/shots/opening.json --project <プロジェクト> --out <プロジェクト>/trial/out/opening`。書き出したら、見る人が開く `opening/candidates/opening.mp4` に毎回コピーして上書きする (trial/out は作業用で、人が見る場所ではない)。

## walk5_iso.py、walk5_count.py、walk5_summary.py

徒歩 5 分圏 (idea.md の本来の物差し)。

- walk5_iso.py: 国勢調査 2020 の 250 m メッシュ (estat-census-mesh-250m-2020 の T001102) のうち、中心が 23 区に入る 8,245 個 (区の境界が重なる所の 35 個は 2 回入る) について、自前の Valhalla の徒歩 5 分の到達圏を取り、1 メッシュ 1 行の JSONL に書く。既定の宛先はこの機械の NodePort (127.0.0.1:30113)。公開の valhalla.yuiseki.net は Cloudflare のボット判定の後ろにあり、スクリプトからは 403 になる。判定は切らない。全部で約 30 分。
- walk5_count.py: 到達圏ごとに、AllThePlaces の 5 チェーンの店を数え、チェーン別の数、HHI、先頭のチェーンを出す。`results/walk5_cells.csv` と `walk5_cells.geojson` (到達圏の形) に書く。
- walk5_summary.py: 一番多い町、住む人あたり、1 社だけの町、競争の激しい町、コンビニ砂漠、区ごとの先頭のチェーンを `results/walk5_summary.md` に書く。砂漠は直線で一番近い店までの距離で決める。到達圏が 0.15 km² より小さいメッシュが 164 個あり (団地やタワーマンションの敷地の道が歩ける道のデータに無いとみられる。芝浦四丁目は 95 m 先に店があるのに到達圏に入らない)、徒歩 5 分圏の店が 0 というだけでは砂漠と言えないため。
- walk5_zoning.py: メッシュの中心の用途地域 (mlit-toshi-keikaku-jp の fy2025 youto、CC BY 4.0) ごとに、徒歩 5 分圏の店の数の中央値と、一番近い店まで直線 400 m 以上に住む人の割合を出す。`results/walk5_zoning.csv` に書く。walk5_summary.py の後に流す。
- walk5_wards.py: 23 区ごとに、店の数、面積あたり、住む人 1 万人あたり、平日の昼の人口 1 万人あたり、住む人から見た徒歩 5 分圏の店の数、400 m 以上に住む人の割合、チェーンの割合を `results/walk5_wards.csv` に書く。walk5_summary.py と daypop.py の後に流す。
- walk5_expected.py: 徒歩 5 分圏の店の数を、昼と夜の人口 (人流データを到達圏に面積で配る)、住む人、500 m 以内の駅の乗降客数 (S12)、駅までの距離、到達圏の広さから負の二項回帰で予想し、予想より多い町と少ない町を `results/walk5_expected.md` に、メッシュごとの値を `walk5_expected.csv` に書く。walk5_zoning.py の後に流す。2 つ目の引数は S12 の NumberOfPassengers.geojson (UTF-8)。pandas が anaconda の numexpr を拾って落ちるときは `uv run --python-preference only-managed` で流す。
- walk5_check.py: walk5_expected.py の「人が多いのに店が少なく、建てられる用途地域の町」の上位 15 を、地理院タイルの空中写真 (z17、1.2 km 四方) に徒歩 5 分圏、店、スーパー、駅、1 km メッシュを重ねて `work/check/` に書き出し、1 km メッシュの中の大きな施設 (OSM) を `results/walk5_check.md` に書く。タイルは `work/gsi_tiles/` に置いて使い回す。目視の判定は research_walk5.md。
- walk5_battle.py: 一番壮絶な出店バトル。違うチェーンが一番近い組 (OSM の建物で、同じ建物の中かを分ける)、同じチェーンが一番近い組、3 大チェーンがそろう半径 100 m と 150 m の円に店が一番多い所、乗降の少ない駅なのに店が多い所 (S12) を `results/walk5_battle.md` と `walk5_battle_spots.csv` に書く。walk5_wards.py の後に流す。引数は出力先、OSM の parquet、S12 の NumberOfPassengers.geojson (UTF-8)。
- spot_photo.py: 指定した地点の 500 m 四方を、地理院タイル (z18) に半径 100 m と 150 m の円と 5 チェーンの店を重ねて書き出す。
