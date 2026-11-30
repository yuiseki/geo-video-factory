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

## dashsplat (2026-11-30)

- [dashsplat](https://github.com/R44VC0RP/dashsplat) (コードは Apache-2.0、56c652f を読んだ): Tesla の 6 台のドライブレコーダーの映像から、車の周りの街を 3D に建て直す。カメラの較正、姿勢、1 cm の路面のアトラス、木や柱や建物の Gaussian splat、走る車の追跡、後方からの視点を拡散モデルで描き直す。AI のコーディングエージェントの一団が 1 日と 1 晩で作り、うまくいかなかったことも段ごとの報告に残している。

依存にはしない。既定の手順が使うモデルの多くが非商用のため (THIRD_PARTY.md が自分で書いている)。描き直しの Difix-ref は NVIDIA License で非商用、深度の DA3-LARGE-1.1 と MapAnything は CC BY-NC、マスクの Mask2Former は Cityscapes で学習していて非商用扱い。商用可の代わりとして、NVIDIA Fixer (NVIDIA Open Model License)、DA3METRIC-LARGE、map-anything-apache (Apache-2.0) を挙げている。コード自体は Apache-2.0 なので、考え方と手順は借りられる。

取り入れる考え方 (路面のアトラス、pipeline/groundtex):

- テクセルごとに写真を混ぜず、1 テクセル 1 枚の写真を持ち主にする。持ち主の境目はグラフカットで決め、勾配の強い所や写真どうしが食い違う所を切らない。白線のようなつながった塗装は、全体が見える 1 枚に丸ごと持たせる。PLATEAU Infinite の building_fuse は良く見えた上位 3 枚の中央値で、姿勢のずれがあると看板が二重になる。この持ち主方式なら二重にならない。
- 露出と色の差は、平らで無彩色の画素から、メートル単位でなめらかな利得の場として推す。細部は混ぜない。
- 写真の位置の誤差は、32 cm 格子の上の上限つきの局所的なずらしで吸収する。写真ごとに姿勢を動かすのではない。
- すべてのテクセルに「写真で見た」か「推した」かの印を付け、地面の 40 m 以内のうち 53.1 % が推したものだと数字で出している。
- 検証用の写真を取り分ける (29 枚ごとに 1 枚)。その写真の位置から描いた絵と比べ、比べる下限には、使っていない近くの別の写真を同じ画素へ写したものを置く。
- 木の splat は樹冠がにじむと自分で書いている。木を写真から建て直すのは難しく、街路樹をコードで描く判断と矛盾しない。

## open-reality-view-tutorial (2026-11-30)

- [open-reality-view-tutorial](https://github.com/ady95/open-reality-view-tutorial) (コードは MIT、3b1d951 を読んだ): 韓国語の WikiDocs の本「テスラ リアリティビュー なぞり」の例題。実車を使わず、公開の走行データ (nuScenes)、CARLA、オープンなモデルだけで、車の後ろ上空から見た走行映像を作る。方法は 3 つで、最適化型の 3DGS と Difix による補正、feed-forward の 3DGS (DrivingForward)、Video DiT による生成。RTX 3090 1 枚で比べている。

依存にはしない。nuScenes と Argoverse 2 は非商用で (Argoverse 2 は CC BY-NC-SA 4.0)、Difix は NVIDIA の非商用ライセンス。どちらも README が自分で書いている。走行データの視点合成で、建物の外壁のテクスチャを写真から読み戻すこのリポジトリとは、解く問題も違う。

取り入れる考え方:

- 評価の表に基準の行を並べる (evaluation/rv_bench.py)。正解の画面を同じ推定器に通した行は推定器自身の誤差の床、動かない画面を出し続ける行は何もしない場合。PLATEAU Infinite で held-out の写真と比べるときも、何もしない場合 (写真を合わせない、混ぜない) と、近くの写真 1 枚という床を必ず並べる。
- 比べる画素を領域で分ける (reconstruction/compare_heldout.py)。PSNR を人の領域と車の領域で別々に測る。建物の面なら、看板の領域と無地の壁の領域で分けるとよい。無地の壁はどの方法でも差が出ない。
