# 12月22日の深夜〜26日の Shorts

伸びた型「知っている物 + なぜ・どこ + 意外な事実」を東海道の外で試す作品と、クリスマスの長編 3 本の問いを試す作品。公開順と読み方は projects/_release/_shorts/ の plan-2026-12-22-midnight.md と、plan-2026-12-23.md から plan-2026-12-26.md まで。出すのをやめた回は、日時を「未定」にして残す。題はすべて「なぜ」か「もしも」の問いにする (推測の答えは「かもしれません」と話す)。公開の操作は行わない。

題、台詞、字幕、公開の日時は stories.txt。場面は christmas.py (クリスマスの 6 本)、railways.py (線路、駅、国道12号の 10 本)、atlas.py (公開済みの長編から道路、東西の境目、日本の中心の 6 本)、shinkansen.py (新幹線の駅の間の 5 本)、again.py (12 月 22 日の深夜に配信が止まった 2 本の作り直し)、history.py (12 月 26 日の回。台本は stories-26.txt)。依頼書は BRIEF.md。

## 再生成

このディレクトリで、ホストの資源制限を掛けて実行する。必要な物は ../../23/shorts/README.md と同じ。

1. `python3 kana.py`: 全行の読みと、早口になる行を調べる。
2. `bash synth.sh`: 音声を作る。1 本だけなら `python3 voices.py 本編/作品`。
3. `python3 preview.py 作品...`: 場面の一覧を out/ に作る。
4. `python3 render.py [作品]` と `python3 verify.py [作品]`: 書き出しと検査。
5. `python3 plan.py [日]`: 12 月 22 日の深夜から 26 日までの公開順、札の JSON、観測表、全場面の一覧を作る。`2027-01-building3d` は ../../23/shorts の 8 本 (公開日は未定)。記入済みの観測表は変えない。計画書を手で書き換えた日 (`plan.py` の `HAND`、いまは 12 月 24 日) は、何も作り直さない。
6. `python3 -m pytest test_stories.py test_plan_hand.py`: 台本の形、公開の時刻、判定を検査する。
7. `python3 judge.py`: 公開 48 時間後の判定。

## 公開日を決めていない在庫

- `stories-stock.txt` に台詞、`stock_scenes.py` に場面を書きます。日時の欄は「未定」です。材料は `python3 prep26.py stock` で作ります。
- 公開日が決まったら、その日の stories へ行を移し、`judge.py` に札を足して、`plan.py` で計画書を作ります。
- ショート動画全体の在庫は [台帳](../../../../_release/_shorts/STOCK.md) にあります。リポジトリの直下で `python3 scripts/shorts_stock.py` を実行すると作り直せます。
