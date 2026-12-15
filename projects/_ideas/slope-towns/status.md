# 日本でいちばん坂の多い町はどこか？
- 段階: Packaging
- 判断: Go
- 理由: 住民の家のまわりの道の急さで測ると、日本一は熱海市 (36.9 %) で長崎市 (19.2 %) のほぼ 2 倍、函館市は 1.2 % で平らな町の側、神戸市は横浜市と並ぶか下、という通説を覆す発見が 3 つある。長崎市は階段の長さで 2 位の 2 倍以上という別の顔もある。勾配の計算は暗峠と OSM の incline タグで確かめ、50 m で切っても上位は変わらない。道路構造令、長崎市の 17 % の条例、ギネスの測り方、江戸の坂の名前、斜面移送システムなど、原文で照合した雑学で 9 章を組める
- 確かめた成果物: idea.md、research/findings.md、research/trivia.md、research/rank_N40_s20_t10.csv、research/rank_N160_s20_t10.csv、research/rank_N40_s50_t10.csv、research/incline_check.csv、trial/01_sample_cells.py、trial/02_extract_roads.py、trial/03_road_slopes.py、trial/04_validate_kuragari.py、trial/05_rank.py、trial/06_validate_incline.py、trial/07_extras.py、trial/top_cities.txt、原文 /home/yuiseki/Workspaces/tmp/_research/imozuru/slope-towns/ (report.html)
- 未解決の課題:
  - 低地、谷の企画、渋谷の谷の回と公開日を隣り合わせない
  - 小樽市は DEM5A がほぼ無く 10 m DEM で測ったので、過小評価の側にずれている可能性がある
  - 暗峠の最大勾配の道路管理者の測定値は見つかっていない (報道の 37 %、40 % 超のみ)
  - 長崎市の階段の長さは OSM の書き込みに頼る。市の階段の数などの公式の値と未突き合わせ
  - 長崎市の市街地に占める斜面地の割合 (4 割以上、約 7 割、43.0 %) の市の原典が未取得
  - 長崎の自転車の保有台数が全国最低クラス、ごみ収集が数億円多い、の一次資料が未確認。国勢調査の通勤通学の自転車の割合と坂の指標を比べる章は作れそうだが、まだ計算していない
  - 軍港と造船の町 (呉、佐世保、横須賀、室蘭) が並ぶ理由は仮説で、資料の照合はこれから
  - 人口 10 万人未満の町村は熱海などの追加分しか測っていない
- 次の役割と作業: Packaging (クリエイティブディレクター) が題とサムネイルの候補を作る。答えを題とサムネイルで明かさない。
## 履歴
- 2026-12-15 Exploration Go: 289 市区の道の勾配で熱海が 1 位、函館は 1.2 %、神戸は横浜と並ぶ、長崎は階段の町、を確かめた
