# 本編の作り方

部品は loop-railways の `body/common.py`、`body/narration.py` をそのまま読み込み、違う所だけをこのフォルダに置く。

1. `python3 body/prepare.py`: 下絵とデータを `tmp/.cache/muroto-render/` に置く。1 回だけ。`tmp/.cache/muroto-missing-railway/` (trial の結果) と `tmp/.cache/loop-railways-render/` (全国の下絵) が先に要る。空中写真は色を抜いて明るさをそろえ、海は 1 色で塗る。
2. `python3 body/narration.py kana`: 声を作らずに、全部の行の読みを出す (数秒)。直してから `python3 body/narration.py` で声を作る (約 8 分)。
3. `python3 body/chNN/render.py --stills` と `--check`: 場面の静止画と、文字の重なりの検査。冒頭は `opening/compose.py`。
4. `body/render_chapters.sh`、`body/join.sh`: 書き出して、つなぐ。
5. リポジトリのルートで `python3 scripts/place_release.py projects/2026/12/26/muroto-missing-railway <公開枠>`。

色の意味は `body/common.py` の先頭にある。朱の点線は、標高から計算した仮の道筋 (`trial/04_route_model.py`) で、当時の設計図ではない。
