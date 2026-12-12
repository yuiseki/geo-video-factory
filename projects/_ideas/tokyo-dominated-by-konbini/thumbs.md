# サムネイルの候補

池袋とファミリーマートの動画。2026-12-13、v0.1。titles.md の案 1〜5 を、1 案 1 枚で描いた。画像は thumbnails/candidates/ に置く (JPG は git に入れない。trial/thumb_data.py と trial/thumbs.mjs で作り直せる)。

## 共通

- 色は 1 色 1 意味: ファミリーマートは緑、セブン-イレブンは橙、ローソンは青、その他は灰。どの案でも同じ。
- 店の位置は AllThePlaces、背景の地図は東京 23 区の凍結 OSM (2026-08-31)。地図を使う案は、左下の帯に出典を出す。右下は再生時間のバッジで隠れるので、大事なものを置かない。
- 数は results/ の数と同じ。thumbs.mjs は、池袋の 200 m が 24 店とファミリーマート 15 店、サンシャイン60 の 800 m が 52% でないと止まる。

## 候補

- an1-yamanote-ikebukuro.jpg (案 1): 山手線の 30 駅を、駅から 200 m の店の数に比例した丸で描く。池袋だけ赤で「1位 24店」。新宿、渋谷、東京に店の数。
- an2-ikebukuro-famima.jpg (案 2): 池袋の地図に、駅ポリゴンから 200 m の範囲 (破線) と中の 24 店。「池袋は ファミマだらけ？」と「15 / 24店」。主語を省かないため「池袋は」を入れ、「？」があるので「なぜ」は書かない。
- an3-not-shinjuku.jpg (案 3、補足を直したもの): 「山手線でコンビニが一番多い駅は」の下に「新宿じゃない。渋谷でもない。」。池袋 24 店、新宿 16 店、渋谷 15 店の棒。「密度」は使わない (面積あたりでは田町が 1 位)。
- an4-two-head-offices.jpg (案 4): 左がサンシャイン60、右が msb Tamachi。本社から 800 m の店を色分けし、ファミリーマートの割合 52% と 26%。持ち主の補足「でも田町は本社効果っぽくない」は、本編の逆転を先に明かすので入れなかった。
- an5-remove-famima.jpg (案 5): 同じ池袋の地図を左右に並べ、右はファミリーマートを消した図。左に「1位 24店」、右に「池袋は 4位、9店 (1位は新宿)」。

案 6 は描いていない。titles.md のとおり、西友 (西武百貨店の系統) と西武鉄道を 1 つの「西武」に見せてしまうため。

## 作り方

```
uv run -q --with 'duckdb>=1.5.5' python -I trial/thumb_data.py <OSM parquet の場所> <data.json>   # p1_chain_rank.py の後、chocho.duckdb のある所で
node trial/thumbs.mjs <data.json> <作業の場所>
ffmpeg -i <作業の場所>/an1-yamanote-ikebukuro.png -q:v 3 thumbnails/candidates/an1-yamanote-ikebukuro.jpg   # 5 枚とも
```
