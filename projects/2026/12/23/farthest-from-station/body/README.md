# 本編の組み立て方

章は互いに独立している。`body/chNN/render.py` は `body/common.py`、`body/out/chNN/` (声)、`tmp/.cache/farthest-from-station/body.npz` と `body.json` (データ) だけを読み、`body/chNN/candidates/chNN.mp4` (音声付き) を書く。冒頭の `opening/compose.py` も同じ部品を使う。題とサムネイルは、どの章も読まない。

## 1 つの章だけを作り直す

```bash
P=projects/2026/12/23/farthest-from-station
python3 $P/body/narration.py 4                 # 語りを変えたとき。script.md の「## 4.」を読む
python3 $P/body/narration.py opening           # 冒頭の語り。opening/script.md を読む
python3 $P/body/ch04/render.py --stills        # 場面ごとの静止画の一覧で確かめる
python3 $P/body/ch04/render.py --stills 12 30  # 秒を指定して確かめる
python3 $P/body/ch04/render.py                 # 書き出す
$P/body/join.sh                                # つなぎ直す
```

母艦で流すときは、必ず `systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% --` で囲む。MacBook で描くときは `docs/setup/remote-render.md` のとおりに `scripts/remote_render.sh $P --cache farthest-from-station -- python3 $P/body/ch04/render.py` を使う。声の合成は母艦だけで行う (1 行に 10 秒あまり掛かる。合成した行は `body/out/voice/` に取り置かれ、文が同じなら使い回す)。

## 何をどこで変えるか

- 冒頭: `opening/script.md` (語り) と `opening/compose.py` (画)。1 行が 1 場面。本編の章には影響しない。
- 章の順番、章を抜く、冒頭を外す: `body/join.sh` の先頭の PARTS だけ。
- 語り: `script.md` の「- 「...」」の行。画の中の時刻は、語りの一部の言葉 (`v.at('...')`) か行の番号 (`v.T[i]`) に合わせてある。`v.at` の言葉を消すと、描画は黙ってずれずに止まる。行を足したり抜いたりしたら、`v.T[i]` を使っている章 (6 章、7 章、冒頭) の番号を見直す。
- 読み間違い: `body/narration.py` の RESPELL (表記の置き換え) と KANA (読みの置き換え)。全行の読みは `body/out/kana_all.txt` に出る。合成のあとに必ず全行を読む。
- 色、字幕、出典の帯、地図の部品: `body/common.py`。変えたら冒頭と全部の章を描き直す。
- 文字の大きさ: 字幕は 80 px の 1 行。長い文は `common.py` の `chunks` が句読点で分け、`quiet` が声の切れ目に合わせる。図の中の文字は 56 px より小さいと止まる。
- 描き出す前に `python3 body/chNN/render.py --check` で、文字の重なり、はみ出し、字幕の裏に入った文字が 0 件かを確かめる。字幕の分け方のテストは `cd body && python3 -m unittest test_common`。
- 動画の題を画面に出す所: `body/common.py` の QUESTION だけ (冒頭が使う)。

## 色の意味

- 朱: 駅から遠い場所と、そこに住む人。
- 青緑: 駅と、いまの線路。
- 薄紫: いまは無い線路。消えた線は破線、来なかった線は点線。
- 白: 文字と、人の住むマス。

## データを作り直す

- 距離の計算: `trial/station_distance.py` と `trial/make_maps.py` (`tmp/.cache/farthest-from-station/mesh_station_dist.parquet`)。
- 本編のデータ: `trial/prepare_body.py`。公開済みのデータセットの置き場を環境変数 `HF_DATA` で渡し、duckdb、shapely、pyarrow、pandas を入れた環境で流す。`body.npz` (マス、駅、陸の形、いまの線路、廃線) と `body.json` (順位、市の形、都道府県の割合) を書く。
- `body.json` の `station_xy` は駅の名前だけで引くので、同じ名前の駅がある「三沢」「国分」は別の県の駅を指す。この 2 つは使わず、章の脚本に座標を書いてある。

## 模式図にした線

OpenStreetMap に線が無い物は、主な駅や経由地を結んだ線で描き、画面と出典の帯に「模式図」と書いてある。

- 沖縄県営鉄道 (与那原線、嘉手納線、糸満線): 4 章。
- 静岡鉄道駿遠線: 3 章。
- 土飯線 (土浦、水海道、境、久喜、鴻巣、坂戸、飯能): 5 章と冒頭。
- 白糠線の駅とバス停の数の図: 7 章。

大隅線と十和田観光電鉄線は、OpenStreetMap の廃線の線を使っている。

## 何章もまとめて描くとき

同じ企画で `scripts/remote_render.sh` を同時に 2 本以上流さない。呼ぶたびに `candidates/` を丸ごと送り返して持ち帰るので、別の実行が描いている mp4 を、終了コード 0 のまま壊す。並列は、1 回の実行の中で `body/render_chapters.sh` が行う (3 本ずつ。引数に `opening` と書くと冒頭も描く。引数なしなら冒頭と全部の章)。

```bash
scripts/remote_render.sh $P --cache farthest-from-station -- $P/body/render_chapters.sh opening 01 04
ffmpeg -v error -i $P/body/ch04/candidates/ch04.mp4 -f null -   # 何も出なければ、最後まで復号できている
```

## 概要欄に書くもの

`description.txt` にまとめてある。

- 音声: VOICEVOX:四国めたん
- 駅: 駅データ.jp (2026 年 7 月 31 日版)。利用規約は出典の明記を求めていないが、明記を歓迎すると書いているので、画面の帯と概要欄に書く
- 駅 (駅データ.jp に無い 23 駅): 国土数値情報 (鉄道、2025 年度、CC BY 4.0) を加工
- 人口: 令和 2 年国勢調査 1 km メッシュ。地図: 国土数値情報 (行政区域) を加工
- 線路と廃線: © OpenStreetMap contributors
- 写真は使っていない
