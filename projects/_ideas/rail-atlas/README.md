# 地図で測る鉄道と街の雑学 20 本

すべて単独で公開できる、日付未定のショートです。表は題材で分けています。地理雑学放送局の長編に組み込むときは、[ショートでの採用基準](../../../docs/channels/geo-video-factory/series/地理雑学放送局/shorts-first.md) に従い、公開48時間で5,000回以上の話を冒頭の候補にします。[鉄道と道路の別の10本](../trivia-january/README.md) もあわせると、全30本で15分です。

## 線路の形をたどる 10 本

駅の位置関係と、実際に線路が通る場所を比べます。表の2列は地図上の距離で、営業キロとは異なります。

|動画|両端の直線|線路|長編でつながる話|
|---|---:|---:|---|
|[千葉駅から安房鴨川駅、東西のずれは何キロ？](../../_release/_shorts/rail-atlas/boso/video.mp4)|56.17km|92.49km|半島・海岸・遠回り|
|[上越新幹線、高崎のほぼ真北にある新潟まで何キロ？](../../_release/_shorts/rail-atlas/joetsu/video.mp4)|176.62km|192.58km|新幹線・経度・雪国|
|[江ノ電の線路をまっすぐ伸ばすと、鎌倉を何キロ通り過ぎる？](../../_release/_shorts/rail-atlas/enoden/video.mp4)|6.09km|9.84km|海岸・江の島・線路|
|[北海道新幹線、新青森と新函館北斗は東西に何キロずれる？](../../_release/_shorts/rail-atlas/hokkaido/video.mp4)|119.57km|148.66km|海峡・新幹線・経度|
|[香川から高知まで、土讃線は直線の何倍の長さ？](../../_release/_shorts/rail-atlas/shikoku/video.mp4)|80.64km|126.06km|四国・山・県境|
|[中央線で新宿から甲府へ、南北には何キロ移動する？](../../_release/_shorts/rail-atlas/chuo/video.mp4)|102.36km|121.04km|山・緯度・直線|
|[函館から小樽回りで札幌へ、線路は直線の何倍？](../../_release/_shorts/rail-atlas/hakodate/video.mp4)|152.65km|285.55km|北海道・小樽・緯度|
|[九州新幹線、博多と鹿児島中央は東西に何キロ離れている？](../../_release/_shorts/rail-atlas/kyushu/video.mp4)|222.49km|256.42km|新幹線・九州・経度|
|[銀座線を渋谷から浅草までまっすぐにしたら、何キロ縮む？](../../_release/_shorts/rail-atlas/metro/video.mp4)|10.33km|14.18km|東京・地下鉄・近道|
|[山陽新幹線は、新大阪から博多まで南へ何キロ下る？](../../_release/_shorts/rail-atlas/sanyo/video.mp4)|485.43km|554.14km|新幹線・西日本・緯度|

## 駅の緯度・経度を比べる 5 本

海や山を挟む街、同じ緯度や経度に並ぶ街の話です。

|動画|東西差|南北差|長編でつながる話|
|---|---:|---:|---|
|[新横浜駅と大宮駅、東西のずれは何メートル？](../../_release/_shorts/rail-atlas/twin/video.mp4)|0.51km|44.32km|新幹線・首都圏・経度|
|[横浜駅と鳥取駅、南北には何キロ離れている？](../../_release/_shorts/rail-atlas/coast/video.mp4)|489.73km|3.18km|港・日本海・緯度|
|[秋田駅と盛岡駅、南北に何キロずれている？](../../_release/_shorts/rail-atlas/tohoku/video.mp4)|86.36km|1.76km|東北・県庁所在地・緯度|
|[青森駅と函館駅、東西の差は何メートル？](../../_release/_shorts/rail-atlas/strait/video.mp4)|0.70km|104.81km|港・海峡・経度|
|[新大阪駅と三重県の津駅は、直線で何キロ離れている？](../../_release/_shorts/rail-atlas/ise/video.mp4)|92.56km|0.09km|近畿・県庁所在地・緯度|

## どちらが近いかを当てる 5 本

列車に乗ってかかる時間と、地図上の近さが一致するかを考える話に使えます。

|動画|近い駅|遠い駅|長編でつながる話|
|---|---:|---:|---|
|[東京駅から札幌と博多、直線距離は何キロ違う？](../../_release/_shorts/rail-atlas/north/video.mp4)|札幌 831.36km|博多 887.46km|東京・北海道・九州|
|[博多駅から那覇空港駅と東京駅、直線距離は何キロ違う？](../../_release/_shorts/rail-atlas/island/video.mp4)|那覇空港 860.88km|東京 887.46km|九州・沖縄・空港|
|[函館駅から青森と札幌、直線で何キロ違う？](../../_release/_shorts/rail-atlas/ferry/video.mp4)|青森 104.81km|札幌 152.66km|海峡・北海道・本州|
|[高松駅から岡山駅と高知駅、直線では何倍違う？](../../_release/_shorts/rail-atlas/seto/video.mp4)|岡山 36.86km|高知 98.53km|四国・海峡・本州|
|[東京駅から新潟駅と名古屋駅、距離の差は何キロ？](../../_release/_shorts/rail-atlas/inland/video.mp4)|新潟 255.46km|名古屋 268.20km|東京・山・日本海|

## 測り方と再生成

- [国土数値情報 鉄道 N02-25](https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-N02-2025.html) を加工。路線ごとに駅形状の頂点の経緯度を平均して代表点とし、複数の路線がある駅を街の比較に使うときは [measure.py](measure.py) で先に登録した点を使います。駅舎の大きさや代表点の選び方で小さな差は変わります。
- 線路は同一路線のデータをグラフにして、指定駅の代表点に近い頂点を順に結びます。60m未満の切れ目を補う処理は [01_paths.py](../line-shapes/trial/01_paths.py) を使います。GRS80楕円体上で長さを足し、線路の両端の直線距離と比べます。
- 駅どうしの距離は代表点間の測地線長です。南北差は経度をそろえ、東西差は最初の駅の緯度を使って換算します。図の直線は地図上の模式表示です。差や倍率は丸める前の値から求めます。
- [台本・作画・出典](../../2026/12/24/shorts-ideas/works/rail_atlas.py) と [検算](../../2026/12/24/shorts-ideas/test_atlas.py)。リポジトリ直下で measure.py を実行してから、[共通の生成手順](../../2026/12/24/shorts-ideas/README.md) の企画名に rail-atlas を指定します。各実行には作業場の資源制限を適用します。
- 動画とMP3はローカル保管です。各動画と同じフォルダに title.md と description.txt があります。音声原本は制作側の out/rail-atlas/各話/mix.mp3 にあります。
