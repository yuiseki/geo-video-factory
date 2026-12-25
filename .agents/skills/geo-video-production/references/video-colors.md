# 本編の配色監査

リポジトリのルートで書き出し前に実行する。Python 標準ライブラリだけで動く。

```sh
systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% -- python3 scripts/check_video_colors.py
systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% -- python3 -m unittest discover -s scripts -p test_video_colors.py
```

## 対象

Git 管理下と未追跡（無視対象を除く）の projects 全体から、冒頭、各章、試作、図版の生成コードとショット JSON を探す。日付やディレクトリ構成の違う旧作、_ideas の動画も対象。packages/renderer の src と public、packages/pipeline/video の共通描画も調べる。サムネイル・包装用の素材、調査データ、出力先などの除外条件は is_source にまとめてある。共用モジュールから色を読み込む場合は本編側に色を定義する。

違反時はファイル、行、分類、色を表示して終了コード 1 を返す。画像と映像は読み込まない。HEX、整数 RGB(A)、タプルと配列、NumPy の正規化した値やチャンネル代入、明るさを掛けた RGB、Blender の背景色のうち、検査コードに記載した書式を認識する。補間・合成後の画素や任意の計算式は判定しない。

## 判断と修正

- マスタードは docs/channels/geo-video-factory/README.md に従い HSV の H 32〜52°、S 35%以上、V 40%以上。黄ばんだ紙色 #EDE6D6 も検出する。
- ネイビーは数値範囲の指定がないため、例示色をすべて含む暫定基準を H 195°以上240°未満、S 15%以上、V 110/255 以下とした。暗部の標準は固有灰 #16161D。
- 路線などの固有色は地物の識別に使う箇所だけ例外とする。銀座線 #F39700 は生成コードの該当欄、対応するラベル、先頭座標で照合した路線区間で許容する。地物を追加するときは該当する用途を確認し、例外と回帰テストを追加する。背景や字幕の同色は引き続き検出する。
- 数値の並びは座標・目盛り・入力画像の欠損判定にも現れる。解説そのものに必要な色（トナカイの夏の目など）も含めて用途を確認する。制作側で選んだ分類色や計算経路の強調色は、凡例、ナレーション、色の識別性を保って変更し、生成元と管理下のショット JSON をそろえる。

## 再書き出し

共通レンダラーをビルドし、色を焼き込んだ中間素材から再生成する。既存のファイルをスキップするスクリプトは新しい空の出力先で実行する。例として次の箇所がある。

- shibuya-complex-valley の銀座線と広場の GLB、roads-to-the-moon の dim.png
- east-west-lines の夜景地図、santa-delivers-japan の children.png、mt-fuji-disappear の地図ラベル
- skytree-shadow の model_turntable は透過 PNG を再生成し、第8章で固有灰の背景に合成する。既存の不透明フレームを混ぜない。

その後、冒頭と各章を再描画して結合する。既存の mp4 には監査やコード変更だけでは反映されない。
