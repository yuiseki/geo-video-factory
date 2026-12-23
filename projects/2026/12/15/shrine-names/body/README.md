# 本編の作り方

`opening/` (冒頭) と `body/chNN/` (章) は互いに何も共有しない。色、字幕、出典の帯、地図の下絵だけを `common.py` から読む (冒頭も、色、文字、地図の下絵を `common.py` から読む)。
題とサムネイルはどこからも読まない。画面に出すシリーズ名は `common.py` の `SERIES` の 1 か所。

## 1 章だけ直す

プロジェクトのフォルダで、たとえば 3 章なら次の順に行う。

1. 語りを直すなら `script.md` を直し、`python3 body/narration.py 3 --kana` で読みを確かめ、`python3 body/narration.py 3` で合成する (直した行だけ合成し直す)。
2. 絵を直すなら `body/ch03/render.py` を直す。`python3 body/ch03/render.py --sheet` で場面の一覧、`--stills 12,40` で静止画を `candidates/` に書く。`--check` は、文字のはみ出しと重なりを全編で調べる。一覧はスマートフォンの幅 (390 px) に縮めてあるので、拡大せずに読めるかを見る。
3. `body/build_all.sh 3` で 3 章だけを描き、つなぎ直す。出力は `body/candidates/full.mp4`。

場面の時刻は、台本の語句から引いている。語句が台本から消えていると `KeyError` で止まるので、`render.py` の語句を直す。

順番を変える、章を抜く、冒頭を差し替えるときは、`body/join.sh` の `PARTS` だけを直して `body/join.sh` を実行する。

## 冒頭だけ直す

`opening/narration.py` の `LINES` か `opening/compose.py` を直し、`python3 opening/narration.py`、`python3 opening/compose.py`、`body/join.sh` の順に実行する。

## 材料を作り直す (最初の 1 回)

`GEO_DATA_ROOT` を設定して `python3 prepare_data.py` (神社と行政界)、続けて `python3 fetch_assets.py` (写真といらすとや)。
どちらも `tmp/.cache/shrine-names/` に書く。

## 別の機械で描く

音声合成は VOICEVOX のある機械で済ませ、描画だけを任せる。使い方は `docs/setup/remote-render.md`。

```bash
scripts/remote_render.sh projects/2026/12/15/shrine-names --cache shrine-names -- projects/2026/12/15/shrine-names/body/build_all.sh 3
```

## 字の大きさ

`common.py` の `SUB` (字幕 80 px)、`MIN` (図の中の字の下限 56 px)、`BIG` (大事な数 160 px 以上) が下限で、`text()` は `MIN` より小さい字を受け付けない (出典の帯だけ `small=True`)。
字幕は `chunks()` が 1 行に収まる長さに分け、語りの時刻に合わせて出す。
