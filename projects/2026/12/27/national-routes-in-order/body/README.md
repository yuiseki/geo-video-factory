# 本編の作り方

部品は loop-railways の `body/common.py`、`body/narration.py` をそのまま読み込み、違う所だけをこのフォルダに置く。

1. `python3 body/prepare.py`: 下絵とデータを `tmp/.cache/national-routes-render/` に置く。1 回だけ。trial の結果 (道の網、国道の線、つなぎ) が先に要る。`data`、`relief`、`photos`、下絵の名前を渡すと、その分だけ作る。
2. `python3 body/narration.py kana`: 声を作らずに、全部の行の読みを出す (数秒)。直してから `python3 body/narration.py` で声を作る。
3. `python3 body/chNN/render.py --stills` と `--check`: 場面の静止画と、文字の重なりの検査。冒頭は `opening/compose.py`。
4. `body/render_chapters.sh`、`body/join.sh`: 書き出して、つなぐ。
5. リポジトリのルートで `python3 scripts/place_release.py projects/2026/12/27/national-routes-in-order <公開枠>`。

色の意味: 水色は国道、藤色は国道から国道への移動、青緑の点線は海の上の国道、朱は車で通れない所と使われていない番号。`body/common.py` の先頭にある。

描き方の注意:

- 16 号の線には輪の内側へ延びる道も含まれるので、`loop_parts` で輪だけを選ぶ。
- 289 号の、まだ開通していない新しい道は白で描き、開いている道 (水色) と分ける。
- 174 号の昔の道筋は、いまの道の線から描いた目安。
