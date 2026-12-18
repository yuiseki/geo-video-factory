# 12月23日・24日のクリスマス特別編

`v5_christmas.py` はこの2日分の公開枠の thumbnails/v5 に各3枚の JPG と比較用 preview.png を保存する。通常の v5 の配色、各作品の本編、公開タイトル、旧案は変更しない。画像は Git 管理外。

| 案 | 23日 ホワイトクリスマス | 24日 サンタの巡回 |
|---|---|---|
| A 季節の絵はがき | 1991〜2020年の12月25日に積雪があった割合を観測地点ごとの円で表現 | 計算した巡回順を朱色で結んだ図 |
| B 雪の夜 | 東京で12月25日に積雪があった回数を問う | 一晩で配り終えるかを問う |
| C 街の地図 | 福岡と東京でクリスマスに雪が降る頻度を比較 | 東京と大阪を例に配達時刻を問う |

Aの円は観測可能な年を分母にし、ゼロでも観測点が見える最小半径を設けた。地図はいずれも日本の一部を切り取ったもので、ルートの長さや到着時刻を示さない。Bの夜景は季節のイラスト。観測当日の再現ではない。

## 素材と再生成

- 地図は制作用の都道府県境データ jp-admin-2026-09。23日は tmp/.cache/white-christmas-odds の stations.json と station_year.csv、24日は tmp/.cache/santa-route/route.csv を利用する。
- そりは24日の本編用 opening/assets/christmas_santa_sori.png（いらすとや）を参照する。本編の新しい色や素材に依存せず、ツリー、雪の夜の街、ヒイラギ、雪の結晶はこのスクリプト内で描く。
- Pillow、NumPy、DuckDB と spatial 拡張、Shapely、Noto CJK が必要。リポジトリ直下で実行する。

```sh
systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% -- python3 scripts/v5_christmas.py
systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% -- python3 -m unittest discover -s scripts -p test_v5_christmas.py
```
