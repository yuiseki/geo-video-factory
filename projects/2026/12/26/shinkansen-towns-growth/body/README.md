# 本編の作り方

部品は loop-railways の `body/common.py`、`body/narration.py` をそのまま読み込み、違う所だけをこのフォルダに置く。

1. `python3 body/prepare.py`: 下絵とデータを `tmp/.cache/towns-growth-render/` に置く。1 回だけ。`tmp/.cache/loop-railways-render/` (全国の下絵) が先に要る。街の人口は `projects/_ideas/shinkansen-towns-growth/research/towns.csv` を読む。空中写真は、昔も今も色を抜いて明るさをそろえる。
2. `python3 body/narration.py kana` で読みを確かめ、`python3 body/narration.py` で声を作る。
3. `python3 body/chNN/render.py --stills` と `--check`。冒頭は `opening/compose.py`。
4. `body/render_chapters.sh`、`body/join.sh`。
5. リポジトリのルートで `python3 scripts/find_empty_frames.py`、`python3 scripts/place_release.py`。

色の意味は `body/common.py` の先頭にある。
