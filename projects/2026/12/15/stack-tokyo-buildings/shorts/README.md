# 東京の建物を全部積み上げたら、どこまで届く？

縦型ショートの試作。30 秒、1080×1920、30 fps。out/tower.mp4 と効果音入りの out/tower.mp3 を生成。台詞別の out/0.mp3〜8.mp3 も含め、音声はすべて MP3（48 kHz、192 kbps）。動画には通し音声を再圧縮せず格納する。

## 計算と演出

本編と同じ trial/records.py の高さがある東京23区の建物を seed 1 で並べて累積する。100 km に届くのは10,968棟、400 km で43,344棟、全1,871,391棟で17,137.4 km。地球の直径は12,742 km、地球と月の平均中心間距離384,400 km は塔の約22.4倍。

建物の幅、街の高さ、塔の太さ、冒頭の月、富士山とISSの形は模式表現。最後は地球と月の直径、中心間距離、塔の高さを同じ縮尺にする。

## 再生成

本編と同じ PLATEAU 高さキャッシュ（trial/fetch_heights.py）、thumbnails/assets の地球と月の画像、opening/compose.py の依存環境、SciPy、requests、Noto Sans CJK、FFmpeg、ffprobe、VOICEVOX エンジン（VOICEVOX_URL で指定可）を使用。ホストの資源制限下で shorts ディレクトリから python3 make.py、python3 verify.py の順に実行する。

## 概要欄用クレジット

- 建物　国土交通省 Project PLATEAU（2025年度、東京23区）を加工
- 地球　NASA Blue Marble（NASA GIBS）
- 月　NASA SVS「CGI Moon Kit」
- 声　VOICEVOX:四国めたん
- 効果音　正弦波から合成
