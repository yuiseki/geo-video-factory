# 公開用のサムネイル

`_release/2026-12/2026-12-14-tokyo-konbini/thumbnails/` の 3 枚の作り方。題 1、2、4 (同じ場所の titles.md) に 1 枚ずつ合わせた。背景は本編の場面の最後の 1 コマで、字幕、出典の帯、凡例、注、数の札を外して書き出し直したもの。その上に大きな文字だけを載せる。

- 1-tokyo-peaks.jpg: 冒頭の最後の場面 (立ち上げた 23 区)。文字は「東京で一番 コンビニに 支配された町は？」。
- 2-walk-5-minutes.jpg: 第 1 章の、代々木駅の北口のマスから歩いて 5 分の範囲と、その中の店。文字は「家から 歩いて5分 コンビニは 何軒？」。
- 3-chain-map.jpg: 第 4 章の、区ごとに一番多いチェーンの色の地図。文字は「都心は ファミマ まわりは セブン」。色は本編と同じ (ファミリーマートは緑、セブン-イレブンは橙)。

地図の右下には、背景を書き出したときの国土地理院の出典が小さく残る。右下は再生時間のバッジで隠れる場所で、文字は置いていない。

## 作り方

プロジェクトのディレクトリで、本編の `chapters/chNN.json` と `trial/shots/opening.json` を作った後に流す。

```
python3 -I thumbnails/release/make_shots.py          # work/thumbs/<名前>.json (1 ショットずつ)
node <リポジトリ>/packages/renderer/dist/src/render.js work/thumbs/<名前>.json --project <プロジェクト> \
  --out out/thumbs/<名前> --from <ショットの長さ - 0.06> --to <ショットの長さ - 0.04> --stills 1
node thumbnails/release/compose.mjs <プロジェクト> out/thumbs/png
ffmpeg -i out/thumbs/png/<名前>.png -q:v 2 <公開の置き場>/thumbnails/<名前>.jpg
```

ショットの長さは make_shots.py が表示する (6.76 秒、26.41 秒、33.1 秒)。render.js は `systemd-run` で上限を掛けて流す。
