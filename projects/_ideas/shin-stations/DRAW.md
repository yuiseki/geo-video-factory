# 絵を描く手引き (19 本)

台本はできている。書くのは、自分の担当の `projects/2026/12/24/shorts-ideas/works/<担当>.py` 1 つだけ (骨組みは作ってあり、`WORKS` に台詞、字幕、根拠、概要欄が入っている)。

## 先に読む物

1. `projects/2026/12/24/shorts-ideas/BRIEF.md` (「画」の節と「流す順」)
2. `projects/2026/12/24/shorts-ideas/kit.py` の全部
3. 見本: `works/shin_tohoku.py` の `aomori_map` と `aomori`、`works/why_shapes.py` の `shinkobe`
4. 自分の担当の根拠: `projects/_ideas/shin-stations/<調査の担当>/README.md` と `scripts.json` の note、picture

## すること

1. 各作品に `def 作品名(j, u)` を書く。j は台詞の番号、u は 0〜1。1080x1080 の RGB。
2. `lines` の 3 つ目の "TODO 出典の帯" を、その台詞の根拠の短い名前 (例「三原市」「読売新聞（2024年）」) と、画の素材 (`C_RAIL`、`C_GSI`、`C_PREF`、`OSM`) に替える。画の説明のコメントは、書き終えたら消す。
3. 概要欄の「出典・素材」に、使った素材を足す: `S_RAIL`、`S_GSI`、`S_PREF`、`S_OSM` (description を f 文字列にする)。模式図を使ったら、そう書く。
4. `./run.sh kana <企画>` で読みを全部読み、誤りは台詞の側を仮名で書いて直す (字幕は漢字のまま)。`{漢字|ヨミ}` と書くと、漢字と読みの両方が読まれる。実際の声は `kana` の合計より 2〜3 秒長くなるので、`kana` の合計は 27 秒までにする。台詞の意味は変えない。変えないと直らない時は、報告に書く。
5. `./run.sh check <企画>` の指摘を 0 にする。
6. `./run.sh look <企画>` の `out/look-<企画>.jpg` を Read で見て、直す。**字の重なり、切れ、読めない字、何の画か分からない場面、止まった場面を、自分の目で 1 場面ずつ確かめる。** 直したら、もう 1 度見る。
7. `voice` と `render` は流さない。親が流す。

`run.sh` はメモリと CPU の上限を中で掛ける。作業中は `企画/作品` と書いて 1 本だけ流す。同時に 2 つ流さない。

## データ

- 線路と駅: `shape("ss-<場所>")` で読む。形は `projects/_ideas/shin-stations/trial/01_maps.py` の先頭にある。場所は mihara、shin-fuji、shin-onomichi、higashi-hiroshima、mikawa-anjo、shin-yamaguchi、tokyo-shinagawa、tokyo-station、kakegawa、tsubame-sanjo、fukui、hakodate、yuzawa、honjo、shinjuku、hakata、takeo、kanagawa、seikan。全国の新幹線を 1 本につないだ線は `shape("ss-shinkansen")["routes"]`、駅は `["stations"]`。
- 建物、道、公園、城跡の形: `tmp/.cache/shin-stations/osm/<場所>.osm.pbf` (OpenStreetMap)。`osmium export` や `osmium tags-filter` で要る物だけを取り出し、`out/data/<企画>-<名前>.json` に置いて描く。取り出すスクリプトは `projects/_ideas/shin-stations/trial/<担当>_*.py` に書く。素材の帯と概要欄に OpenStreetMap を書く。
- 県と市町村の形 (2020 年の国勢調査): `pref()`、`city()`、`town()`。**合併の前の境は無い。** 無い境、計画の線、地下の位置は、模式図として描き、`note(a)` を付ける。地図の上に、根拠の無い正確そうな位置を描かない。
- 地形: `relief("<企画の名前から始まる名前>", 西, 南, 東, 北)` と `ground()`。
- 外から画像やデータを取らない。写真は使わない。

## 絵の決まり

- **最初の場面がいちばん大事。** 1 コマ目から、実在の場所の地図か、題材そのものの大きな絵と、「変だ」と分かる物を出す。答えは見せない。
- 字は、主役の数字 160 px 以上、名前 84 px 以上、最小 56 px。右端の 105 px には字を置かない。
- 1 つの場面で言うことは 1 つ。1.2 秒以上止めない。台詞の最後まで何かが動く。
- 画の中の数字と名前は、台詞と根拠に在る物だけ。地図から測った数字を新しく足さない。
- 色は kit の色だけ。1 色 1 意味。黄色、オレンジ、紺は使わない。会社のロゴや駅名標の意匠を写さない。
- 作品ごとに画の種類を変える。問いで終わる最後の場面も、作品ごとに変える。

## 決まり

- ほかの担当の `works/*.py`、`kit.py`、`engine.py`、`line_shapes.py` は変えない。足りない物は自分のファイルの中に書く。
- 新しくネットで調べない。事実の誤りに気付いたら、直さずに報告する (台本の README に書いてある事で直せる時だけ、直して報告する)。
- git、公開、通知、amem、サブエージェントの起動、ほかのセッションへの送信はしない。`.env` などの秘密のファイルを読まない。
- 実データの計算は `systemd-run --user --scope -q -p MemoryMax=4G -p MemorySwapMax=0 -p CPUQuota=200% -- <コマンド>` で囲む。裏で流さない。`pgrep` と `pkill` を使わない。

## 報告 (短く)

作品ごとに 1 行: 作品名、秒数 (kana の合計)、自分の目で見ていちばん弱い場面。check の結果、変えた台詞や読み、模式図にした所、できなかったこと。
