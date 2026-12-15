# なぜ渋谷駅はあんなに複雑なのか？ (渋谷は、谷である)

- 段階: Release
- 判断: Go
- 理由: 持ち主がアイデア卒業と決めた (2026-12-15)。冒頭と第 1〜8 章 (結びを含む) を、語りつきで 1 章 1 本ずつ書き出した。
- 確かめた成果物:
  - 台本: scripts/script.v0.3.md
  - 章のショットを作るスクリプト: trial/make_opening_shot.py、trial/make_ch1_shot.py 〜 make_ch8_shot.py (第 8 章は結びを含む)
  - 模型: trial/make_ginza_viaduct.py、make_ginza_ribbon.py、make_platform_plates.py、make_three_layers.py、make_underground.py
  - 写真: research/photo-slots.md (章ごとの枠)、research/photos.json (21 枚の出典)、trial/fetch_photos.py (ライセンスを確かめて取る)
  - 通しの動画: candidates/full.mp4 (章ごとは candidates/chN.mp4)
- 未解決の課題:
  - 第 1 章の冒頭の寄りの画が、3 倍の建物でごちゃつく。数字のカードの説明の字が小さい。
  - 西口の貯留管は、位置、深さ、太さが模式。
  - 読み上げの「雨水」(アマミズ) と「3階」を耳で確かめる。
  - 第 5 章の縦の通路 (長いエスカレーター) と、東口の地下広場の写真が、基準内 (CC0、PD、CC BY) で見つからない。
  - サムネイルは thumbs.md に 9 案あるが、絵にしたのは thumbnails/ の 3 枚。A/B に出す題とサムネイルの 3 案ずつは未確定。
- 公開物: projects/_release/2026-12/2026-12-17-shibuya-complex-valley/ (video.mp4、description.txt、titles.md、thumbnails/ の 3 枚、ab-result.md)。題の 3 案 (U1、U3、U4) は持ち主の確定がまだ。
- 次の役割と作業: 持ち主が通しの動画と題の 3 案を確かめ、公開を決める

## 履歴

- 2026-12-12 Packaging: 題、サムネイル、冒頭 30 秒の v0.1 を作った
- 2026-12-15 Prototyping: 台本 v0.3、第 1 章と第 6 章を語りつきで書き出した
- 2026-12-15 Production Go: 持ち主がアイデア卒業と決めた。projects/2026/12/12/ へ移した
- 2026-12-15 Production: 写真 21 枚を集め (持ち主の依頼「地図や立体図だけに頼らない」)、第 2〜5、7、8 章を作り、第 1、6 章に写真を足した
- 2026-12-15 Release: 公開の置き場 (2026-12-17) に公開物をそろえた。全画面の写真がある章で出典の帯が消えるレンダラーの不具合を直し、PLATEAU の出典を帯に足して、冒頭と全章を書き出し直した
