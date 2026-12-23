# 駅からいちばん遠い町はどこ？

- 段階: Production
- 判断: Pending
- 理由: 声の入った通しの長編 `body/candidates/full.mp4` (10 分 49 秒) まで作った。冒頭の 1 分は 12-18 の試作を捨てて作り直した。お嬢様の試写を待つ。題とサムネイルは 12-16 の案のままで、今回の冒頭 (1 声目が南鳥島の 1,785 km) に合わせた見直しはしていない。
- 確かめた成果物: body/candidates/full.mp4 (1920x1080、30 fps、H.264 yuv420p、MP3 ステレオ 48 kHz 192 kbps、648.2 秒、-14.5 LUFS、最後まで復号できる、1.5 秒以上止まった画は無い)、opening/candidates/opening.mp4 (62.8 秒)、body/ch01〜ch07/candidates/chNN.mp4 (56.0、89.9、102.0、83.3、85.1、90.4、78.8 秒)、script.md と opening/script.md (出典と確かめた日付き)、body/out/kana_all.txt (全 125 行を読み、読みの直しは 10 件。「日本」はニホンと読ませた)、description.txt、opening.md、body/README.md、trial/prepare_body.py と tmp/.cache/farthest-from-station/body.npz、body.json、research/findings.md (数え直した値を追記)。scripts/check_video_colors.py の指摘は 0。
- 未解決の課題: 3 章が 102 秒で、目安の 100 秒を 2 秒越える。冒頭の 1 行目が 4.60 秒で、目安の 4.5 秒を 0.1 秒越える。出典の帯は 22 px で、画面の字 36 px 以上の決まりより小さい (ほかの企画の帯と同じ大きさ)。沖縄県営鉄道、静岡鉄道駿遠線、土飯線は線のデータが無く、模式図。坂東市の土飯線の戦時中の工事は二次資料だけなので「とされます」と語った。白糠線の廃止日は資料で 1 日割れるので年だけを語った。鉄道史は Wikipedia と運輸白書での照合で、一次資料 (官報、社史) には当たっていない。opening/narration.py、opening/fetch_assets.py、opening/credits.txt は 12-18 の試作の物で、いまは使っていない (消していない)。題とサムネイルの見直し。
- 次の役割と作業: お嬢様が body/candidates/full.mp4 を試写する。Go なら、題とサムネイルを今回の冒頭に合わせて見直し、公開日のフォルダへ移す。

## 履歴

- 2026-12-15 Ideation と Selection Go: 平凡度 4/5 の主題。駅データと 1 km メッシュがすぐ使える
- 2026-12-15 Exploration Go: 駅の無い市町村 494、首都圏にも 3 市。雑学約 83 項目、9 章の案
- 2026-12-16 Packaging 準備完了: trial/make_maps.py で全国距離キャッシュ (mesh_station_dist.parquet) と参考マップ 3 枚 (全国距離・首都圏空白地帯・駅なし市町村) を生成・目視確認済み
- 2026-12-16 Packaging Go: タイトル 7 案 (全角 36.5〜37.5 文字・ネタバレ無し) と実データ地図サムネイル 6 案 (A 全国距離・B 首都圏駅ゼロの穴・C 494市町村マップ・D 調査票/人口10万人超・E 半分1km対比・F あなたの家から何km) を描画・目視確認済み
- 2026-12-18 Prototyping Pending: 冒頭試作 `opening/candidates/opening.mp4`（40.37 秒、VOICEVOX 四国めたんノーマル・純ナレーション `-14.3 LUFS`）と `opening.md` を作成・目視検証済み。禁則色ゼロ、ネタバレ無し、タイトル 7 案・サムネイル 6 案全対応。お嬢様の試写と A/B 3 案選定待ち
- 2026-12-23 Production Pending: 冒頭を Shorts の文法で作り直し (63 秒、15 行)、本編 7 章と通しの長編 (10 分 49 秒、VOICEVOX 四国めたん) を作った。10 km 以上は 360 万人、駅の無い市町村は 1,741 のうち 489 に統一。沖縄県の形を海岸線で切り直した
