# 12月22日の深夜〜2027年1月3日の Shorts

伸びた型「知っている物 + なぜ・どこ + 意外な事実」を東海道の外で試す作品と、クリスマスの長編 3 本の問いを試す作品。公開の日時は projects/_release/_shorts/schedule.tsv だけに書く。日ごとの計画書は同じ場所の plan-*.md、読み方は reading.md。予定の表に無い回は、公開日が決まっていないか、出すのをやめた回 (扱いは stock-notes.tsv)。題はすべて「なぜ」か「もしも」の問いにする (推測の答えは「かもしれません」と話す)。公開の操作は行わない。

題、台詞、字幕は stories.txt。場面は christmas.py (クリスマスの 6 本)、railways.py (線路、駅、国道12号の 10 本)、atlas.py (公開済みの長編から道路、東西の境目、日本の中心の 6 本)、shinkansen.py (新幹線の駅の間の 5 本)、again.py (12 月 22 日の深夜に配信が止まった 2 本の作り直し)、history.py (昔の道、鉄道、街の成り立ちの 8 本。台本は stories-26.txt)。依頼書は BRIEF.md。

## 再生成

このディレクトリで、ホストの資源制限を掛けて実行する。必要な物は ../../23/shorts/README.md と同じ。

1. `python3 kana.py`: 全行の読みと、5 秒の枠に入らない行を調べる。
2. `bash synth.sh`: 音声を作る。1 本だけなら `python3 voices.py 本編/作品`。声は narrator.py が決め、四国めたんのノーマル、速さ 1.0 ([チャンネルの決まり](../../../../../docs/channels/geo-video-factory/README.md#声))。4.88 秒以上の行があると、早口にせずに止まるので、台詞を縮める。ここの 41 本は雀松朱司の声で完成していて、作り直さない。
3. `python3 preview.py 作品...`: 場面の一覧を out/ に作る。
4. `python3 render.py [作品]` と `python3 verify.py [作品]`: 書き出しと検査。
5. `python3 plan.py [日]`: schedule.tsv と notes-*.md から、日ごとの計画書、札の JSON、観測表、全場面の一覧を作る。計画書は手で直さない。`2027-01-building3d` は ../../23/shorts の 8 本 (公開日は未定)。記入済みの観測表は変えない。
6. `python3 -m pytest test_narrator.py test_stories.py`: 声と速さの決まり、台本の形、公開の時刻、判定と、計画書、札、台帳、読み方が予定の表と食い違っていないことを検査する。
7. `python3 judge.py`: 公開 48 時間後の判定。

## 公開日を決めていない在庫

- `stories-stock.txt` に台詞、`stock_scenes.py` に場面を書きます。材料は `python3 prep26.py stock` で作ります。

## 予定を変える手順

1. projects/_release/_shorts/schedule.tsv の行を足す、消す、時刻を直す。../shorts-ideas で作った回には、題材と仮説も書く (前に決めた物は probes.tsv にある)。1 日 10 本まで。決めるのは次の 1 日だけで、選び方は [実験計画](../../../../_release/_shorts/boed.md) の「毎晩の手順」。新しい日は plan.py の DAYS と、長編のある日は LONG_AT に足す。
2. その日の `notes-*.md` の説明を直す。比べる本数が変わったら reading.md も直す。
3. `python3 plan.py [日]` を流し、リポジトリの直下で `python3 scripts/shorts_stock.py` を流す。
4. `python3 -m pytest test_stories.py` が通ることを確かめる。
- ショート動画全体の在庫は [台帳](../../../../_release/_shorts/STOCK.md) にあります。リポジトリの直下で `python3 scripts/shorts_stock.py` を実行すると作り直せます。
