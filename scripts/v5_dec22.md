# 東日本と西日本の境目 v5

公開枠の thumbnails/v5 に JPG を3枚と、比較専用の preview.png を作る。画像は Git 管理外。20・21日と同じ thumbnail_v5.py で文字や印を配置する。

- A「東西の境目 なぜ11本」は packaging/thumbs.py の境界線を中部・近畿の地図に朱色で描く。重なる線は横に少しずらした模式図。11本は本編で比較する線の数。
- B「人口を半分にする線はどこ？」は2020年国勢調査の1 kmメッシュ人口を光で表現。実際の夜間照明や分割位置は示していない。
- C「名古屋は東？ 西？」は地理院の空中写真を使い、既存の地図投影で名古屋にピンを置く。どちらに属するかは本編で説明する。

リポジトリ直下で実行する。Pillow、NumPy、DuckDB、Noto CJK と、制作側の packaging/out/chubu/frames/00000.jpg、tmp/.cache/east-west-lines の line_geoms.geojson、land.geojson、mesh_muni.parquet が必要。

```sh
systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% -- python3 scripts/v5_dec22.py
systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% -- python3 -m unittest discover -s scripts -p 'test_v5_dec*.py'
```
