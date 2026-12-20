# 富士山が見えるまで、ビルを消してみた

YouTube Shorts 用の試作。1080×1920、30 fps、30 秒。台詞と字幕は make.py の lines に記載。7.5 秒で最初の建物を外し、5 棟で山頂、82 棟で裾野まで見せる。24 秒で消去前に戻し、27 秒から同じ構図で結果を見せる。

本編 shots/ch01.json の描画済み連番 ../out/ch01/frames/ と建物の rise 終了時刻を使用。1 棟目の赤い強調区間をカット。シミュレーションの結果であり、実写や実測ではない。建物の高さと形は推定で、木と電柱を含まない。

## 再生成

本編の第1章の連番と VOICEVOX エンジン（VOICEVOX_URL、既定は localhost の 50021 番）、Python 3、NumPy、Pillow、SciPy、OpenCV、requests、Noto Sans CJK Black、FFmpeg、ffprobe が必要。ホストの資源制限下でこのディレクトリから python3 make.py、続いて python3 verify.py を実行。出力は out/fujimizaka.mp4。

## 概要欄用クレジット

東京・日暮里富士見坂から見た富士山を、地形と建物の3Dモデルでシミュレーションしました。数字はこのモデルと消去順での結果です。

- 地形・空中写真・建物外形　国土地理院の地理院タイルを加工
- 建物　国土交通省 Project PLATEAU（東京都 2025）、© OpenStreetMap contributors https://www.openstreetmap.org/copyright
- 声　VOICEVOX:雀松朱司
- 効果音　この動画用に正弦波から合成

音声は各台詞（out/0.mp3〜8.mp3）、効果音入りの通し音声（out/fujimizaka.mp3）、MP4 内のトラックとも MP3（48 kHz、192 kbps）。VOICEVOX の応答はメモリ内で処理し、通し音声は再圧縮せず動画に格納する。
