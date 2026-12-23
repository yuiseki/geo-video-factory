# 本編

冒頭と章は、それぞれ単独で 1 本の mp4 (音声付き、1920x1080、30 fps) になります。`join.sh` はそれを並べてつなぐだけです。

| 本 | 中身 | 語りの正本 | 描く物 |
|---|---|---|---|
| 冒頭 | `../opening/` だけで完結 | `../opening/narration.py` | `../opening/render.py` |
| 第 N 章 | `chNN/` だけで完結 | `../script.md` の `## N.` の `語り:` | `chNN/render.py` |

## 1 章だけ差し替える (例は第 4 章)

コマンドはリポジトリのルートで。`P=projects/2026/12/15/hakone-ekiden-terrain`

```bash
# 語りを直したとき: ../script.md の第 4 章を直してから。直した行だけ合成し直される。母艦だけで動く
python3 $P/body/narration.py 4          # 読みは ch04/audio/kana.txt で確かめ、誤読は narration.py の RESPELL へ

# 画を確かめる: 各行の終わりを 1 枚の一覧にする (ch04/candidates/stills/sheet.jpg)
python3 $P/body/ch04/render.py --each-line

# 描く (手元なら 1 行目、別の機械なら 2 行目。GEO_RENDER_HOST は docs/setup/remote-render.md)
python3 $P/body/ch04/render.py
scripts/remote_render.sh $P --cache hakone-ekiden-terrain -- python3 $P/body/ch04/render.py

$P/body/join.sh                         # つなぎ直す。ほかの章と冒頭は描き直さない
```

冒頭だけのときは `python3 $P/opening/narration.py`、`python3 $P/opening/render.py`、`join.sh`。
母艦で動かすときは `systemd-run` でメモリと CPU に上限を付けます (AGENTS.md)。

- 何章かまとめて描く: `body/render_chapters.sh 2 3 6` (同時に 3 章まで)。別の機械で描くときも、これを 1 回の `remote_render.sh` に渡す。
  `remote_render.sh` を同じプロジェクトで同時に何本も呼ばない (送り直しが、描き終わったばかりの mp4 を古い版で上書きする)。
- 章の順番を変える、章を外す: `join.sh` の `ORDER` だけを直す。
- `render.py` は語りの行の番号と、行の中の読み (`ch.at(行, "カナ")`) で時刻を取ります。行を足したり消したりしたら番号を直します。読みが見つからないと、止まって知らせます。
- 字の大きさ: 字幕は 80 px の 1 行、図の中の字は 56 px 以上 (`common.text()` が小さい字を止める)、大事な数は 160 px 以上 (`common.num()`)。字幕の切れ目は `narration.py` の `chunks()` と `CUTS` が決め、秒は読みから出して `lines.json` の `cues` に入れる。
- 描く前に `chNN/render.py --check` で字の重なりと字幕の板への入り込みを、`--each-line --phone` で幅 390 px の一覧を確かめる。並べ替えの動きの途中の重なりは残ってよい。
- 色、字幕、出典の帯、断面の下絵は `common.py`。ここを直したら、全章を描き直します。
- 3D の背景を映す間は、帯に `C.CR_PHOTO` (地理院タイルと NASA Blue Marble) と `C.CR_LANDSAT` を出します。冒頭の wall はズーム 8 のタイルも使うので `C.CR_MODIS` も要ります。帯は 3D の動画に焼き込まれた出典を覆うので、必ず要ります。1 行で 15 px より小さくなると帯は 2 行以上になり、字幕がその分だけ上がります。`credit(t)` で場面ごとに分けます。
- 題とサムネイルは本編のどこからも参照していません。
- 3D の背景は `../flyover/render.sh` が `../flyover/assets/` に書きます (冒頭、第 3 章、第 6 章)。Node のレンダラーと GPU のある機械で。
- 写真とイラストは `../materials/fetch.py` が取り、`../materials/credits.json` に権利を記録しています。
