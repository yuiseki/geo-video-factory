# 日本でいちばん多い地名は何か？
- 段階: Prototyping
- 判断: Pending
- 理由: デジタル庁 ABR 実データ (大字・町 127,832 件) と都道府県境界・国土地理院陰影起伏から、冒頭 45.4 秒のオープニング試作 (`opening/candidates/opening.mp4`) を作成した。VOICEVOX 四国めたん(ノーマル・ID=2・標準速度 1.0・ナレーションのみ) の `/audio_query` 読みカナ検品、`scripts/check_video_colors.py` 0 findings、ネタバレ封印 (本町・303・46都道府県・割合等を非公開)、タイトル 7 案・サムネ 6 案全対応、実書き出し MP4 フレーム目視検品まで完了。お嬢様の視聴確認および A/B テスト用 3 案選定待ち。
- 確かめた成果物: idea.md、trial/01_count_names.py、trial/02_maps.py、trial/03_crosscheck_kenall.py、trial/out/*.png (6 枚)、research/trivia.md、research/findings.md、titles.md (7 案)、thumbs.md (6 案)、packaging/thumbs.py、thumbnails/candidates/ (A〜F の 6 枚 + `_small.png`)、opening/narration.py、opening/compose.py、opening/opening.md、opening/credits.txt、opening/voice/timing.json、opening/candidates/opening.mp4 (45.43 秒 / 1080p 30fps / H.264 + MP3 stereo / -14.5 LUFS)。
- 未解決の課題: 石川県で町がマチと読まれる理由の一次資料が無い (加賀藩の境と重なるのは観察だけ)。西日本に新田の名前が残らない理由も未検証。隅田 (2001)「地形用語としての谷と沢の分布」と笹原宏之『方言漢字』の原本は未取得。 valley-place-names (谷の地名は本当に窪地か) も「谷」の読みと物類称呼を雑学に使う。同じ雑学を両方の回に入れないよう、谷の読みの東西差はどちらか一方に寄せる。
- 次の役割と作業: お嬢様が `opening/candidates/opening.mp4` を確認して Prototyping の Go/やり直しを判断し、あわせてタイトル 7 案・サムネイル 6 案から A/B テスト用の 3 案を選ぶ。その後 Writing へ進む。
## 履歴
- 2026-12-15 Exploration Go: 本町 303 か所が 1 位、郵便番号データで照合済み。町と谷の読みの東西の境目の地図が山場になる。
- 2026-12-16 Packaging Go: タイトル 7 案 (全角 37〜39 文字・ネタバレ無し) と実データ地図サムネイル 6 案 (A 全国1位点群・B 石川/福井県境反転・C 沢と谷・D 調査票/黒塗り・E 新田東偏り・F マチかチョウか) を描画・目視確認済み。
- 2026-12-18 Prototyping 試作完了 (確認待ち): 実データ 127,832 件の 5 カット構成オープニング (`opening/candidates/opening.mp4`, 45.43 秒, 四国めたん標準速度ナレーションのみ, 色チェック 0 findings, ネタバレ無し, 全パッケージ案対応) を作成・目視検品済み。
