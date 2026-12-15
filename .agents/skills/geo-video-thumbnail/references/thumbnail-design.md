# サムネイルの設計基準と生成手順

## 1. 構図と文字の設計（`geo-video-art-direction` の適用）

- **文字数を絞る**: サムネイルは読ませる記事ではなく一瞬の看板。主見出しは **8〜14 文字前後** に絞り、補足（地名・年代・データ名）は小さなキッカー／ラベルへ逃がす。
- **右下を避ける**: YouTube 一覧では右下に動画の再生時間バッジが重なる。主見出しや重要な数値・地名ラベルは左側または上側へ寄せる。
- **実ウェイトと暗いグラデーション**: 地形や空中写真の上に白文字を置くときは、左〜下側に暗い半透明グラデーションを敷き、文字側には実ウェイトの太字（`Noto Sans CJK JP` Black/Bold）と明確な縁取り／ドロップシャドウを使う。
- **主図を見せる**: 地図や 3D 建物の「一番見せたい場所」を文字で覆い隠さない。背景フレームの切り出し時刻をずらすか、文字ブロックを反対側の余白へ寄せる。

## 1.4 主語を省かない

サムネイルの文字、画面の大きな文字、語りのどれでも、主語を省かない。「なぜ、3つ？」ではなく「「東海道」が、3つ？」と書く。文末に「？」があれば問いだと分かるので、「なぜ」は要らない。持ち主の指示 (2026-12-11、例外なし)。

## 1.5 A/B テストを前提に、案を 3 つ作る

YouTube Studio では、題とサムネイルを最大 3 案まで比べられる (視聴時間で比べる)。そのため、サムネイルを 1 つに決めきる必要は薄い。

- サムネイルは、狙いの違う案を 3 つ作る。たとえば、謎を立てる案、数字で比べる案、視聴者の体験に寄せる案。同じ狙いで色や文字だけを変えた 3 案にしない。どの狙いが効いたかが分からなくなる。
- 案ごとに「誰に、何を期待させるか」の仮説を書く。本編で回収しない約束はしない。
- 比べた結果 (どの案が、どの期間に、どれだけの視聴時間を得たか) をプロジェクトに記録し、次の動画の初めの 3 案に生かす。
- 比べる順は、サムネイルが先。題を 1 つに固定してサムネイルの 3 案を比べ、そのあと勝ったサムネイルに固定して題の 3 案を比べる。題とサムネイルは同時に変えない。この順は例外なく常に守る。持ち主は、サムネイルのほうが明らかに重要だと考えている (2026-12-14)。理由は、視聴者の画面ではサムネイルが常に題より大きな面積を占めるから (持ち主、2026-12-15)。
- サムネイルで答えを明かさない。町の名前、順位、勝つ側、答えを表す色分け (チェーンの色で塗った区など) を出さず、問いか、何をしたかだけを書く。題も同じ (持ち主、2026-12-14)。
- 候補はプロジェクトの thumbnails/candidates/ に置く。公開の置き場 (projects/_release/.../thumbnails/) には、A/B テストに出すと決まったものだけを写す (持ち主、2026-12-14)。

## 1.6 シリーズ「地理異変探索室」の印

- シリーズの回のサムネイルには、どこかに必ず「異変」の 2 文字の印を置く (持ち主、2026-12-16)。印は 2 種類: 紙の札に押した赤い判子 (hanko) と、丸い黄色のシール (sticker)。どちらにするかは A/B テストで確かめる。
- 作り方は `assets/ihen_stamp.py` (`paste_stamp`)。題の大きな文字も同じ所の `headline` で、黄色の文字に赤い縁と白い外縁、書体は Dela Gothic One (OFL) にそろえる。チャンネルでそろえるのは、この印と文字の約束まで。構図と画は回ごとに変える。
- 印が「異変」と言うので、文字は「異変」を繰り返さず、異変の中身 (7 か所ある、東京が無い) を書く。
- 印は右下に置かない (再生時間の札が重なる)。
- 「何かがおかしい」の調子を出すときは、血しぶきやしたたりのような怖さの飾りに頼らない (持ち主、2026-12-16、やりすぎ)。違和感は文字そのもので出す: `assets/ihen_stamp.py` の `uneasy_headline` は 1 字ずつ書体、大きさ、傾き、高さを変え、目を止めたい 1 字だけを赤く大きくする。
- 地図を背景にするときは、小さくしても形が分かるように置く。日本全体なら、北海道から九州までを欠けずに入れ、人の住む光だけでなく陸の形と海岸線も薄く敷く (光だけだと、人の少ない北海道や山地の形が消える)。例は projects/2026/12/14/centre-of-japan/thumbnails/anomaly.py。

## 2. 生成コマンド例

プロジェクト作業ディレクトリ（例: `projects/YYYY/MM/DD/<slug>/`）に `thumbnail.html` をコピーし、`out/thumbnail/` へ書き出す手順。

```bash
# 1. 本編動画の指定秒（例: 12.5 秒）から代表フレームを抽出
mkdir -p out/thumbnail
ffmpeg -y -ss 12.5 -i out/episode.mp4 -frames:v 1 out/thumbnail/hero.png

# 2. テンプレートをコピーして見出し・キッカーを編集
cp .agents/skills/geo-video-thumbnail/assets/thumbnail.html out/thumbnail/thumbnail.html
```

```bash
# 3. Playwright (Chromium) で 1280x720 撮影し、2MB 未満 JPG に変換
node -e '
const { chromium } = require("playwright");
const path = require("node:path");
(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1280, height: 720 } });
  await page.goto("file://" + path.resolve("out/thumbnail/thumbnail.html"), { waitUntil: "networkidle" });
  await page.evaluate(() => document.fonts.ready);
  await page.screenshot({ path: "out/thumbnail/thumbnail.png" });
  await browser.close();
})();
'

ffmpeg -y -i out/thumbnail/thumbnail.png -q:v 3 out/thumbnail/thumbnail.jpg
ffprobe -v error -show_entries stream=width,height -of csv=p=0:s=x out/thumbnail/thumbnail.jpg
ls -lh out/thumbnail/thumbnail.jpg
```

## 3. 完了前の検品

- **縮小視認性**: 生成した `thumbnail.jpg` を横幅 200px 相当に縮小して表示し、文字が潰れず一瞬で内容が伝わるか確認する。
- **仕様確認**: `1280x720`・ファイルサイズ **2MB 未満** であることを確認する。
- **誤認防止**: イメージ写真や過去写真を使う場合は、サムネイルや概要欄で年代・出典の誤解を生まないようにする。
