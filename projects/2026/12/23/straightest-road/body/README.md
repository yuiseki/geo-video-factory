# 本編の組み立て方

章は互いに独立している。`body/chNN/render.py` は `body/common.py`、`body/out/chNN/` (声)、`tmp/.cache/straightest-road-render/` (下絵と測った線) だけを読み、`body/chNN/candidates/chNN.mp4` (音声付き) を書く。題とサムネイルは、どの章も読まない。

## 1 つの章だけを作り直す

```bash
P=projects/2026/12/23/straightest-road
python3 $P/body/narration.py 4                 # 語りを変えたとき。script.md の「## 4.」を読む
python3 $P/body/ch04/render.py --stills        # 場面ごとの静止画の一覧で確かめる
python3 $P/body/ch04/render.py --stills 12 30  # 秒を指定して確かめる
python3 $P/body/ch04/render.py                 # 書き出す
$P/body/join.sh                                # つなぎ直す
```

母艦で流すときは、必ず `systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% -- env NUMPY_MADVISE_HUGEPAGE=0` で囲む。MacBook で描くときは `docs/setup/remote-render.md` のとおりに `scripts/remote_render.sh $P --cache straightest-road-render -- $P/body/render_chapters.sh 04` を使う。声の合成と下絵の用意は母艦だけで行う。

## 何をどこで変えるか

- 冒頭: `opening/script.md` (語り) と `opening/compose.py` (画)。声は `narration.py opening`。本編の章には影響しない。冒頭の最後のカメラと `body/ch01/render.py` の START は同じ値にしてある (暗転なしで本編へ流れ込むため)。
- 章の順番、章を抜く、冒頭を外す: `body/join.sh` の先頭の PARTS だけ。
- 語り: `script.md` の「- 「...」」の行。画の中の時刻は、語りの一部の言葉 (`v.at('...')`) に合わせてある。その言葉を消すと、描画は KeyError で止まる。
- 読み間違い: `body/narration.py` の RESPELL (表記の置き換え)。必ず誤る読みは WRONG に入れてあり、カナに出たら合成が止まる。全行の送った文とカナは `body/out/kana_all.txt`。
- 色、字幕、出典の帯、地図の描き方: `body/common.py`。変えたら冒頭と全部の章を描き直す。
- 文字の大きさ: 字幕は 80 px の 1 行。長い文は `common.py` の `chunks` が句読点で分け、`quiet` が声の切れ目に合わせる。図の中の文字は 56 px より小さいと止まる (出典の帯だけ `small=True`)。
- 描き出す前に `python3 body/chNN/render.py --check` (冒頭は `opening/compose.py --check`) で、文字の重なり、はみ出し、字幕の裏に入った文字が 0 件かを確かめる。文字と線や棒のぶつかりは見つけないので、静止画を目で見る。字幕の分け方のテストは `cd body && python3 -m unittest test_common`。
- 動画の題を画面に出す所: `body/common.py` の QUESTION だけ (冒頭が使う)。

## 色の意味

- 水色: 国道12号
- 朱色: 東3線と国道273号 (30.7 km の候補)
- 緑: 東5線と殖民区画
- 薄紫: 北海道にある 10 km 以上の直線の候補
- 白: そのほかの道、物差し、帯

## 下絵と測った線を作り直す

- `python3 body/prepare.py` (母艦で 1 回。`relief` `kanto` `data` `photos` `tokachi14` `even` `roads` で一部だけ)。出力は `tmp/.cache/straightest-road-render/` の陰影の PNG、空中写真の JPEG、`data.json`、`layers.json`。
- 読む物: `tmp/.cache/straightest-road/` にある trial の出力 (`segments.parquet`、`straight_runs_tol20.parquet`、`refined_w*_g60.csv`) と、地理院タイル (標高、seamlessphoto)。地理院タイルは `tmp/.cache/straightest-road/tiles/` に取り置く。OSM の公開サーバーは呼ばない。
- 十勝の広い空中写真 (`tokachi14`) は撮影の年と季節が混ざり、色が四角くまだらになる。`body/tone.py` で色を抜いて明るさをそろえた `tokachi14e` を使う。色のまま使うのは、1 回の撮影に収まる近くの写真だけ。
- 測り方そのものは `trial/` の脚本と `research/findings.md`。

## 何章もまとめて描くとき

同じ企画で `scripts/remote_render.sh` を同時に 2 本以上流さない。呼ぶたびに `candidates/` を丸ごと送り返して持ち帰るので、別の実行が描いている mp4 を、終了コード 0 のまま壊す。並列は、1 回の実行の中で `body/render_chapters.sh` が行う (3 本ずつ)。

```bash
scripts/remote_render.sh $P --cache straightest-road-render -- $P/body/render_chapters.sh opening 01 02 03 04 05 06 07
ffmpeg -v error -i $P/body/ch04/candidates/ch04.mp4 -f null -   # 何も出なければ、最後まで復号できている
```

## 概要欄に書くもの

- 音声: VOICEVOX:四国めたん
- 道路と線路の形: © OpenStreetMap contributors
- 地形と空中写真: 国土地理院 (地理院タイル)
- 海岸線: 国土数値情報 (国土交通省) を加工
- 写真は使っていない (`body/credits.json` は無い)
