# 本編の作り方

1. `CENSUS_DIR=<T001142.parquet のあるフォルダ> python3 body/prepare.py`: 下絵とデータを `tmp/.cache/loop-railways-render/` に置く。1 回だけ。部分だけなら `relief`、`photos`、`data` を並べる。
2. `python3 body/narration.py <章の番号>`: `script.md` から声と読みを作る。読みは `body/out/chNN/kana.txt` で確かめる。直した章だけ作り直せばよい。`opening` は冒頭。
3. `python3 body/chNN/render.py --stills` と `--check`: 場面の静止画と、文字の重なりの検査。
4. `body/render_chapters.sh`: 冒頭と 8 章を 3 本ずつ書き出す。
5. `body/join.sh`: つないで `body/candidates/full.mp4` を作る。
6. リポジトリのルートで `python3 scripts/place_release.py projects/2026/12/26/loop-railways <公開枠>`: 時刻と音量を確かめて置く。

色の意味は `body/common.py` の先頭にある。
