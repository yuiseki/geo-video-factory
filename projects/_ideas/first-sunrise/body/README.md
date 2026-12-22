# 本編の組み立て方

章は互いに独立している。`body/chNN/render.py` は `body/common.py` と `body/out/chNN/` (声) だけを読み、`body/chNN/candidates/chNN.mp4` (音声付き) を書く。題とサムネイルは、どの章も読まない。

## 1 つの章だけを作り直す

```bash
P=projects/2026/12/15/first-sunrise
python3 $P/body/narration.py 4                 # 語りを変えたとき。script.md の「## 4.」を読む
python3 $P/body/ch04/render.py --stills        # 場面ごとの静止画の一覧で確かめる
python3 $P/body/ch04/render.py --stills 12 30  # 秒を指定して確かめる
python3 $P/body/ch04/render.py                 # 書き出す
$P/body/join.sh                                # つなぎ直す
```

母艦で流すときは、必ず `systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% --` で囲む。MacBook で描くときは `docs/setup/remote-render.md` のとおりに `scripts/remote_render.sh $P --cache first-sunrise -- python3 $P/body/ch04/render.py` を使う。声の合成は母艦だけで行う。

## 何をどこで変えるか

- 冒頭: `opening/script.md` (語り) と `opening/compose.py` (画)。声は `narration.py opening`。本編の章には影響しない。
- 章の順番、章を抜く、冒頭を外す: `body/join.sh` の先頭の PARTS だけ。
- 語り: `script.md` の「- 「...」」の行。画の中の時刻は、語りの一部の言葉 (`v.at('...')`) に合わせてある。その言葉を消すと、描画は黙ってずれずに止まる。
- 読み間違い: `body/narration.py` の RESPELL (表記の置き換え) と KANA (読みの置き換え)。
- 色、字幕、出典の帯、地図、地球、海の絵: `body/common.py`。変えたら全部の章を描き直す。
- 動画の題を画面に出す所: `body/common.py` の QUESTION だけ (冒頭が使う)。

## 素材を取り直す

- 写真: `python3 body/fetch_photos.py` (作者とライセンスは `body/credits.json`)。
- 人口と海岸線: `python3 trial/population.py` (`tmp/.cache/first-sunrise/`)。
- 国立天文台の値との照合: `python3 trial/check_nao.py`。
