# サムネイルの候補 (Packaging、6 案)

`packaging/thumbs.py` が 6 案を 1280x720 で `thumbnails/candidates/` に描く。縮小の一覧は `_small.png`。絞り込みはまだしていない。
どの案も、答え (5 区でいちばん差がつくこと、秒数、登りの 69%、25.4 km) を書かない。大会のロゴ、中継の画面、選手の写真は使わない。
本編はサムネイルを参照しないので、差し替えても本編の描き直しは要らない。

| 案 | ファイル | 見せるもの | 視聴者の疑問 | 本編で回収する所 | 組む題 |
|---|---|---|---|---|---|
| A 調査記録 | `A-only-leg5.jpg` | 往路の断面。右端だけ赤い壁が立つ | 5 区だけ何が起きている？ | 第 1 章、第 4 章 | T1、T2 |
| B 異変観測 | `B-mountain-decides.jpg` | 小田原の空から見た箱根の山と 5 区の線 | この 1 本の道で勝負が変わるのか？ | 第 4 章、第 5 章 | T1、T6 |
| C 地理ミステリー | `C-flat-km.jpg` | 山を登る 5 区の線と「平地の何 km？」 | 自分なら何 km と答える？ | 第 5 章 | T3 |
| D 1 本の棒 | `D-one-bar.jpg` | 10 区間の棒グラフ。5 区だけ飛び抜ける | この棒は何の量？ | 第 4 章 (1 位と 10 位の差) | T2 |
| E 登りと下り | `E-up-or-down.jpg` | 赤い 5 区と青い 6 区の対決 | どちらが本当に速い？ | 第 6 章 | T5、T6 |
| F 本当の角度 | `F-true-slope.jpg` | 5 区でいちばん急な所 (200 m の窓で 10.2%) を、縦横同じ縮尺で描いた坂 | 思ったより緩い？急？ | 第 3 章 | T4、T7 |

- 地形の画 (B、C、E) は `flyover/render.sh` の書き出しから抜く。高さは 1.6 倍に強調している。
- 公開済みの 12-12 の東海道と箱根の回は、3 本の道を色分けした俯瞰だった。今回は線を 1 本にし、断面、棒、坂の角度を主役にして型を変えた。12-31 (都道府県の塗り分け) と 01-01 (日の出の線) とも主図が重ならない。
- 素材: 地理院タイル (シームレス空中写真、標高タイル)、いらすとや (E と F の走者)。
- 色検査: `python3 scripts/check_color_schema.py <candidates>` で 6 枚とも PASS (2026-12-22)。

## 公開用 v5 の 3 案 (2026-12-23)

上の 6 案は残し、公開枠の `thumbnails/v5/` に 3 枚と `preview.png` を作った。題との組み合わせと比べ方は `projects/_release/2027-01/2027-01-02-hakone-ekiden-terrain/titles.md`。

- A `1-archive.jpg`「五区だけが なぜ壁に」
  - 狙い: 新しい冒頭の一声 (往路の登りが 5 区に集まる) を、数字を出さずに断面の形で見せる。
  - 回収: 冒頭、第 1 章。
  - 画: `packaging/thumbs.py` の `profile_art`。縦を約 80 倍に強調し、図の見出しに「高さを強調」と書いた。
- B `2-observation.jpg`「同じ山の 登りと下り 何が違う？」
  - 狙い: 同じ道を逆に走るだけなのに、という引っかかりを作る。
  - 回収: 冒頭の 3 番目の語り、第 6 章。
  - 画: `flyover/assets/climb.mp4` の 35 秒。矢印は登りが朱、下りが青で、本編と同じ色。矢印は向きを示す印で、道の位置ではない。左の端は暗幕の下で画を折り返して埋めた。
- C `3-mystery.jpg`「5区は 平地の何km分？」
  - 狙い: 走る人が自分の感覚で答えを予想できる。
  - 回収: 第 5 章。
  - 画: `flyover/assets/wall.mp4` の 11.5 秒。右下の空中写真の継ぎ目は切り抜きから外した。
- 旧 B の「勝負を変える？」は、5 区で差がつくという答えに近いので使わなかった。いらすとやの絵も使っていない。
- 素材の出典: 国土地理院 (シームレス空中写真、標高タイル)、NASA Blue Marble、OpenStreetMap (コースの線)。どれも `materials/credits.json` にあり、足す物は無い。
- 作り直し: `flyover/assets/` の `climb.mp4` と `wall.mp4`、`tmp/.cache/hakone-ekiden-terrain/profile.parquet` が要る。リポジトリの直下で次を実行する。

```sh
systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% -- python3 scripts/v5_jan02.py
systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% -- python3 -m unittest discover -s scripts -p 'test_v5_jan02.py'
```
