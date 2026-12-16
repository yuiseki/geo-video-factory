# 駅からいちばん遠い町はどこ？

- 段階: Packaging
- 判断: Go
- 理由: 日本人の半分は駅から 1.0 km 以内。駅の無い市町村は 494 で、沖縄市 (14.3 万人) が最大、本土では鹿屋市 (10.1 万人)。首都圏にも神栖市、綾瀬市、武蔵村山市がある。廃線 (国鉄再建法、白糠線の輸送密度 94 人、駿遠線)、来なかった鉄道 (坂東市の土飯線の築堤)、沖縄の 58 年など、章ごとに歴史が付く。9 章の案を research/findings.md に書いた。
- 確かめた成果物: research/findings.md、research/trivia.md (約 83 項目)、trial/station_distance.py と trial/station_distance_2020.json、trial/no_station_cities.py、trial/make_maps.py と trial/out/ (map_japan_station_dist.png、map_kanto_station_voids.png、map_no_station_cities.png)、tmp/.cache/farthest-from-station/mesh_station_dist.parquet (177,859 メッシュ)
- 未解決の課題: 各町の鉄道史は二次資料での照合 (trivia.md)。直線距離で道のりではない。駅データ.jp の利用規約に沿った出典の表記を確かめる。
- 次の役割と作業: Packaging (クリエイティブディレクター) が題とサムネイルの候補を作る。答え (沖縄市、鹿屋市) を題とサムネイルで明かさない。地図素材と距離キャッシュは準備済み。

## 履歴

- 2026-12-15 Ideation と Selection Go: 平凡度 4/5 の主題。駅データと 1 km メッシュがすぐ使える
- 2026-12-15 Exploration Go: 駅の無い市町村 494、首都圏にも 3 市。雑学約 83 項目、9 章の案
- 2026-12-16 Packaging 準備完了: trial/make_maps.py で全国距離キャッシュ (mesh_station_dist.parquet) と参考マップ 3 枚 (全国距離・首都圏空白地帯・駅なし市町村) を生成・目視確認済み
