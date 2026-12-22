# 12月23〜25日の追加 Shorts 22 本

伸びた型「知っている物 + なぜ・どこ + 意外な事実」を東海道の外で試す作品と、クリスマスの長編 3 本の問いを試す作品。12 月 23 日に 2 本、24 日と 25 日に 10 本ずつ。公開順と読み方は projects/_release/_shorts/ の plan-2026-12-23.md、plan-2026-12-24.md、plan-2026-12-25.md。公開の操作は行わない。

題、台詞、字幕、公開の日時は stories.txt。場面は christmas.py (クリスマスの 6 本)、railways.py (線路、駅、国道12号の 10 本)、atlas.py (公開済みの長編から道路、東西の境目、日本の中心の 6 本)。依頼書は BRIEF.md。

## 再生成

このディレクトリで、ホストの資源制限を掛けて実行する。必要な物は ../../23/shorts/README.md と同じ。

1. `python3 kana.py`: 全行の読みと、早口になる行を調べる。
2. `bash synth.sh`: 音声を作る。1 本だけなら `python3 voices.py 本編/作品`。
3. `python3 preview.py 作品...`: 場面の一覧を out/ に作る。
4. `python3 render.py [作品]` と `python3 verify.py [作品]`: 書き出しと検査。
5. `python3 plan.py [日]`: 3 日分の公開順、札の JSON、観測表、全場面の一覧を作る。12 月 23 日は ../../23/shorts の 8 本を含む。記入済みの観測表は変えない。
6. `python3 -m pytest test_stories.py`: 台本の形、公開の時刻、判定を検査する。
7. `python3 judge.py`: 公開 48 時間後の判定。
