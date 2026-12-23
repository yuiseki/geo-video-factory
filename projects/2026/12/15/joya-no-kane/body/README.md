# 本編の作り方と、章ごとの差し替え

冒頭 (`../opening/`) と 9 つの章 (`ch01/` 〜 `ch09/`) は、それぞれ単独で音声付きの mp4 を書く。`join.sh` はそれを順につなぐだけ。

## 1 章だけ直す

パスはこのディレクトリから。例は 5 章。

1. 語りを直すなら `../script.md` の 5 章の「語り」を書き換え、`python3 narration.py 5` (VOICEVOX が要る)。`out/ch05/kana.txt` で読みを確かめ、誤読は `narration.py` の `RESPELL` に足す。直していない行の声は使い回す。
2. 画を直すなら `ch05/render.py`。`python3 ch05/render.py --stills` で場面の一覧、`--at 12.5` で 12.5 秒の 1 枚を `ch05/candidates/` に書く。
3. `python3 ch05/render.py` で `ch05/candidates/ch05.mp4`。
4. `./join.sh` で `candidates/full.mp4`。

描画機に頼むときは、リポジトリのルートから (ホストは `GEO_RENDER_HOST`、使い方は `docs/setup/remote-render.md`):

    scripts/remote_render.sh projects/2026/12/15/joya-no-kane --cache joya-no-kane -- python3 projects/2026/12/15/joya-no-kane/body/ch05/render.py

全部を描き直すときは `body/render_all.sh` (3 つずつ並列。`render_all.sh ch03 ch05` のように選べる)。

画の時刻は、語りの中の言葉で決めている (`ch.at(行, "言葉")`)。語りからその言葉が消えると、黙ってずれずに止まる。

## 決めている場所

- 章の順番と一覧: `join.sh` の `PARTS`。冒頭や章を別の版に替えるときも、ここのパスだけを変える。
- 題とシリーズ名: `common.py` の `TITLE` と `SERIES`。サムネイルは本編から参照しない。
- 色と意味、字幕、出典の帯、地図の下絵: `common.py`。
- 字の大きさ: `common.py` の `SUB` (字幕 80 px、1 行ずつ) と `MIN` (画の字 56 px 以上。小さい字を書くと止まる)。大事な数は 160 px 以上。`render.py --check` が、字の重なり、はみ出し、字幕の場所への入り込みを数える。
- 写真とイラストの取得元と作者とライセンス: `credits.json` (`fetch_materials.py` が書く)。

## はじめから作る

1. 音の条件 (鐘の音、減り方、聞こえる仮定) は `../trial/bell_model.py` の 1 か所で決めている。変えたら `../trial/03_distance.py --name gsi --temples <gsi_temples.parquet>`、`08_sensitivity.py`、`09_export_render_cache.py --skip-outlines` の順に流し直す。
   はじめから作るときは `python3 ../trial/09_export_render_cache.py --admin <jp-admin-2026-09 の data> --boundary <estat-boundary-2020 の data/parquet>` で `tmp/.cache/joya-no-kane/` に描画用の軽いデータを書く。
2. `python3 fetch_materials.py` で写真とイラストを `assets/` に取る。
3. `python3 narration.py` で全章の声、`python3 ../opening/narration.py` で冒頭の声。
4. 各章の `render.py` と `../opening/compose.py`、最後に `./join.sh`。

`out/`、`candidates/`、`assets/` はコミットしない。
