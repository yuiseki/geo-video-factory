# サンタは一晩で日本の子ども全員に届けられるか？

- 段階: Production
- 判断: Go (持ち主が冒頭 v0.1 を見て「良い感じ」、2026-12-16。アイデアを卒業)
- 理由: 子どものいる 127,058 マスを回る道は約 20 万 km (地球 4.9 周)。日本の夜 12 時間で時速 1 万 6,000 km、1 人 3 ミリ秒。いちばん遠回りさせるのは小笠原の子どもで、北大東村から 1,083 km。平凡な主題 (5 体とも出した) だが、実際の子どもの分布で道を引いた答えと、日本のコンビニ 4 万店の巡回の記録、三太九郎、NORAD の起源話などの雑学で厚みが出る。9 章の案を research/findings.md に書いた。クリスマス (12 月 20〜25 日ごろ) に公開する。
- 確かめた成果物: research/findings.md、research/trivia.md、trial/santa_route.py、trial/route_summary_census2020.json (道の全マスの順は tmp/.cache/santa-route/route.csv、コミットしない)、titles.md (全角 40 文字ルール準拠の 7 案)、thumbs.md、packaging/thumbs.py、thumbnails/candidates/ (A〜F の 6 案 + _small.png、すべて 1280x720 JPG、2 MB 未満)
- 未解決の課題: 分けて解いた道が最短からどれだけ長いか (数 % と見込む)。trivia.md の未照合の項目 (NORAD の公式資料、三太九郎の原典、トナカイの速さ)。道を地図に描く絵の作り方 (Prototyping)。
- 次の役割と作業: Production (脚本家、映像制作者)。冒頭 v0.1 (opening.md、opening/candidates/opening.mp4、60 秒) を本編の頭に使い、research/findings.md の 9 章の案から 10 分を超える本編を作る。冒頭が残した 3 つの謎 (遠回りの行き先、道の長さ、12 時間で間に合うか) を本編で順に回収する。A/B テストの題とサムネイルの 3 案ずつの選択と仕上げは専門のエージェント (2026-12-16 から)。公開枠は projects/_release/2026-12/2026-12-24-santa-delivers-jp/。

## 履歴

- 2026-12-15 Ideation と Selection Go: 5 体のブレインストーミングの候補から持ち主が選んだ
- 2026-12-15 Exploration Go: 道 197,367 km、小笠原が最大の遠回り、雑学 77 項目、9 章の案
- 2026-12-15 シリーズ「地理異変探索室」(持ち主の判断): 全部の回の冒頭と結びに、異変のせりふを入れる。この回の異変の種類: 起こしてみる異変。冒頭の言い方の見本: 「今夜は、こちらから日本に異変を起こします。サンタに、子どものいる全部の家を回ってもらいます。」 結び: (起こした異変の結果を 1 文で) 続けて「あなたの街の異変を、コメントで教えてください」。せりふは見本で、台本の担当が本編の事実に合わせて確定する。異変と呼ぶのは現象と数字で、町や住む人に向けない (docs/plans/monetization.md の 20、23)
- 2026-12-16 Packaging Go: クリエイティブディレクターとして、全角 40 文字ルール準拠の題 7 案 (titles.md) と、実測 127,058 マスのルート (`route.csv`) から描いた洗練 3 世界観 × 2 案ずつのサムネイル 6 案 (thumbs.md、packaging/thumbs.py、thumbnails/candidates/A〜F + _small.png) を作成・目視検品した。答え (地球 4.9 周、時速 1.6 万 km、小笠原等) を明かさず、この段階では 3 案に絞らず Prototyping へ渡す。
- 2026-12-16 Prototyping v0.1: 演出家として冒頭 60 秒を書き出した (opening.md、opening/candidates/opening.mp4)。子どものマスが光り、与那国島から出発した道が大東島で太平洋へ飛び出して画面の外へ消え、3 つの謎 (行き先、道の長さ、12 時間) を答えなしで並べる。答えは明かしていない。
- 2026-12-16 Prototyping Go、アイデア卒業: 持ち主が冒頭 v0.1 を見て「良い感じです。アイデア卒業です。」。projects/_ideas/ から projects/2026/12/16/ へ移した。
- 2026-12-16 Production の場: 脚本家として台本 v0.1 (script.md、9 章、語り 78 行 3,571 字、本編 11.4 分、冒頭と合わせて約 12.4 分) を書き、語りを合成して全行のカナを読んだ (body/narration.py、body/out/kana_all.txt)。章ごとの音声 (body/split_chapters.py)、共有の部品 (body/common.py)、章の決めごと (body/STYLE.md)、共有の数 (body/prep_data.py、body/data/)、結合 (body/join.sh)、章の雛形 (body/ch01〜ch09) を用意した。章はサブエージェントが 1 章ずつ担う。
- 2026-12-16 本編 v0.1: 9 章をサブエージェントが 1 章ずつ書き出し、章をまとめる側で静止画を見て手直しを頼んだ (字幕と札の重なり、空の画面、色の意味)。字幕の部品は長い行を 3 行まで折り返し、それでも長い行は 1 文ずつにした。冒頭と 9 章をつないだ通しは body/candidates/full.mp4 (12 分 24 秒)。
