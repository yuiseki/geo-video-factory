# 本編の組み立て方

章は互いに独立している。`body/chNN/render.py` は `body/common.py`、`body/scenes.py` と `body/out/chNN/` (声) だけを読み、`body/chNN/candidates/chNN.mp4` (音声付き) を書く。題とサムネイルは、どの章も読まない。

## 1 つの章だけを作り直す

```bash
P=projects/2026/12/23/joetsu-loop
python3 $P/body/narration.py 4                 # 語りを変えたとき。script.md の「## 4.」を読む
python3 $P/body/ch04/render.py --stills        # 場面ごとの静止画の一覧で確かめる
python3 $P/body/ch04/render.py --every 4.5     # 4.5 秒おきの一覧で、動きと重なりを確かめる
python3 $P/body/ch04/render.py                 # 書き出す
$P/body/join.sh                                # つなぎ直す
```

母艦で流すときは、必ず `systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% -- env NUMPY_MADVISE_HUGEPAGE=0` で囲み、同時に流すのは 2 本までにする。MacBook で描くときは `docs/setup/remote-render.md` のとおりに `scripts/remote_render.sh $P --cache route-terrain --cache joetsu-loop -- $P/body/render_chapters.sh 02 05` を使う。声の合成は母艦だけで行う。

## 何をどこで変えるか

- 冒頭: `opening/script.md` (語り) と `opening/compose.py` (画)。声は `narration.py opening`。冒頭だけは、声を 0.2 秒で始める。本編の章には影響しない。
- 章の順番、章を抜く、冒頭を外す: `body/join.sh` の先頭の PARTS だけ。
- 語り: `script.md` の「- 「...」」の行。画の中の時刻は、行の番号 (`L[n]`) と、語りの一部の言葉 (`v.at('...')`) に合わせてある。行を足したり消したりしたら、その章の `render.py` の `L[n]` を直す。言葉を消すと、描画は止まって知らせる。
- 読み間違い: `body/narration.py` の RESPELL (表記の置き換え) と KANA (読みの置き換え)。必ず誤る読みは WRONG に足す。全行のカナは `body/out/kana_all.txt` にまとめて読む。
- 色、字幕、出典の帯、地形の 3D、線路を描く部品: `body/common.py`。何章も使う場面の部品 (輪のカメラ、広い地形、線路の高さの図、山の模式図、案の札): `body/scenes.py`。変えたら、使っている章を描き直す。
- 文字の大きさ: 字幕は 80 px の 1 行。長い文は `common.py` の `chunks` が句読点で分け、`quiet` が声の切れ目に合わせる。図の中の文字は 56 px より小さいと止まる (出典の帯だけは別)。
- 描き出す前に `python3 body/chNN/render.py --check` と `python3 opening/compose.py --check` で、文字の重なり、はみ出し、字幕の裏に入った文字が 0 件かを確かめる。文字と線路、棒、点のぶつかりは検査に出ないので、`--stills <秒> ...` の絵を目で見る。テストは `cd body && python3 -m unittest test_common`。
- 動画の題を画面に出す所: `body/common.py` の QUESTION だけ (冒頭が使う)。

## 色の意味

- 朱: 1931 年の線路 (輪が 2 つある、いまは東京へ向かう線路) と清水トンネル
- 青緑: 1967 年の線路 (いまは新潟へ向かう線路) と新清水トンネル
- 藤色: 上越新幹線と大清水トンネル
- 白: 文字、決まり、計算の上のまっすぐな線
- 灰: ほかの線路、比べる相手

## 地形の 3D

GPU は使わない。標高タイルとシームレス空中写真を同じ画素の格子で切り出し、numpy と PIL だけで斜めに投影している (`common.py` の `Terrain` と `Camera`)。高さを強調した画には、左上に「高さを 2 倍に強調」「高さを 3 倍に強調」と出る。

## 素材を取り直す

- 下絵 (地形、空中写真、線路、海岸線): `python3 trial/04_video_rasters.py`。`tmp/.cache/joetsu-loop/` に `wide.npz`、`yubiso.npz`、`matsukawa.npz`、`yuzawa.npz`、`lines.json`、`coast.npz` を書く。線路の形は `tmp/.cache/route-terrain/` (`trial/02_loops.py` の出力) を読む。
- 写真は使っていない (`body/credits.json` は無い)。

## 何章もまとめて描くとき

同じ企画で `scripts/remote_render.sh` を同時に 2 本以上流さない。呼ぶたびに `candidates/` を丸ごと送り返して持ち帰るので、別の実行が描いている mp4 を、終了コード 0 のまま壊す。並列は、1 回の実行の中で `body/render_chapters.sh` が行う (2 章ずつ)。

```bash
$P/body/render_chapters.sh 01 04 07
ffmpeg -v error -i $P/body/ch04/candidates/ch04.mp4 -f null -   # 何も出なければ、最後まで復号できている
```

## 概要欄に書くもの

`description.txt` にある。音声は VOICEVOX:四国めたん。地形と空中写真は国土地理院、線路は OpenStreetMap contributors、海岸線は国土数値情報 (国土交通省) を加工。数値の出典は `script.md` の章ごとの「出典」にある。
