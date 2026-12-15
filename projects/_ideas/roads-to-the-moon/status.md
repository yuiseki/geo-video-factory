# 日本の高速道路を全部つなげたら、月まで行けるか？

- 段階: Prototyping
- 判断: Pending (持ち主が冒頭を見て、続きを見たいかを決める)
- 理由: Packaging で題を 6 案、サムネイルを 6 案出し、3 案ずつに絞った。持ち主の方針 (2026-12-15) で「下げてから上げる」構成にした。題、サムネイル、冒頭で「高速道路で月まで行けるはず！」と煽り、冒頭の 20 秒で「地球を 1 周もできない」と落とし、「日本の道を全部剥がしてつないでしまいましょう」で持ち直す。月までの距離は数で出さない。冒頭は約 57 秒 (30 秒を超えてよい、と持ち主)。地球と月を同じ縮尺で描く絵は作れた (Exploration の未解決の課題の 1 つ)。
- 確かめた成果物: titles.md、thumbs.md、thumbnails/candidates/ (A、B、D、見送りの C)、opening.md、opening/candidates/opening.mp4 (1920x1080、30 fps、H.264 + MP3)、body.md (本編の運びの申し送り)、trial/road_raster.py と trial/road_layers.py (OSM の道を種類ごとの画像に)、opening/make_opening_shot.py、opening/compose.py、opening/narration.py、opening/thumbs.py
- 未解決の課題: 持ち主の目視 (冒頭、サムネイル 3 案、題 3 案)。題は冒頭を見てから確定する。効果音と BGM が無い。地球儀の場面で日本の道の光がほとんど見えない。都道府県別、市町村別の長さ (終わりの問い) と簡易舗装の定義の言葉は Exploration のまま残っている。stack-tokyo-buildings (建物を積んで宇宙へ、家が 7 割) と構造が似ているので、公開日を隣り合わせない。
- 次の役割と作業: 持ち主が冒頭を見て Go なら、題とサムネイルの 3 案を確定し、Production (脚本家、映像制作者) へ。projects/2026/12/14/roads-to-the-moon/ へ git mv し、body.md の運びで台本を書く。

## 履歴

- 2026-12-14 Selection Go: 持ち主の案。持ち主が Exploration に進めると決めた
- 2026-12-14 Exploration Go: 高速道路で地球 0.23 周、全部で月の 3.2 倍。OSM でも 0.4 % 差。舗装道は 1976 年度に月を越えた
- 2026-12-15 Packaging Go: 題 6 案から T1、T2、T3、サムネイル 6 案から A、B、D を候補にした。持ち主の方針で「高速道路で月まで行けるはず！」と煽る型に変えた (v0.1 の開いた問いの案は対照に残した)
- 2026-12-15 Prototyping Pending: 冒頭 57 秒を音声付きで書き出した。持ち上げ、落とし、持ち直しの 3 段。持ち主の目視待ち
