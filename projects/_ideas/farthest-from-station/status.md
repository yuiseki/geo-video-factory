# 駅からいちばん遠い町はどこ？

- 段階: Prototyping
- 判断: Pending
- 理由: 冒頭試作 `opening/candidates/opening.mp4`（1920×1080、30 fps、40.37 秒、VOICEVOX 四国めたんノーマル・純ナレーション `-14.3 LUFS`）と設計書 `opening.md` を作成した。全 5 カットでネタバレ無し・禁則色ゼロ・タイトル 7 案およびサムネイル 6 案すべてとの接続を確認済み。持ち主の試写と、A/B テスト用のタイトル 3 案・サムネイル 3 案の選定待ち。
- 確かめた成果物: research/findings.md、research/trivia.md (約 83 項目)、trial/station_distance.py と trial/station_distance_2020.json、trial/no_station_cities.py、trial/make_maps.py と trial/out/ (3 枚)、tmp/.cache/farthest-from-station/mesh_station_dist.parquet (177,859 メッシュ)、titles.md (7 案)、thumbs.md (6 案)、packaging/thumbs.py、thumbnails/candidates/ (A〜F の 6 枚 + `_small.png`)、opening/narration.py、opening/fetch_assets.py、opening/compose.py、opening/credits.txt、opening/candidates/opening.mp4 (40.37 秒・目視および音声検証済み)、opening.md
- 未解決の課題: 各町の鉄道史は二次資料での照合 (trivia.md)。直線距離で道のりではない。駅データ.jp の利用規約に沿った出典の表記を確かめる。10 km 以上居住人口の表記（`findings.md` の 353 万人 vs `station_distance_2020.json` 3 帯域合算 360 万人）を本編で統一する。
- 次の役割と作業: 持ち主が `opening/candidates/opening.mp4` と `opening.md` を試写・確認し、Go 判断とあわせて A/B テスト用のタイトル 3 案 (`titles.md`)・サムネイル 3 案 (`thumbs.md`) を選ぶ。承認後に `projects/2026/12/27/farthest-from-station/` へ移動して Production へ進む。

## 履歴

- 2026-12-15 Ideation と Selection Go: 平凡度 4/5 の主題。駅データと 1 km メッシュがすぐ使える
- 2026-12-15 Exploration Go: 駅の無い市町村 494、首都圏にも 3 市。雑学約 83 項目、9 章の案
- 2026-12-16 Packaging 準備完了: trial/make_maps.py で全国距離キャッシュ (mesh_station_dist.parquet) と参考マップ 3 枚 (全国距離・首都圏空白地帯・駅なし市町村) を生成・目視確認済み
- 2026-12-16 Packaging Go: タイトル 7 案 (全角 36.5〜37.5 文字・ネタバレ無し) と実データ地図サムネイル 6 案 (A 全国距離・B 首都圏駅ゼロの穴・C 494市町村マップ・D 調査票/人口10万人超・E 半分1km対比・F あなたの家から何km) を描画・目視確認済み
- 2026-12-18 Prototyping Pending: 冒頭試作 `opening/candidates/opening.mp4`（40.37 秒、VOICEVOX 四国めたんノーマル・純ナレーション `-14.3 LUFS`）と `opening.md` を作成・目視検証済み。禁則色ゼロ、ネタバレ無し、タイトル 7 案・サムネイル 6 案全対応。持ち主の試写と A/B 3 案選定待ち
