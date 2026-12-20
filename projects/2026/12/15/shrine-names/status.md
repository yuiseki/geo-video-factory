# なぜお稲荷さんはこんなに身近なのか？ 日本でいちばん多い神社を数えると
- 段階: Production
- 判断: Go
- 理由: 予想を裏切る発見が 2 つ、実データと公的資料で確かめられた。1 つ目は「稲荷か八幡か」の 1 位が数え方 (祠まで数えるか、境内のある社か) で入れ替わること。2 つ目は割合の 1 位で日本が八幡・天神・神明・諏訪・稲荷などに塗り分けられ、埼玉では氷川・久伊豆・香取が川で分かれること。Packaging で全角 40 文字上限のタイトル案 7 本 (`titles.md`) と、実データ地図を使ったサムネイル候補 6 案 (`thumbs.md`、`thumbnails/candidates/A〜F.jpg`、`_small.png`)、Prototyping で冒頭 47.39 秒 (`opening/candidates/opening.mp4`) を作成し、アイデア卒業のうえ Production へ進んだ。
- 確かめた成果物: idea.md、research/findings.md、research/trivia.md、research/data/、research/maps/、trial/01〜06、titles.md (7 案)、thumbs.md (6 案)、packaging/thumbs.py、thumbnails/candidates/ (A〜F の 6 枚 + `_small.png`)、opening/ (narration.py、compose.py、credits.txt、opening.md、voice/timing.json、candidates/opening.mp4)、script.md（全 10 章・`yomiyasu`・`nihongo`・`natural-japanese` で推敲・検品済み）
- 未解決の課題:
  - サムネイルの形: 神社の名前の分布は 1 つの形になりにくい。日本列島を稲荷と八幡の 2 色で塗り分ける形を主にする。
  - OSM の網羅率が都道府県で 11% から 286% まで違う。割合の地図でも、網羅率の低い県 (大分、福島、新潟、山梨、栃木、岐阜、高知) と分母の小さい県 (富山、山梨、佐賀、大分、宮崎、沖縄) は揺れる。各県の神社庁の神社名簿など、県別の系統の数で 2〜3 県を突き合わせたい。
  - 東日本の稲荷 1 位は祠の書き込みの影響が大きい。動画では「祠まで含む地図」と「境内のある社に限る地図」の 2 枚を並べる。
  - 諏訪が新潟で長野より割合が高い理由の史料が未調査。
  - 熊野の社数 2,697 と 2,693 の食い違い、鶴岡八幡宮の年と道真の没年、八幡神の記紀不在、伏見稲荷の単立は未照合。
  - 久伊豆は OSM に 14 社しかなく (実際は数十社あるとされる)、すみ分けの地図では氷川と香取が主役になる。
- 次の役割と作業: 脚本家として本編台本 (`script.md`) を確定した。次はお嬢様の台本確認を経て、開発者として本編の音声合成 (`body/narration.py`) と本編映像の合成へ進む。
## 履歴
- 2026-12-15 Exploration Go: 1 位が数え方で稲荷と八幡に入れ替わることと、名前の割合で日本が塗り分けられること (氷川の集中は公的資料と一致) を確かめた。
- 2026-12-15 軸の組み直し: お嬢様の指摘で、2026-11-18 の稲荷の下書きの問いを軸にした (小さな社では稲荷が八幡の 4 倍という発見が答えになる)
- 2026-12-16 Packaging Go: タイトル 7 案 (全角 38.0〜39.5 文字・ネタバレ無し) と実データ地図サムネイル 6 案 (A 稲荷vs八幡・B 神様の勢力図・C お稲荷さん朱色マップ・D 調査票/1位逆転・E 埼玉氷川/香取・F あなたの地元の神社) を描画・目視確認済み。
- 2026-12-18 Prototyping 試作完了: 冒頭 47.39 秒プロトタイプ (`opening/candidates/opening.mp4`, 1920x1080 30fps H.264 + MP3 stereo 48kHz, VOICEVOX 四国めたん標準速度ナレーションのみ `-14.3 LUFS`, `check_video_colors.py` 0 findings) を実データ (OSM 神社・河川・47 都道府県・国土地理院タイル) で合成し、全 5 カット目視検品済み。タイトル 7 案・サムネイル 6 案は未絞り込みで全案整合。
- 2026-12-19 アイデア卒業・Production 開始: `projects/_ideas/shrine-names` から `projects/2026/12/15/shrine-names` へ `git mv` で移動 (`opening/compose.py` のパス解決も更新)。本編台本 `script.md`（全 10 章・語り 122 行）を執筆し、`yomiyasu`・`nihongo`・`natural-japanese` の 3 スキルで推敲・検品した。
