# 読んで見送ったもの、取り入れる考え方

## manhattan-free-roam と tokyo-free-roam (2026-11-29)

- [manhattan-free-roam](https://github.com/huangserva/manhattan-free-roam) (コードは MIT、bb92af6 を読んだ): OpenStreetMap の建物を押し出したマンハッタン中心部を、ブラウザ (Three.js) で歩く・走る・飛ぶ。地標は AI 生成の 3D モデル。同じ街を Blender Cycles に書き出し、借りた GPU で 60 秒の映像にした。
- [tokyo-free-roam](https://github.com/Ralphbupt/tokyo-free-roam) (上の fork、コードは MIT、b61e98d を読んだ): 東京の 5 地区。建物の外形と高さは PLATEAU、地標と 60 m 以上の建物だけ LOD2 の形。地区の外 16 km は低詳細の遠景。実時刻の太陽・月・天気、左側通行、多人数。

どちらも依存にしない。目指す絵が違うため。

- PLATEAU のテクスチャも写真も使わない。LOD2 は形だけ取り (テクスチャは落とさない)、壁は 1 つのシェーダーで手続き的に描き、看板は架空の店名を生成して貼る。このリポジトリは、元のテクスチャと写真で実在の街の今の姿を描く (PLATEAU++、写真のアトラス)。
- 資産のライセンスが混ざる。都市データ (OSM 由来) は ODbL、車や地標のモデルは AI 生成で CC BY 4.0、天気は Open-Meteo の非商用の無料接口。

取り入れる考え方:

- カメラ経路の自動検査。ショットごとの 5 コマの一覧と、建物を突き抜けていないか、速すぎないかの検査 (`tools/contact-sheet.mjs`)。上野の画角探しでカメラが建物の中に入った (2026-11-29) ので、画角を決める前に視点が建物の中に無いことを機械で確かめる。
- 同じ機位の before と after を、変更のたびに必ず出す (`tools/still.mjs`、検査用の固定機位 `shots/check-views.json`)。making-of の結論も「AI に言葉で変更を説明させず、同じコマの比較画像を出させる」。
- 看板の権利の扱い。実在の看板を避けるため、架空の店名と広告を生成して貼る (`tools/make_signs.py`)。写り込んだ看板の除去義務がある素材 (購入した 3D スキャンなど) を絵に使う場合の、差し替えの選択肢になる。
- 絵の難点の記録。湿った路面は鏡のようになって最も嘘っぽい。均一な壁は樹脂の模型に見え、ガラスのわずかな傾き、壁の汚れ、屋上の設備、空の色に合わせた霞で直った。物理的な太陽の下では、壁の反射率 0.72 は白飛びする。

## 街路樹のモデル: Quixel Megaplants と Valley (2026-11-30)

- [Quixel Megaplants](https://www.fab.com/sellers/Quixel%20Megaplants) (Fab、2025-11 出品): 木のモデルではなく、Unreal Engine の Procedural Vegetation Editor 向けの植物のレシピ。出品者自身が Experimental と書いている。ライセンスは Fab Standard License で、Unreal の外で使うこと、組み込んだ作品を商用で配ることは許されるが、素材を単体で再配布することは禁じられている ("Resell or redistribute the asset for free on a standalone basis")。一覧は JavaScript で描かれ、樹種と形式は読めなかった。
- [Valley の植物カタログ](https://valley.kogus.dev/catalog/): ブラウザの 3D の草原と、草花 28 種を 2 体ずつ生成した GLB。英国の牧草地の草で、木は無い。カタログとトップページにライセンスの記載が無い。

どちらも使わない。このリポジトリの描画系には Unreal が無く、レシピを外へ持ち出せるか分からない。PLATEAU Infinite の建物や場面を再配布できる形に保つには、単体の再配布を禁じる素材も、ライセンスの無い素材も入れられない。

代わりに、木はコードから生成する (`packages/pipeline/plateau_inf/tree_shape.py`)。置き場所と樹種は OSM の `natural=tree` と `natural=tree_row` から読む (`osm_street_trees.py`)。Valley から取り入れる考え方は、参照種の形態から種ごとに数個体を生成して並べる作り方で、植え込みや草地を足すときに使える。
