# サンタは一晩で日本の子ども全員に届けられるか？

- 段階: Prototyping
- 判断: Pending (冒頭 v0.1 を持ち主の目視待ち)
- 理由: 子どものいる 127,058 マスを回る道は約 20 万 km (地球 4.9 周)。日本の夜 12 時間で時速 1 万 6,000 km、1 人 3 ミリ秒。いちばん遠回りさせるのは小笠原の子どもで、北大東村から 1,083 km。平凡な主題 (5 体とも出した) だが、実際の子どもの分布で道を引いた答えと、日本のコンビニ 4 万店の巡回の記録、三太九郎、NORAD の起源話などの雑学で厚みが出る。9 章の案を research/findings.md に書いた。クリスマス (12 月 20〜25 日ごろ) に公開する。
- 確かめた成果物: research/findings.md、research/trivia.md、trial/santa_route.py、trial/route_summary_census2020.json (道の全マスの順は tmp/.cache/santa-route/route.csv、コミットしない)、titles.md (全角 40 文字ルール準拠の 7 案)、thumbs.md、packaging/thumbs.py、thumbnails/candidates/ (A〜F の 6 案 + _small.png、すべて 1280x720 JPG、2 MB 未満)
- 未解決の課題: 分けて解いた道が最短からどれだけ長いか (数 % と見込む)。trivia.md の未照合の項目 (NORAD の公式資料、三太九郎の原典、トナカイの速さ)。道を地図に描く絵の作り方 (Prototyping)。
- 次の役割と作業: 持ち主が opening/candidates/opening.mp4 (v0.1、60 秒) を見て、続きを見たいかを判断する。通れば、持ち主が titles.md (7 案) と thumbs.md (6 案) から A/B テスト用の 3 案ずつを選び、Production へ。冒頭の狙いと割り付けは opening.md。

## 履歴

- 2026-12-15 Ideation と Selection Go: 5 体のブレインストーミングの候補から持ち主が選んだ
- 2026-12-15 Exploration Go: 道 197,367 km、小笠原が最大の遠回り、雑学 77 項目、9 章の案
- 2026-12-15 シリーズ「地理異変探索室」(持ち主の判断): 全部の回の冒頭と結びに、異変のせりふを入れる。この回の異変の種類: 起こしてみる異変。冒頭の言い方の見本: 「今夜は、こちらから日本に異変を起こします。サンタに、子どものいる全部の家を回ってもらいます。」 結び: (起こした異変の結果を 1 文で) 続けて「あなたの街の異変を、コメントで教えてください」。せりふは見本で、台本の担当が本編の事実に合わせて確定する。異変と呼ぶのは現象と数字で、町や住む人に向けない (docs/plans/monetization.md の 20、23)
- 2026-12-16 Packaging Go: クリエイティブディレクターとして、全角 40 文字ルール準拠の題 7 案 (titles.md) と、実測 127,058 マスのルート (`route.csv`) から描いた洗練 3 世界観 × 2 案ずつのサムネイル 6 案 (thumbs.md、packaging/thumbs.py、thumbnails/candidates/A〜F + _small.png) を作成・目視検品した。答え (地球 4.9 周、時速 1.6 万 km、小笠原等) を明かさず、この段階では 3 案に絞らず Prototyping へ渡す。
- 2026-12-16 Prototyping v0.1: 演出家として冒頭 60 秒を書き出した (opening.md、opening/candidates/opening.mp4)。子どものマスが光り、与那国島から出発した道が大東島で太平洋へ飛び出して画面の外へ消え、3 つの謎 (行き先、道の長さ、12 時間) を答えなしで並べる。答えは明かしていない。
