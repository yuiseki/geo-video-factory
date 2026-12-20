# コンビニと冬至の山手線の縦型ショート

各本編の shorts/stories.txt に題、台詞、字幕、絵の指定を保存。共通の音声・描画処理はこのディレクトリ。全作品が30秒、1080×1920、30fps。公開準備先は projects/_release/_shorts/本編スラッグ/ショートスラッグ/。自動投稿はしない。

| 本編 | 作品 | 注目点 | 冒頭の問い・見せ場 |
|---|---|---|---|
| tokyo-konbini | neighbors | 人 | 既に到着した二人が会えない |
| tokyo-konbini | long-walk | 人 | 夜に牛乳を切らしたら、どれだけ歩くか |
| tokyo-konbini | density | 技巧 | 8,210地点の徒歩５分圏の店舗数を立ち上げる |
| tokyo-sunshine-sta | meeting | 人 | 寒い日に駅前で人を待つならどちらか |
| tokyo-sunshine-sta | shadow-race | 技巧 | 朝から夕方までの渋谷の影を５秒に圧縮する |
| tokyo-sunshine-sta | sky-duel | 技巧 | ２地点の空の輪郭と太陽の軌跡を同時に見せる |

## 再生成

このディレクトリでホスト指定の資源制限を掛け、以下の順で実行する。Python 3、NumPy、Pillow、OpenCV、requests、SciPy、Noto Sans CJK Black、FFmpeg（libx264 と libmp3lame）、ffprobe、VOICEVOX（VOICEVOX_URL で指定可）を使用。

1. python3 aerial.py で国土地理院の全国最新写真（シームレス）を out/photo にキャッシュする。地図上の位置は本編の chapters/ch06.json と ch07.json を参照。
2. python3 voices.py で台詞と効果音入りの通し音声を作る。各台詞および mix.mp3 は out/本編スラッグ/ショートスラッグ/ に保存する。
3. python3 render.py で動画を生成し、各公開準備先の video.mp4、title.md、description.txt を更新する。音声は48kHz・192kbpsのMP3をそのまま格納する。2と3は引数に tokyo-konbini/density 等を渡して作品を限定できる。
4. python3 verify.py で公開準備先の6本の尺、映像、音声、文書を検査する。

コンビニの入力は本編 results/walk5_cells.csv、walk5_summary.md、walk5_battle.md とショット座標。待ち合わせは架空の会話で、牛乳の回は営業時間や実際の徒歩経路を考慮しない。山手線は本編 scenes/sun3d の渋谷・池袋、trial/out/open_sky の eyes.csv、sunlit.npz、skylines.npz、picks.json を使用。天空図は天頂からの角度の正弦を半径にした。時刻は真太陽時。

## 公開後の比較

公開から同じ時間が経った時点で、フィードに表示された回数、視聴を選んだ割合、平均視聴時間、エンゲージビュー、高評価数、登録者の増減を控える。高評価率の分母には実測のエンゲージビューを使う。題材も変えているため、各本編内の傾向を先に見て、演出だけの因果効果と決めつけない。露出が極端に少ない作品は保留とする。
