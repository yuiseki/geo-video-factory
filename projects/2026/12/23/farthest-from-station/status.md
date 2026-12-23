# 駅からいちばん遠い町はどこ？

- 段階: Release
- 判断: Pending (公開物をそろえた。お嬢様の視聴と、題とサムネイルの選択を待つ)
- 理由: 声の入った通しの長編 `body/candidates/full.mp4` (10 分 49 秒) まで作った。冒頭の 1 分は 12-18 の試作を捨てて作り直した。お嬢様の試写を待つ。題とサムネイルは 12-16 の案のままで、今回の冒頭 (1 声目が南鳥島の 1,785 km) に合わせた見直しはしていない。
- 確かめた成果物: body/candidates/full.mp4 (1920x1080、30 fps、H.264 yuv420p、MP3 ステレオ 48 kHz 192 kbps、648.2 秒、-14.5 LUFS、最後まで復号できる、1.5 秒以上止まった画は無い)、opening/candidates/opening.mp4 (62.8 秒)、body/ch01〜ch07/candidates/chNN.mp4 (56.0、89.9、102.0、83.3、85.1、90.4、78.8 秒)、script.md と opening/script.md (出典と確かめた日付き)、body/out/kana_all.txt (全 125 行を読み、読みの直しは 10 件。「日本」はニホンと読ませた)、description.txt、opening.md、body/README.md、trial/prepare_body.py と tmp/.cache/farthest-from-station/body.npz、body.json、research/findings.md (数え直した値を追記)。scripts/check_video_colors.py の指摘は 0。
- 未解決の課題: 3 章が 102 秒で、目安の 100 秒を 2 秒越える。冒頭の 1 行目が 4.60 秒で、目安の 4.5 秒を 0.1 秒越える。出典の帯は 22 px で、画面の字 36 px 以上の決まりより小さい (ほかの企画の帯と同じ大きさ)。沖縄県営鉄道、静岡鉄道駿遠線、土飯線は線のデータが無く、模式図。坂東市の土飯線の戦時中の工事は二次資料だけなので「とされます」と語った。白糠線の廃止日は資料で 1 日割れるので年だけを語った。鉄道史は Wikipedia と運輸白書での照合で、一次資料 (官報、社史) には当たっていない。opening/narration.py、opening/fetch_assets.py、opening/credits.txt は 12-18 の試作の物で、いまは使っていない (消していない)。題とサムネイルの見直し。
- 次の役割と作業: お嬢様が body/candidates/full.mp4 を試写する。Go なら、題とサムネイルを今回の冒頭に合わせて見直し、公開日のフォルダへ移す。

## Release (2026-12-23)

ここが最新。上の「確かめた成果物」「未解決の課題」のうち、長さ、題とサムネイル、出典の行は古い。

- 公開物: projects/_release/2026-12/2026-12-26-farthest-from-station/ に video.mp4、description.txt、titles.md (3 案)、thumbnails/v5/ (3 枚と preview.png)、ab-result.md (空)
- video.mp4: 652.3 秒 (10 分 52 秒)、1920x1080、30 fps、-14.5 LUFS、ピーク -2.0 dBTP、最後まで復号できる。scripts/place_release.py で置き、章の時刻は各部分の実際の長さから作った
- 推す組み合わせ: 題 1 と 2-observation.jpg。サムネイルは scripts/v5_dec26_29.py で描き直せる
- 出典の確認 (research/source-check.md) で直した所: 3 章「国鉄から」を「国鉄やJRから」へ、4 章の「那覇駅が焼けて」を「大きな被害」へ、沖縄市に「もともと駅が無かった」を「県営鉄道の駅は無く、来ていたのは馬車軌道」へ、冒頭の「南鳥島にいるのは9人」を「国勢調査で数えられたのは9人」へ
- 確かめきれていない所: 土飯線の戦時中の工事と、県営鉄道の線路の幅は Wikipedia だけ。官報と社史には当たっていない
- 文字の大きさ: 原則 F に合わせて冒頭と全 7 章を描き直した (字幕 80 px の 1 行、地名と札 56 px 以上)。声と長さは変えていない。6 章の 47 都道府県の表は、上位 10 県と下位 5 都府県の大きい表と、47 枚の札に分け、全部の割合は概要欄に書いた。`render.py --check` の重なり、はみ出し、字幕の裏は 0 件
- 残り: お嬢様の目と耳での通しの確認。この見え方でよければ、残り 3 本 (shinkansen-detours、straightest-road、joetsu-loop) も同じ形で直す

## 履歴

- 2026-12-15 Ideation と Selection Go: 平凡度 4/5 の主題。駅データと 1 km メッシュがすぐ使える
- 2026-12-15 Exploration Go: 駅の無い市町村 494、首都圏にも 3 市。雑学約 83 項目、9 章の案
- 2026-12-16 Packaging 準備完了: trial/make_maps.py で全国距離キャッシュ (mesh_station_dist.parquet) と参考マップ 3 枚 (全国距離・首都圏空白地帯・駅なし市町村) を生成・目視確認済み
- 2026-12-16 Packaging Go: タイトル 7 案 (全角 36.5〜37.5 文字・ネタバレ無し) と実データ地図サムネイル 6 案 (A 全国距離・B 首都圏駅ゼロの穴・C 494市町村マップ・D 調査票/人口10万人超・E 半分1km対比・F あなたの家から何km) を描画・目視確認済み
- 2026-12-18 Prototyping Pending: 冒頭試作 `opening/candidates/opening.mp4`（40.37 秒、VOICEVOX 四国めたんノーマル・純ナレーション `-14.3 LUFS`）と `opening.md` を作成・目視検証済み。禁則色ゼロ、ネタバレ無し、タイトル 7 案・サムネイル 6 案全対応。お嬢様の試写と A/B 3 案選定待ち
- 2026-12-23 Production Pending: 冒頭を Shorts の文法で作り直し (63 秒、15 行)、本編 7 章と通しの長編 (10 分 49 秒、VOICEVOX 四国めたん) を作った。10 km 以上は 360 万人、駅の無い市町村は 1,741 のうち 489 に統一。沖縄県の形を海岸線で切り直した
- 2026-12-23 Release: 日付のフォルダへ移し、出典を確かめて直し、v5 のサムネイルと題を 3 案ずつ作り、公開枠に置いた
- 2026-12-23 お嬢様の判断 (B) で、この企画だけ先に文字を大きくして描き直し、公開枠の video.mp4 を差し替えた
