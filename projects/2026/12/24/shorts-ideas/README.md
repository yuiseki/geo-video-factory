# 企画の在庫から作る Shorts

`projects/_ideas/` の調査済みの企画から、縦型の Shorts を作る。長さは 30 秒以内で、場面の長さは声に合わせる (2026-12-26 より前の回は 5 秒 × 6 場面、2026-12-26〜30 に作った回には 30 秒を超える物がある)。作った時は公開日を決めずに在庫へ入れる。公開日は projects/_release/_shorts/schedule.tsv に書く (手順は [../shorts/README.md](../shorts/README.md) の「予定を変える手順」)。台本と場面は企画ごとに `works/<企画>.py`、部品は `kit.py`、書き出しと検査は `engine.py`、書き方は [BRIEF.md](BRIEF.md)。

## 再生成

1. 県、市町村、湖の形を `tmp/.cache/shorts-kit/` に置く。`HF_DATA=<jp-admin の親フォルダ> python3 shapes.py`、リポジトリの直下で `python3 projects/2026/12/24/shorts-ideas/lakes.py`
2. `./run.sh kana|check|look|voice|render [企画...]`。企画を省くと全部。`企画/作品` と書くと、その 1 本だけ
3. `python3 ledger.py`: 一覧 `projects/_release/_shorts/ideas-index.tsv` と覚え
4. リポジトリの直下で `python3 scripts/shorts_stock.py`: 台帳を作り直す

`../shorts/` の部品と、`tmp/.cache/gsi` の標高タイルを使う。声は VOICEVOX の四国めたんのノーマル、速さは 1.0 ([チャンネルの決まり](../../../../../docs/channels/geo-video-factory/README.md#声)、コードは ../shorts/narrator.py)、絵の書き出しは GPU 1。

書き出し (render) は GPU の動画の書き出しを使う。同時に開けるのは 8 本までなので、JOBS の合計を 6 までにする。超えると `incompatible client key` で止まる。済んだ作品は、台本と部品が同じなら飛ばす。

2026-12-26 より前に作った回は雀松朱司の声のまま残す。`voice` は、台詞を変えた回だけを四国めたんで作り直す。概要欄の声の行は、音声と一緒に残した記録 (out の voice.txt と、場面の長さの frames.json) から書く。
