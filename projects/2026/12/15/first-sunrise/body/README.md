# 本編の組み立て方

章は互いに独立している。`body/chNN/render.py` は `body/common.py` と `body/out/chNN/` (声) だけを読み、`body/chNN/candidates/chNN.mp4` (音声付き) を書く。題とサムネイルは、どの章も読まない。

## 1 つの章だけを作り直す

```bash
P=projects/2026/12/15/first-sunrise
python3 $P/body/narration.py 4                 # 語りを変えたとき。script.md の「## 4.」を読む
python3 $P/body/ch04/render.py --stills        # 場面ごとの静止画の一覧で確かめる
python3 $P/body/ch04/render.py --stills 12 30  # 秒を指定して確かめる
python3 $P/body/ch04/render.py --check         # 文字の重なり、はみ出し、字幕の場所への入り込みを探す
python3 $P/body/ch04/render.py                 # 書き出す
$P/body/join.sh                                # つなぎ直す
```

母艦で流すときは、必ず `systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% --` で囲む。MacBook で描くときは `docs/setup/remote-render.md` のとおりに `scripts/remote_render.sh $P --cache first-sunrise -- python3 $P/body/ch04/render.py` を使う。声の合成は母艦だけで行う。

## 何をどこで変えるか

- 冒頭: `opening/script.md` (語り) と `opening/compose.py` (画)。声は `narration.py opening`。本編の章には影響しない。
- 章の順番、章を抜く、冒頭を外す: `body/join.sh` の先頭の PARTS だけ。
- 語り: `script.md` の「- 「...」」の行。画の中の時刻は、語りの一部の言葉 (`v.at('...')`) に合わせてある。その言葉を消すと、描画は黙ってずれずに止まる。
- 読み間違い: `body/narration.py` の RESPELL (表記の置き換え) と KANA (読みの置き換え)。
- 字の大きさ: 字幕 80 px (1 行ずつ、読点で分ける)、図の中の字 56 px 以上、主役の数 160 px 以上。`common.py` の `text` は 56 px 未満で止まる (出典の帯だけ例外)。画の字は y 911 より上に置く。字幕の切れ目が悪い行は `CUT` に足す。
- 色、字幕、出典の帯、地図、地球、海の絵: `body/common.py`。変えたら全部の章を描き直す。
- 動画の題を画面に出す所: `body/common.py` の QUESTION だけ (冒頭が使う)。

## 素材を取り直す

- 写真: `python3 body/fetch_photos.py` (作者とライセンスは `body/credits.json`)。
- 人口と海岸線: `python3 trial/population.py` (`tmp/.cache/first-sunrise/`)。
- 国立天文台の値との照合: `python3 trial/check_nao.py`。

## 何章もまとめて描くとき

同じ企画で `scripts/remote_render.sh` を同時に 2 本以上流さない。呼ぶたびに `candidates/` を丸ごと送り返して持ち帰るので、別の実行が描いている mp4 を、終了コード 0 のまま壊す。並列は、1 回の実行の中で `body/render_chapters.sh` が行う (3 章ずつ)。

```bash
scripts/remote_render.sh $P --cache first-sunrise -- $P/body/render_chapters.sh 01 04 10
ffmpeg -v error -i $P/body/ch04/candidates/ch04.mp4 -f null -   # 何も出なければ、最後まで復号できている
```

## 概要欄に書くもの

- 音声: VOICEVOX:四国めたん
- 写真: `body/credits.json` の作者、ライセンスとその URL、元のページ (origin)、加工 (changes)。画面の下の帯は band の文
- 引用と参考資料: `script.md` の各章の「出典」。8 章の江戸の本は原文の引用なので、書名、年、頁、国立国会図書館デジタルコレクションの URL を書く
- 地球画像: NASA Earth Observatory「Blue Marble: Next Generation」(2004 年 8 月、`body/fetch_photos.py` が取る)
- 時刻: 国立天文台暦計算室。地図の線と人口の集計は、同じ定義による自前の計算
- 人口: 令和 2 年国勢調査 1 km メッシュ。海岸線: 国土数値情報 (行政区域データ、国土交通省、2021 年 1 月 1 日時点) を加工
