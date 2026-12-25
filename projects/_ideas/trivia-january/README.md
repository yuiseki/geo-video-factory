# 地理雑学放送局の候補を試す10本

[動画の在庫](../../_release/_shorts/trivia-january/) ・ [台本と図](../../2026/12/24/shorts-ideas/works/trivia_january.py) ・ [長編冒頭の採用基準](../../../docs/channels/geo-video-factory/series/地理雑学放送局/shorts-first.md)

公開前の区分です。12月26日朝に shorts_rank.py で集計すると、公開48時間前後の記録があり100回以上見られた39本のうち、5,000回以上は「道すじの形」が4/6本、ほかが1/33本でした。過去の結果を見て分類しているので、この差を新作の成功率には使いません。

## 長編で隣り合わせにできる話

各行のリンク先は、個別の出典と数値の範囲です。冒頭には48時間で5,000回以上の話だけを置きます。順番は公開結果を見て変え、既存の鉄道編・道路編にある同じ話と重複させません。

|話|接続に使う言葉|次に移るきっかけ|
|---|---|---|
|[大阪環状線](../../_release/_shorts/trivia-january/osaka/description.txt)|鉄道、距離、二つの経路|同じ駅を結ぶ別の道|
|[銀座線と丸ノ内線](../../_release/_shorts/trivia-january/ginza/description.txt)|鉄道、距離、二つの経路|二つの経路でも長さがほぼ同じ例|
|[京都から新大阪](../../_release/_shorts/trivia-january/kyoto/description.txt)|鉄道、距離、線路の間隔|線路どうしの距離からレールどうしの間隔へ|
|[桑名の踏切](../../_release/_shorts/trivia-january/kuwana/description.txt)|鉄道、線路の間隔、踏切|線路を渡るときの合図から温泉の信号へ|
|[ほっとゆだ駅](../../_release/_shorts/trivia-january/yuda/description.txt)|鉄道、駅、待ち時間|電車を待つ間に楽しめる場所|
|[海芝浦駅](../../_release/_shorts/trivia-january/umi/description.txt)|鉄道、駅、海|海に面した駅から海を渡る交通へ|
|[関門トンネル](../../_release/_shorts/trivia-january/undersea/description.txt)|海、徒歩、道路|海の下を歩く道から海を見下ろす道へ|
|[階段国道](../../_release/_shorts/trivia-january/stairs/description.txt)|海、徒歩、道路|道を歩く人から川を渡る人へ|
|[上津屋橋](../../_release/_shorts/trivia-january/bridge/description.txt)|道路、水、天候|大水と吹雪に備える道の工夫|
|[北海道の矢羽根](../../_release/_shorts/trivia-january/snow/description.txt)|道路、天候、標識|雪国の信号や標識の話へ|

10本で約5分です。長編では既存の話とつなぎ、ショートの5秒刻みの音を繰り返さず、台本から声を作り直して話の間に短い間を置きます。

## 再生成

リポジトリ直下で、各実行に作業場の資源制限を適用します。鉄道の入力は [国土数値情報 N02-25](https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-N02-2025.html) の鉄道区間と駅。測地線で区間ごとの長さを足します。京都の約3.8kmは南側へ離れた地点の一例で、全区間の最大離隔を主張するものではありません。温泉の点灯時刻は入浴体験記の例です。

1. [05_pairs.py](../line-shapes/trial/05_pairs.py) を実行し、線路の座標を再生成します。
2. [制作手順](../../2026/12/24/shorts-ideas/README.md) に従い、企画名を trivia-january として kana、check、look、voice、render の順に実行します。MP3は制作側の out/trivia-january/各話/mix.mp3 に残り、公開用MP4にはそのまま入ります。
3. ledger.py、scripts/shorts_stock.py で各表を更新します。動画とMP3はローカル保管です。
