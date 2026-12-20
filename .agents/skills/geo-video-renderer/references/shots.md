# ショットの JSON

## 全体

```json
{
  "width": 1920, "height": 1080, "fps": 30,
  "base": "seamlessphoto",
  "dem": "gsi",
  "exaggeration": 1.3,
  "hillshade": 0.25,
  "saturation": -0.1, "contrast": 0.08,
  "credits": ["線と数字は説明のための模式図(位置は概略)"],
  "shots": [ ... ]
}
```

- `world` / `worldFade`: 引いた画の NASA Blue Marble と、地理院の写真に切り替わる zoom の範囲 (`gsi-tiles.md`)。
- `background`: 写真がどのズームにも無い所 (遠くの海) の色。既定は暗い海の青 `#10243a`。
- `base`: 下地のタイル。`seamlessphoto` (既定) / `std` / `pale` / `relief`。一覧は `gsi-tiles.md`。
- `dem`: 標高タイル。`gsi` (既定、国内、10 m) / `gsi5a` (国内のレーザー測量の範囲、5 m) / `mapterhorn` (全球)。詳細は `geo-video-3d-terrain` の `dem-sources.md`。
- `exaggeration` / `hillshade`: 高さの強調 (既定 `1.3`、`[[秒, 値], ...]` で時間変化) と陰影の強さ (0〜1、既定 `0.25`、`false` で消す)。詳細は `geo-video-3d-terrain` の `terrain-rendering.md`。
- `colorRelief`: 標高の塗り分け (`stops` と `opacity`)。詳細は同じく `terrain-rendering.md`。
- `sky`: 空と霧の設定 (MapLibre の sky)。省略すると水色の空に白い霧。
- `credits`: 自動で入る出典に足す行。
- `creditBar`: `true` で、出典を右下の塊ではなく、画面の一番下に 1 行の細い帯で出す。重なった行は 1 つにまとめ、帯に収まらないときは文字を 9 px まで小さくする。右下の隅が空くので、画のレイアウトの自由度が上がる。帯は字幕があっても常に画面の最下部に置き、字幕の帯はその上 (下から 22 px) に載る。出典が字幕の上に浮くと不自然になる (お嬢様、2026-12-13)。
- `voices` / `tts` / `bgm` / `subtitles`: 声と字幕 (`narration.md`)。
- `--size` と `--fps` は JSON より優先される。
- `--supersample N` (1 から 4、既定 1): N 倍の大きさで描き、書き出しで元の大きさに縮める (lanczos)。画角はそのままで、建物の縁、壁の細部、地図の線が締まる。浅草の斜め視点で、4 倍を基準にした PSNR は 1 倍が 27.7 dB、2 倍が 35.9 dB、3 倍が 41.3 dB だった (1 つの場面での値)。描画時間は 30 コマでは 1 割増ほどで、起動とタイル取得が大半を占める。GPU のメモリは N の 2 乗で増える。`--stills` の生フレーム (`frames/`) は N 倍のまま残り、一覧の画像 (`stills.jpg`) だけが縮む。まず 2 から試す (3 以上は画質がさらに上がるが、描画の大きさと時間が増える)。

## ショット

| キー | 意味 |
|---|---|
| `duration` | 秒。`lines` があれば声に合わせて伸びる (これより短くはならない) |
| `lines` | セリフ `[{ "voice", "text", "speech", "at" }]` (`narration.md`) |
| `from` / `to` | カメラ。`center` [経度, 緯度]、`zoom`、`pitch` (0〜85 度)、`bearing` (北が 0、時計回り) |
| `keys` | 途中を通るとき: `[{ "t": 0, ...カメラ }, { "t": 0.5, ... }, { "t": 1, ... }]`。`from`/`to` の代わり |
| `ease` | `inOut` (既定) / `smooth` / `linear` / `in` / `out`。ショット全体にかかる |
| `path` | `linear` (既定) / `fly`。`fly` は van Wijk & Nuij 型のズーム・パン結合補間（長距離移動＋大きなズーム変化向け） |
| `curve` | `path: "fly"` の軌道曲線パラメータ（既定 `1.42`） |
| `tint` | 地形を暗くする量 (0〜1)。`chapter` を置くと自動で 0.55 |
| `overlays` | 重ね物の配列 |
| `vfxIn` | 前のショットからこのショットへのシェーダーのトランジション。下の「ショット間のトランジション」 |

bearing は近い向きに回る (350 度 → 10 度は 20 度だけ回る)。

`keys` の `t` は、ショットの経過に `ease` を掛けた値で引かれる。既定の `inOut` では、`t: 11 / 30` と書いたキーに 11 秒では着かない (30 秒のショットなら約 13.5 秒)。キーを決まった秒に着かせたいとき (語りや動きの秒に合わせるとき) は、`t` に `ease` を掛けた値を書くか (`inOut` なら x = 秒 / 長さ として、x < 0.5 で 4x³、それ以外で 1 − (−2x + 2)³ / 2)、`ease: linear` にする。同じ姿勢のキーを 2 つ並べると、その間カメラが止まる。

### ショット間のトランジション (`vfxIn`)

```json
{ "duration": 3, "vfxIn": { "type": "tile", "duration": 1, "params": { "shape": "hex", "count": 10 } }, "from": ..., "to": ... }
```

- 前のショットの最後のフレームを止めて持ち、このショットの頭の `duration` 秒 (既定 0.8) で、動いている新しいショットの地図へ混ぜる。新しいショットのカメラは遷移の間も動く。
- `type`: `crossfade`、`crosszoom`、`distort-fade`、`glitch`、`glitch-slide`、`lens-distortion`、`pixel-scan`、`pixel-stretch`、`slit-scan`、`swipe`、`tile`、`zoom`、`zoom-blur`、`circle`。`params` はそれぞれの部品の引数 (例: `tile` の `shape`、`count`、`direction`、`swipe` の `direction`)。`ease` は `smoothstep` (既定) か `linear`。
- `circle`: 新しいショットが、地図の上の 1 点から広がる円で現れる。`params.at` に [経度, 緯度] (省略すると画面の中央)、`params.softness` に縁のぼかし (画面の高さに対する割合、既定 0.12)。点はフレームごとに新しいショットのカメラで画面に写し直すので、カメラが動いても円の中心は地図の同じ場所に留まる。円は画面の一番遠い角を覆うまで広がる。`{ "type": "circle", "duration": 1.6, "params": { "at": [139.013, 35.32], "softness": 0.08 } }`
- 仕組み: [maplibre-vfx-jump](https://github.com/yutannihilation/maplibre-vfx-jump) の `JumpEffect` と [@vfx-js/transitions](https://www.npmjs.com/package/@vfx-js/transitions) (どちらも MIT)。プラグインの `vfxJumpTo()` は実時間で進むので使わず、フレームごとに進み具合と VFX-JS の時計 (`setTime`) をタイムラインから与える。どの worker が描いても同じ画になる。
- 前のフレームを混ぜ続ける部品 (`datamosh`、`pixelsort`、`jpeg-glitch`) は、worker ごとに描く範囲が違うと再現できないので、書き出しの前に止める。
- 混ざるのは地図の canvas (地図の上の線や範囲も含む) だけ。DOM の重ね物 (字幕、章、写真パネル) は境目で切り替わる。地図に付いた重ね物 (`at` を持つ地名や写真マーカー) は、止めた古い画の上に新しい地名が浮かないよう、遷移が終わってから出始める。
- 最初のショットには付けられない。遷移はショットの長さに収める。章ごとに別に書き出して結合する境目 (`chapter_pipeline.py` の xfade) には効かない。

## 重ね物の共通キー

- `show`: [開始, 終了] をショットの進み (0〜1) で。省略すると最初から最後まで。
- `fade`: 出入りにかける長さ (同じ単位、既定 0.06)。終了が 1 のときは消えずに次のショットへ切り替わる。

## 種類

```json
{ "type": "line", "coords": [[lng, lat], ...], "color": "#4aa3ff", "width": 6, "draw": [0.1, 0.5] }
{ "type": "polygon", "coords": [[lng, lat], ..., 最初の点], "fill": "#4aa3ff", "fillOpacity": 0.35, "outline": "#ffffff", "width": 4 }
{ "type": "label", "at": [lng, lat], "text": "大沢崩れ", "dot": true }
{ "type": "label", "at": [lng, lat], "text": "建物名", "style": "tag", "offset": [0, -70] }
{ "type": "label", "at": [lng, lat], "text": "鉱山", "style": "tag", "color": "#ff6b35", "offset": [0, -90], "leader": true }
{ "type": "label", "screen": [190, 70], "text": "1974〜78年", "style": "tag" }
{ "type": "counter", "screen": [70, 120], "caption": "谷の長さ", "prefix": "約", "value": 2, "unit": "km" }
{ "type": "counter", "value": 1969, "from": 1950, "grouping": false, "unit": "年", "countUp": [0.2, 0.7] }
{ "type": "counter", "value": "40〜50", "unit": "m" }
{ "type": "chapter", "kicker": "第2章", "text": "谷がなければ受け皿を造る" }
{ "type": "note", "text": "模式図" }
{ "type": "subtitle", "text": "字幕の 1 行。\n改行もできる", "color": "#ffe94a" }
{ "type": "quote", "source": "帝国データバンク", "date": "2026-11-03", "text": "記事の一文", "screen": [70, 160], "width": 780 }
{ "type": "quote", "source": "…", "text": "要約した内容", "marks": false }
{ "type": "panel", "src": "assets/chart.png", "caption": "図の見出し", "credit": "出典", "screen": [1090, 150], "width": 780 }
{ "type": "panel", "src": "assets/document.jpg", "caption": "史料の見出し", "credit": "出典", "fullscreen": true }
{ "type": "panel", "src": "assets/document.jpg", "caption": "地図から全面へ展開・縮小", "credit": "出典", "screen": [1260, 180], "width": 520, "expand": [0.25, 0.40], "collapse": [0.75, 0.90] }
{ "type": "chart", "caption": "見出し", "credit": "出典", "points": [["2021-01", 158], ["2026-09", 180]], "ymin": 145, "ymax": 192, "yticks": [150, 170, 190], "unit": "円", "labels": [0, 1], "xlabels": [["2021", 0], ["2026", 1]], "drawSec": 3 }
{ "type": "sticker", "src": "assets/irasutoya/ramen_moyashi.png", "screen": [1500, 400], "width": 280, "credit": "イラスト：いらすとや" }
{ "type": "base", "layer": "gazo1", "show": [0.45, 1], "fade": 0.2 }
{ "type": "image", "src": "assets/mosaic_1948.png", "bbox": [west, south, east, north], "credit": "1948年の空中写真：米軍撮影(国土地理院)をつないで加工" }
```

`leader: true` は `at` の実地点からオフセットしたラベルへ線を引き、カメラ移動に追従する。`cameraPadding: { "bottom": 260 }` をトップレベルに指定すると、字幕帯などのため地図カメラに余白を確保できる。値は 1920×1080 基準の画素で、出力サイズに比例して適用される。

- 画面の座標 (`screen`) は 1920x1080 の上の px。出力の大きさが違っても同じ比率に縮む。
- 地理座標 `at` を指定したラベルの `offset: [x, y]` は、地物の投影後に表示位置をずらす。単位は 1920×1080 の画面上の px で、負の y は上方向。`screen` 指定には適用しない。
- `line` の `draw` は線が伸びていく区間。省略すると最初から全部見える。長さは平面の距離で測っている (短い線なら十分)。
  - `draw` の 2 つの数は秒ではなく、ショットの長さを 1 とした割合 (9.4 秒のショットで `[0, 2.6]` と書くと、9 秒たっても半分しか描けない)。
  - 始まりを 0 にすると、最初の画で線が点 1 つになり、そのショットのあいだ線が出ないことがある。始まりを `-0.005` のように 0 より少し前に置く (largest-empty-circle の冒頭、2026-12-15)。
- `counter` の `decimals` で小数の桁、`countEase: "linear"` で等速に数える (既定はだんだん遅く)。
- `image` の `src` はプロジェクトのフォルダからの相対パス。北が上の画像だけ。
- `quote` はニュースの引用カード (媒体名と日付の下に本文)。本文は「」で囲む。記事の文そのままでないとき (要約) は `"marks": false` で「」を外す。
- `panel` は画面に置く図 (グラフの PNG など)。画像の読み込みを待ってから撮る。グラフは別に作る (例: matplotlib で暗い背景、1 系列、凡例なし、見出しは `caption`)。 写真の高さは既定で 480 px まで。`height` を書くと、その高さまで大きくなる (縦横比は保つので、`width` も合わせて広げる)。

## 位置の取り方

- 地理院地図 (https://maps.gsi.go.jp/) で場所を開くと、URL に `#zoom/緯度/経度` が出る (緯度が先なので、JSON では入れ替える)。
- 線や範囲の座標は、地理院地図の作図機能で描いて GeoJSON で書き出すと楽。
- カメラの値は `--stills` で何度か試して決める。zoom 0.5 の違いで、写る範囲は約 1.4 倍変わる。

## 動き (モーショングラフィックス)

画面に置く重ね物は、出てからの秒数で動く。同じ JSON なら同じ動きになる。

| type | 入り | そのあと / 出 |
|---|---|---|
| `chapter` | 地形が暗くなり、肩書きの字間が詰まり、題が左から現れ、下の線が伸びる | 上へ抜けて消える |
| `label` (tag) | 0.5 倍から弾んで出る | |
| `label` (dot) | 文字が左から現れる | 点から輪が広がり続ける |
| `counter` | 下から上がってくる、線が伸びる、数を数える | |
| `quote` | 左から滑り込み、色の帯が伸び、本文がタイプライターで出る (`cps` 文字/秒、既定 30) | 左へ抜ける |
| `panel` | 左から右へ拭うように出て、写真がゆっくり寄る | |
| `chart` | 拭うように出て、目盛りが出て、線が `drawSec` 秒で引かれ、点と数字が線の到着で弾む | 最後の点が脈打つ |
| `bars` | 拭うように出て、棒が `values[0]` まで伸びる | `steps` の秒ごとに次の行の値へ、棒の長さと順位 (`sort`) が動く。`mask` で名前を「？」に、`highlight` の棒は黄色、`stepCaptions` が行ごとの見出し |
| `scatter` | 拭うように出て、点が左から順に降ってくる (`dropSec`) | `diagonal` で y = x が引かれ、`highlightAt` 秒から `highlight` の点が黄色で光り、輪が広がり続ける |
| `sticker` | 弾んで出る | ゆらゆら浮く |
| `subtitle` | 少し下から上がる | |

`show` の終わりが 1 未満なら、その時刻に向けて 0.3 秒で抜ける。1 なら次のショットへのカットで終わる。

`label` と `sticker` は `"enter": "none"` で入りの動きを消せる。前のショットの終わりにも同じ所に出ていた札 (隅の進捗の札など) に付ける。付けないと、カットのたびに弾んで出直し、意味のない動きで目を引く。箱根越えの動画の組み立て (`mark_carry_over()`、cowrite/section_builder.py) は、前のカットの終わりに同じ文字、同じ位置で出ていた札とステッカーに、これを自動で付ける。ゆらゆら浮く動きは残る。

## 地下を透かす (`plateauBuildings` の `xray`)

`plateauBuildings` の項目に `"xray": true` (または `{ "opacity": 0.75 }`) を付けると、その GLB を地面と建物の上に透かして描く (`page/xray.ts`)。トンネル、貯留槽、暗渠の川など、地面の下の模型に使う。

- 描く前に深度をクリアするので、地面と建物には隠れない。x-ray の模型どうしは深度で隠し合う (上から見ると、浅い物が深い物を隠す)。項目は配列の最後に置く。
- 高さは頂点ごとに強調の倍率で伸びる。地形を 3 倍にすると、強調した地面からの深さも 3 倍になる。
- 試作 (渋谷の東口の地下、2026-12-13): カメラが 80 度回っても、箱は同じ場所に留まった。真上に近い角度では、浅い箱が深い箱を隠す。深さを見せるときは、低い角度から見るか、浅い物から順に出す。
- 地上の物にも使える。建物を透かした上で、強調したい構造物 (高架、橋) だけを色付きで重ねる。項目ごとに深度をクリアするので、配列の順がそのまま重なりの順になる (後の項目が上に描かれる)。渋谷の国道 246 号、JR、首都高の 3 層 (`trial/make_three_layers.py`、2026-12-13) では、下の層から順に並べ、`opacity` のキーで 1 層ずつ出した。
- 模型は `projects/2026/12/12/shibuya-complex-valley/trial/make_underground.py` のように、箱の三角形を ECEF にして `geo.lidar_viaduct.glb_from_ecef` で書ける。

## 写真と地名の追加機能

`osmLabels: true` で `tile.yuiseki.net` の現代の地名 (OSM) を重ねる。同じ系統の Nominatim、Overpass、Valhalla は [osm-services.md](../../geo-video-production/references/osm-services.md)。出典は自動表示される。歴史的写真と組み合わせる際は現代の地名であると明示する。`photo_marker`、EXIF、撮影地点を指す線は [production-workflow.md](../../geo-video-production/references/production-workflow.md)、ラベルの衝突回避と動画での確認方法は [camera-and-label-review.md](../../geo-video-camera/references/camera-and-label-review.md) を参照する。

```json
{
  "type": "photo_marker",
  "src": "assets/photo.jpg",
  "caption": "写真に写るものの説明",
  "credit": "写真：撮影者名（利用条件）",
  "screen": [70, 80], "width": 760, "height": 650,
  "at": [135.5027289, 34.6692927], "targetLabel": "",
  "cameraAt": [135.5014261, 34.6691062], "cameraLabel": "写っている地物",
  "cameraLabelAnchor": "start", "cameraLabelOffset": [20, 45],
  "show": [0, 1]
}
```

上の座標はスキーマを説明する例であり、実際の写真と対応づけてはならない。`at` は枠からの線の行き先となる撮影地点、`cameraAt` は写真に写る地物の位置という既存キー名である。写真と関係がない地点を `cameraAt` に入れない。写真が現物の撮影場所を示すものか、空撮やイメージなのか確認する。
