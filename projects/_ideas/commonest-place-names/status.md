# 日本でいちばん多い地名は何か？
- 段階: Prototyping
- 判断: Go
- 理由: 日本でいちばん多い大字・町の名前は「本町」(303 か所、46 都道府県) で、郵便番号データでも 312 か所で 1 位になり、上位 6 位までの順番も一致した。Packaging で全角 40 文字上限のタイトル案 7 本 (`titles.md`) と、実データ地図を使ったサムネイル候補 6 案 (`thumbs.md`、`thumbnails/candidates/A〜F.jpg`、`_small.png`) を作成し、縮小一覧での視認性とネタバレ無しを確認した。
- 確かめた成果物: idea.md、trial/01_count_names.py、trial/02_maps.py、trial/03_crosscheck_kenall.py、trial/out/*.png (6 枚)、research/trivia.md、research/findings.md、titles.md (7 案)、thumbs.md (6 案)、packaging/thumbs.py、thumbnails/candidates/ (A〜F の 6 枚 + `_small.png`)。
- 未解決の課題: 石川県で町がマチと読まれる理由の一次資料が無い (加賀藩の境と重なるのは観察だけ)。西日本に新田の名前が残らない理由も未検証。隅田 (2001)「地形用語としての谷と沢の分布」と笹原宏之『方言漢字』の原本は未取得。 valley-place-names (谷の地名は本当に窪地か) も「谷」の読みと物類称呼を雑学に使う。同じ雑学を両方の回に入れないよう、谷の読みの東西差はどちらか一方に寄せる。
- 次の役割と作業: Prototyping が冒頭 30 秒の試作を作り、その後持ち主が A/B テスト用の 3 案を選ぶ。
## 履歴
- 2026-12-15 Exploration Go: 本町 303 か所が 1 位、郵便番号データで照合済み。町と谷の読みの東西の境目の地図が山場になる。
- 2026-12-16 Packaging Go: タイトル 7 案 (全角 37〜39 文字・ネタバレ無し) と実データ地図サムネイル 6 案 (A 全国1位点群・B 石川/福井県境反転・C 沢と谷・D 調査票/黒塗り・E 新田東偏り・F マチかチョウか) を描画・目視確認済み。
