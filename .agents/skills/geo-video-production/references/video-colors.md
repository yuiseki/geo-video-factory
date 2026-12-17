# 本編の配色監査

リポジトリのルートで書き出し前に実行する。Python 標準ライブラリだけで動く。

```sh
systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% -- python3 scripts/check_video_colors.py
systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% -- python3 -m unittest discover -s scripts -p test_video_colors.py
```

対象は scripts/check_video_colors.py の PROJECTS にある roads-to-the-moon、shibuya-complex-valley、tokyo-flat-or-tall の body、opening、trial にある生成コードと shots の JSON、および RENDERER に列挙した共通の地図・字幕・図表等の描画コード。共通の既定色の変更はそれを使う他作品の再書き出しにも反映される。サムネイル、packaging、出力映像は対象外。

HEX、RGB(A) の整数指定、タプル・配列の先頭3値を調べ、該当したファイル、行、分類、色を表示し、1件以上で終了コード1を返す。AGENTS.md に従いマスタードは HSV の H 32〜52°、S 35%以上、V 40%以上。黄ばんだ紙色 #EDE6D6 も検出する。ネイビーには明示された範囲がないため、例示色をすべて含む暫定基準を H 195°以上240°未満、S 15%以上、V 110/255 以下とした。固有灰 #16161D は許容する。

数値の並びは座標等にも現れるので、用途を確認してから直す。演算・補間・透過合成後の色や素材の画素は判定しない。色の意味、階調差、アルファ値を保ち、生成元と管理下のショット JSON をそろえる。今回の建物・床は珊瑚色 #FF6655、注目箇所は明るい黄 #FFEE54にした。

路線固有色は識別に使う箇所だけ例外とする。渋谷の銀座線 #F39700 は、生成コードの該当欄、ショットの銀座線ラベルと路線区間（先頭座標で照合）に限定して許容する。新しい路線や線形変更時は該当箇所を確認し、例外とテストを追加する。背景や字幕の同色まで一括で除外しない。

次回の書き出しでは共通レンダラーをビルドし、色を焼き込んだ中間素材も再生成する。渋谷は trial の make_ginza_ribbon.py、make_ginza_viaduct.py、make_platform_plates.py、make_underground.py による対象モデル、道路は opening/make_opening_shot.py による assets/roads/dim.png に注意する。各章と冒頭を再描画してから結合する。
