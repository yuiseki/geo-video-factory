# 企画の在庫から作る Shorts

`projects/_ideas/` の調査済みの企画から、1 本 30 秒の Shorts を作る。公開日は決めずに在庫へ入れる。台本と場面は企画ごとに `works/<企画>.py`、部品は `kit.py`、書き出しと検査は `engine.py`、書き方は [BRIEF.md](BRIEF.md)。

## 再生成

1. 県、市町村、湖の形を `tmp/.cache/shorts-kit/` に置く。`HF_DATA=<jp-admin の親フォルダ> python3 shapes.py`、リポジトリの直下で `python3 projects/2026/12/24/shorts-ideas/lakes.py`
2. `./run.sh kana|check|look|voice|render [企画...]`。企画を省くと全部
3. `python3 ledger.py`: 一覧 `projects/_release/_shorts/ideas-index.tsv` と覚え
4. リポジトリの直下で `python3 scripts/shorts_stock.py`: 台帳を作り直す

`../shorts/` の部品と、`tmp/.cache/gsi` の標高タイルを使う。声は VOICEVOX の雀松朱司、絵の書き出しは GPU 1。

書き出し (render) は GPU の動画の書き出しを使う。同時に開けるのは 8 本までなので、JOBS の合計を 6 までにする。超えると `incompatible client key` で止まる。済んだ作品は、台本と部品が同じなら飛ばす。
