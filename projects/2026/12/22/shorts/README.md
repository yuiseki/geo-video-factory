# 12月22日 Shorts 10本

公開先は projects/_release/_shorts/本編スラッグ/作品スラッグ。plan-2026-12-22.md に投稿順、判断基準、資料のリンクを記載。動画と作業中の音声はローカル生成。投稿操作は行わない。

## 再生成

このディレクトリで実行。Python 3、NumPy、OpenCV、Pillow、SciPy、requests、openpyxl、Noto Sans CJK Black、VOICEVOX、FFmpeg（libmp3lame、h264_nvenc）、ffprobe を使用。各処理は次の形式で実行する。

```sh
systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% -- python3 verify.py
```

1. voices.py は stories.txt の６台詞を５秒ずつ配置し、各台詞と効果音入り通し音声を MP3 で生成する。VOICEVOX_URL の既定は localhost:50021。音声は雀松朱司。対象限定時は本編スラッグ/作品スラッグを渡す。
2. render.py は短い作品スラッグを引数で指定できる。無指定時は全作品。15枚/秒の描画を30fpsに変換し、48kHz・192kbps MP3を再符号化せず格納する。design.py と sound.py は12/13の共通処理が元。preview.py land または flat で描画を確認できる。
3. verify.py は割付、時代表示、合成データによる比較、全900フレーム、音声、配布ファイルを検査し、代表60フレームを一覧化する。plan.py で配布用一覧・割付JSON・観測表を生成。既存の観測表は上書きしない。
4. trial.py は BADM の videos.json とタイトルが一意に一致した作品の Studio 観測だけを使用する。出力 JSON の features は観測担当が既存 features.json に追記できる形で、元データを自動更新しない。タイトル変更や重複の際は動画IDを確認して照合する。既定の入力はリポジトリ内 tmp/.cache/badm。判定は全作品で48時間経過し、前後15分の窓が閉じた後の結果を採用。再生3,000回到達を各セル同一の事前分布で評価し、乱数シード20261222、10万抽選。効果の符号は有りから無しを引いた差。独立性は仮定で、本編共有や投稿順の影響は除ききれない。

## 素材と根拠

- 11/24 tokaido-hakone-video/cowrite/narration-v0.5.md の第2・5章付近と明治以降の鉄道章、同ディレクトリの研究メモ。足柄は tokaido-hakone-least-cost、鉄道は tokaido-rail-hakone-bypass の GeoJSON。平安時代の道の正確な復元ではない。鉄道の２経路では平滑化条件も異なる。
- 12/11 mt-fuji-disappear/cowrite/script-v0.7.md、research-edo-prints.md、credits-commons.json、assets/commons。画像は説明欄で出典を明示。
- 12/12 shibuya-complex-valley/scripts/script.v0.3.md 第１章の地面と線路の高さを比較。
- terrain.py は国土地理院の標高タイル（tmp/.cache/gsi/dem_png）を高さ強調して斜め投影し、南側の地表を優先して描画する。湖の色は標高と勾配による概略表現。地名の位置、噴火・崩壊・交通の表現は模式的。
