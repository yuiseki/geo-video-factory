# 駅からいちばん遠い町はどこ？

- 段階: Prototyping
- 判断: Go
- 理由: 日本人の半分は駅から 1.0 km 以内。駅の無い市町村は 494 で、沖縄市 (14.3 万人) が最大、本土では鹿屋市 (10.1 万人)。首都圏にも神栖市、綾瀬市、武蔵村山市がある。Packaging で全角 40 文字上限のタイトル案 7 本 (`titles.md`) と、実データ地図を使ったサムネイル候補 6 案 (`thumbs.md`、`thumbnails/candidates/A〜F.jpg`、`_small.png`) を作成し、縮小一覧での視認性とネタバレ無しを確認した。
- 確かめた成果物: research/findings.md、research/trivia.md (約 83 項目)、trial/station_distance.py と trial/station_distance_2020.json、trial/no_station_cities.py、trial/make_maps.py と trial/out/ (3 枚)、tmp/.cache/farthest-from-station/mesh_station_dist.parquet (177,859 メッシュ)、titles.md (7 案)、thumbs.md (6 案)、packaging/thumbs.py、thumbnails/candidates/ (A〜F の 6 枚 + `_small.png`)
- 未解決の課題: 各町の鉄道史は二次資料での照合 (trivia.md)。直線距離で道のりではない。駅データ.jp の利用規約に沿った出典の表記を確かめる。
- 次の役割と作業: Prototyping が冒頭 30 秒の試作を作り、その後持ち主が A/B テスト用の 3 案を選ぶ。

## 履歴

- 2026-12-15 Ideation と Selection Go: 平凡度 4/5 の主題。駅データと 1 km メッシュがすぐ使える
- 2026-12-15 Exploration Go: 駅の無い市町村 494、首都圏にも 3 市。雑学約 83 項目、9 章の案
- 2026-12-16 Packaging 準備完了: trial/make_maps.py で全国距離キャッシュ (mesh_station_dist.parquet) と参考マップ 3 枚 (全国距離・首都圏空白地帯・駅なし市町村) を生成・目視確認済み
- 2026-12-16 Packaging Go: タイトル 7 案 (全角 36.5〜37.5 文字・ネタバレ無し) と実データ地図サムネイル 6 案 (A 全国距離・B 首都圏駅ゼロの穴・C 494市町村マップ・D 調査票/人口10万人超・E 半分1km対比・F あなたの家から何km) を描画・目視確認済み
