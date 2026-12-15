# 日本の中心はどこ？ 測り方で変わる

- 段階: Production
- 判断: Pending
- 理由: 冒頭 v0.1 (約 59 秒) を作った。西脇市の「日本のへそ」の看板 (CC BY 2.0) から始め、光る日本へ移り、7 つの中心のピンを語に合わせて岐阜、長野、静岡、海の上へ落とし、東京に ✕、半分の円と 100 年の動きは問いだけにした。サムネイル 6 案の約束は、どれも冒頭で守る (opening.md の対応)。
- 確かめた成果物: opening.md、opening/narration.py、opening/compose.py、opening/candidates/opening.mp4 (1920x1080、30 fps、H.264 + MP3)。titles.md、thumbs.md、thumbnails/thumbs.py、thumbnails/candidates/ (A-where、B-seven、C-not-tokyo、D-half-circle、E-navel、F-everyone、縮小の _small.png)。Exploration の成果物は research/ と trial/ のまま。
- 未解決の課題: 効果音と BGM が無い。日本全体の画で日本が左寄り。看板の撮影日と現存は未確認。3 案への絞り込みは冒頭の後 (thumbs.md と titles.md の「絞り込み」の覚え書き)。サムネイル B のピンの位置が答えに当たるかは、絞るときに持ち主が決める。E と T4 のへその由来は出典が未照合。Exploration から持ち越し: 過去と未来の円は都道府県の中の分布を 2020 年のまま伸縮させた近似。trivia.md は 2026-12-15 に照合した (照合済み 9 件、末尾に照合の記録)。台本で守ること: 統計局の人口重心は 1965 年からしか公表が無いので「1920 年から」と言わない。周波数の起源の年と発電機の社名は「明治の半ば」にとどめる。西脇市の 2 つのへその「測地系の違いが原因」は未照合。北陸新幹線の切り替えの境は新軽井沢 SP (鉄道・運輸機構の論文で照合)。江戸時代の国別人口 (edo_population.csv) はウィキペディアの表と全行一致したが原表は未見で、壱岐、対馬、蝦夷の 3 行が無い。台本では丸めた数で「陸奥と武蔵が 1、2 位」にとどめる。江戸時代の半分の円は国の位置が要るので未計算。
- 次の役割と作業: Production (脚本家、映像制作者)。research/findings.md の 9 章の案から、10 分を超える本編の台本を書く。冒頭 (opening/) の続きとして、7 つの中心を 1 つずつ埋め、東京、半分の円、100 年 (130 年) の動きを回収する。工程と品質ゲートは geo-video-production スキル。

## 履歴

- 2026-12-14 Ideation: backlog の B06 として入った
- 2026-12-15 Selection Go: PLATEAU を使わない全国の簡単なデータ分析として、明日以降の枠の多様さに合う
- 2026-12-15 Exploration Go: 半分の円の中心は長野県佐久市、半径 198 km。大阪と京都は入らない
- 2026-12-15 Exploration Revise: 本編を 10 分超にする方針に合わせ、章を足すため Exploration に戻した
- 2026-12-15 Exploration Go: 持ち主の案で「日本の中心はどこ？ 測り方で変わる」に広げた。7 つの中心、半分の円の 130 年、雑学 55 項目、9 章の案。slug を smallest-half-circle から centre-of-japan に変えた
- 2026-12-15 250 m メッシュで確かめた: 佐久市 197.86 km、2 位の根羽村のあたり 206.71 km、順位は変わらない
- 2026-12-15 Packaging Pending: 題 7 案から T1、T2、T3、サムネイル 6 案から B、C、D (A は対照で作った)。下絵は 1 km メッシュ人口の光る日本。持ち主の選択待ち
- 2026-12-15 Packaging Pending (v0.2): README の「6 案」に合わせ、サムネイル E (日本のへそ) と F (1億2614万人) を絵にし、題を使える 6 案にそろえ直した。3 案は変えない (B が答えに近すぎるなら E に替える)
- 2026-12-15 trivia.md の未照合の項目を一次資料で照合した (サブエージェント)
- 2026-12-15 Packaging Go: 題とサムネイルを 6 案ずつ。持ち主の方針で、この段階では 3 案に絞らない
- 2026-12-15 Prototyping Pending: 冒頭 v0.1 (約 59 秒)。看板の写真、光る日本、7 本のピン、東京の ✕、半分の円と 100 年の問い
- 2026-12-15 Prototyping Go: 持ち主が冒頭 v0.1 を見て、続きを見たいと選んだ
- 2026-12-15 Packaging の 3 案: サムネイル A、C、F (F の「真ん中」は赤)、題 T1、T2、T5 (持ち主)。projects/2026/12/14/centre-of-japan/ へ移して Production へ
- 2026-12-15 Production: 台本 v0.1 (script.md、9 章、約 12 分、チャート 5 本、場面ごとの画と写真)、写真 29 枚 (photos.md)。半分の円の 2010 年の跳びは、北の佐久の候補が南の根羽の候補を追い越したため (trial/two_candidates_by_year.py)。次は VOICEVOX の全行のカナ確認と、章ごとの画の試作
