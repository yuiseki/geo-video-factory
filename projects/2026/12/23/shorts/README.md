# 建物の 3D の比較 Shorts 8 本 (公開日は未定)

12 月 23 日に公開する予定だったものを、26 日へ、さらに 2027 年 1 月 (日は未定) へ移した。

仮説「建物の 3D は、見たくなる理由にはならないが、見始めた人を引き止める」を確かめるための 8 本。公開順、読み方、限界は projects/_release/_shorts/plan-2027-01-building3d.md。公開の操作は行わない。

## 再生成

このディレクトリで、ホストの資源制限を掛けて実行する。Python 3、NumPy、OpenCV、Pillow、SciPy、requests、openpyxl、Noto Sans CJK Black、VOICEVOX、FFmpeg (libmp3lame、h264_nvenc) を使う。

1. `python3 voices.py [本編/作品]`: stories.txt の台詞から音声を作る。声は雀松朱司 (12月20〜22日の Shorts と同じ)。
2. `python3 preview.py 作品...`: 台詞ごとに 3 コマの一覧を out/ に作る。
3. `python3 render.py [作品]`: 30 コマ毎秒で描き、公開準備先に動画、題、概要欄を書く。書き出しは GPU 1。
4. `python3 verify.py [作品]`: 尺、映像、音声、静止、題と概要欄を検査する。
5. 公開順、割付の JSON、観測表、全場面の一覧は、../../24/shorts/plan.py が作る (`python3 plan.py 2027-01-building3d`)。
6. `python3 -m pytest test_trial.py`: 割付の釣り合いと、効果の計算を検査する。

## 割付

stories.txt の各作品の 1 行目の末尾が割付。1 文字目が冒頭 5 秒、2 文字目が 5 秒以降で、1 が建物の 3D を使う。場面の関数は、実際に使ったかどうかを返し、render.py が割付と照合する。

場面は sky_fuji.py (スカイツリー、富士見坂) と shibuya_flat.py (渋谷、平屋)。依頼書は BRIEF.md。入力は公開済みの本編の書き出し、連番、写真で、git の外にあるものを含む。
