# 東海道・箱根編のショート5本

本編の公開スラッグは tokaido-hakone。各作品を projects/_release/_shorts/tokaido-hakone/ の下に分ける。公開先にアップロードする処理はない。

## 再生成

このディレクトリでホスト指定のCPU・メモリ制限を掛けて実行する。必要なものは Python 3、Pillow、NumPy、SciPy、OpenCV、requests、Noto Sans CJK Black、ffmpeg（libmp3lame、libx264）、ffprobe、VOICEVOX エンジン（VOICEVOX_URL で指定できる）。

1. python3 voices.py で話者52（雀松朱司）のナレーションと合図音を合成する。台詞ごとのMP3と通し音声 mix.mp3 を out/各スラッグ/ に出力する。
2. python3 render.py で動画を生成し、公開準備用の video.mp4、title.md、description.txt を更新する。どちらのスクリプトもスラッグを引数に渡すと対象を限定できる。
3. python3 verify.py で5本の書き出しを検査する。字幕、絵、読みの最終判断には通常速度の再生も必要。

stories.txt は1作品1段落。先頭にスラッグと題、続けて5秒ずつの台詞・画面の要約・シーン名を空白区切りで記す。字幕内の | は改行。音声合成時に丹那を「たんな」と指定。各スラッグの txt は概要欄の本文。映像は縦1080×1920、30fps、900フレーム。48kHz、192kbpsのMP3を再エンコードせずに格納する。

## 入力と限界

- 三島と御殿場は隣の tokaido-rail-hakone-bypass/routes_wgs84.geojson を使用。現在の線形で大まかな位置関係を表す。下土狩駅は北緯35.1295度、東経138.895275度付近を御殿場線に投影した。勾配の比較条件は gotemba.txt に記載。
- 足柄は tokaido-hakone-least-cost/tokaido_hakone_wgs84.geojson と本編の out/calc/yokobashiri_sakamoto_20m.json（cowrite/calc/yokobashiri_sakamoto.py で生成）の横走候補Aを使う。古道を復元したものではない。
- 地図には共有キャッシュ tmp/.cache/gsi/dem_png の標高タイル（z12、海域などで空のタイルはz11を参照）が必要。地図は北が上。豆相人車鉄道は経路の模式図。
- 素材は本編の assets/commons/Tanna_Tunnel_under_construction.jpg、assets/irasutoya/steam_locomotive.png を使用。後者は進行方向を反転。車両・人物・牛・パック・断面図は説明用に描画。丹那の酪農は工事前からあり、工事に伴う渇水が転換を促した。資料は各概要欄を参照。
