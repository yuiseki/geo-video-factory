# 本編の組み立て方

章は互いに独立している。`body/chNN/render.py` は `body/common.py`、`body/out/chNN/` (声)、`tmp/.cache/` の下絵とデータだけを読み、`body/chNN/candidates/chNN.mp4` (音声付き) を書く。題とサムネイルは、どの章も読まない。

## 1 つの章だけを作り直す

```bash
P=projects/2026/12/23/shinkansen-detours
python3 $P/body/narration.py 4                 # 語りを変えたとき。script.md の「## 4.」を読む
python3 $P/body/ch04/render.py --stills        # 場面ごとの静止画の一覧で確かめる
python3 $P/body/ch04/render.py --stills 12 30  # 秒を指定して確かめる
python3 $P/body/ch04/render.py                 # 書き出す
$P/body/join.sh                                # つなぎ直す
```

母艦で流すときは、必ず `systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% -- env NUMPY_MADVISE_HUGEPAGE=0` で囲む。MacBook で描くときは `docs/setup/remote-render.md` のとおりに `scripts/remote_render.sh $P --cache route-terrain --cache shinkansen-detours -- $P/body/render_chapters.sh 01 02 03` を使う。声の合成は母艦だけで行う。

## 何をどこで変えるか

- 冒頭の 1 分: `opening/script.md` (語り) と `opening/compose.py` (画)。声は `narration.py opening`。上の見出しと大きな字幕は `common.run(big=True)` が描く。
- 章の順番、章を抜く、冒頭を外す: `body/join.sh` の先頭の PARTS だけ。
- 語り: `script.md` の「- 「...」」の行。画の中の時刻は、語りの一部の言葉 (`v.at('...')`) に合わせてある。その言葉を消すと、描画は黙ってずれずに止まる。
- 読み間違い: `body/narration.py` の RESPELL (表記の置き換え) と KANA (読みの置き換え)。全行の送った文とカナは `body/out/kana_all.txt` に出る。
- 色、字幕、出典の帯、地図のカメラ、線、断面、引用の札: `body/common.py`。変えたら全部の章を描き直す。
- 文字の大きさ: 字幕は 80 px の 1 行。長い文は `common.py` の `chunks` が句読点で分け、`quiet` が声の切れ目に合わせる。図の中の文字は 56 px より小さいと止まる。
- 描き出す前に `python3 body/chNN/render.py --check` (冒頭は `opening/compose.py --check`) で、文字の重なり、はみ出し、字幕の裏に入った文字が 0 件かを確かめる。文字と線や点のぶつかりは見つけないので、`--stills` を目で見る。字幕の分け方のテストは `cd body && python3 -m unittest test_common`。
- 動画の題を画面に出す所: `body/common.py` の QUESTION だけ (冒頭の見出しと 8 章が使う)。

## 下絵とデータを作り直す

- 地図の下絵 (陰影と標高): `python3 body/build_maps.py` (`tmp/.cache/shinkansen-detours/base-*.png`)。範囲は `common.py` の SPEC。関ケ原を通る 3 本の線は `python3 body/build_maps.py gap`。
- 線路の形と倍率: `trial/05_detours_nationwide.py` (`tmp/.cache/route-terrain/shinkansen_tracks.json`、`shinkansen_detours.json`) のあとに `python3 trial/09_station_on_track.py` (`tmp/.cache/shinkansen-detours/tracks_on_track.json`、`detours_on_track.json`)。画が読むのは 09 の出力。09 は駅を線の上に下ろし直し、倍率が 1 を下回る組が無いことを確かめる。
- まっすぐの線の下の地面の高さ: `python3 trial/08_straight_profiles.py` (`tmp/.cache/shinkansen-detours/straight_profiles.json`)。
- 名古屋と京都の断面、いちばん低い越え方、雪: `trial/02_profile.py`、`03_lowest_gap.py`、`04_snow.py`。

## 何章もまとめて描くとき

同じ企画で `scripts/remote_render.sh` を同時に 2 本以上流さない。呼ぶたびに `candidates/` を丸ごと送り返して持ち帰るので、別の実行が描いている mp4 を、終了コード 0 のまま壊す。並列は、1 回の実行の中で `body/render_chapters.sh` が行う (3 章ずつ)。

```bash
ffmpeg -v error -i $P/body/ch04/candidates/ch04.mp4 -f null -   # 何も出なければ、最後まで復号できている
```

## 概要欄に書くもの

- 音声: VOICEVOX:四国めたん
- 線路: © OpenStreetMap contributors
- 標高: 国土地理院 地理院タイルを加工
- 雪: 気象庁の平年値
- 写真は使っていない (`body/credits.json` は無い)
