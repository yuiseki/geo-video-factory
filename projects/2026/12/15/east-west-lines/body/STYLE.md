# 本編の章の決めごと (章を作るサブエージェント向け)

本編は 9 章。1 章を 1 つのフォルダ `body/chNN/` で作り、章ごとに作り直せるようにする。章どうしは import しない。共有するのは `body/common.py` (読むだけ、書き換えない)、下に書いた入力、この決めごと。

## 入力 (読むだけ、書き換えない)

- 台本: `../script.md` の自分の章。語り、画、数字と出典が書いてある。「画」は案で、語りに合うなら変えてよい (変えたら報告に書く)。
- 語りの音声: `body/out/chNN/voice.wav` と `body/out/chNN/lines.json` (各行の text、kana、start、dur。start は voice.wav の頭からの秒。頭に 0.5 秒、終わりに 1.0 秒の無音)。語りは確定済みで、VOICEVOX を呼ばない。語りを変えたいときは報告に書く。
- 共通の部品: `body/common.py`。夜景の地図 (`night(cam)`)、線 (`draw_line`、`draw_lines`、名前を呼ぶ前は描かない)、線の片側を線の色で薄く塗る (`tint(frame, cam, lid, alpha, side="side"|"west"|"mixed")`)、点と札 (`pin`)、右上の札 (`panel`)、東の割合の横棒 (`chart`)、写真 (`photo_frame`)、数字のカード (`card`)、字幕 (`subtitle`、`line_at`)、出典の帯 (`credit`)、書き出し (`write_video`、`stills`)。カメラは (経度, 緯度, ppd)、ppd は緯度 1 度あたりの画素。列島全体は ppd 60 前後、中部の束は 150 前後、市は 500 前後。`cam_lerp` で動かす。足りない部品は自分の render.py の中に書く。
- 数字: `trial/out/split_by_line.json` (common.SPLIT)、`trial/out/kakei_beef_pork.json`、`research/findings.md`。台本の数字と違ったら、台本ではなく報告に書く。
- 1 km メッシュ: `<repo>/tmp/.cache/east-west-lines/mesh_eastcount.parquet` (列 lon、lat、pop、pref、code5、east_count、east_count9、diag、merid)。

## 出力

- 書き出すスクリプト: `body/chNN/render.py`。`from common import *` は `sys.path.insert(0, str(Path(__file__).resolve().parents[1]))` のあと。引数なしで `body/chNN/candidates/chNN.mp4` を書き (`write_video(N, make_frame)`)、`--stills` で `stills(N, make_frame)` の一覧だけを書く。長さは voice.wav と同じ (write_video が合わせる)。
- 写真を使ったら `body/chNN/credits.json` (ファイル名、取得元の URL、作者、ライセンス、加工) を書く。写真のファイルは `<repo>/tmp/.cache/east-west-lines/photos/` に置く (gitignore の外にリポジトリへ入れない)。
- 自分のフォルダの外のファイルを作らない、書き換えない (tmp/.cache への素材の保存は例外)。git の commit をしない。

## 画面の決めごと

- 色は 1 色 1 本 (common.LINES)。線の色をほかの意味に使わない。東と西を色で言うときも、線の色で「線の東側」を塗るだけにする。
- 右上の札 `panel(frame, lit, flash)`: 自分の章の頭で、前の章までの線が灯っている。自分の章の線は、語りでその線の名前を呼んだ行 (「1本目は、電気の境目です。」など) の start から 0.4 秒で灯す (`flash={lid: ramp(t, start, start+0.4)}`)。札は全部の場面で同じ位置に出し続け、動かさない。全画面の写真の上では alpha 0.6 にしてよい。8 章と 9 章は 11 本とも灯ったまま。
  - 章の頭で灯っている線: 1 章 なし、2 章 freq、3 章 +istl、4 章 +dialect、5 章 +ntt meti、6 章 +jma sangen、7 章 +donbei zoni、8 と 9 章 全部。
- 消さずに積む: 地図の場面では、前の章までに名前を呼んだ線を細く (width 3、alpha 0.55) 描いておく。自分の章の線は太く (width 6)、名前を呼んだ所から `draw` で北の端から引く (1.5〜2.5 秒)。
- 東の割合の横棒 `chart(frame, lids, grow)`: 章の終わり近く、その線の人口を言う行で、自分の線の棒を伸ばす。前の章までの棒は最初から出ている。lids は common.ORDER の順で、その章までの線。8 章で割合の順に並べ替える (`order`、`prev_order`、`move`)。
- 字幕: `subtitle(frame, line_at(lines, t))`。画面下、2 行まで。字幕の上 (y 880 より下) に札やカードを置かない。
- 出典の帯: `credit(frame, text)` を毎コマの最後に。人口の場面は common.POP_CREDIT、線の地図の場面は POP_CREDIT と LINE_CREDIT を「 / 」でつなぐ。写真は「写真: 作者 / Wikimedia Commons (ライセンス)」、切り抜いたら「切り抜き」と添える。イラストは「イラスト: いらすとや」。字幕があっても常に最下部。
- 地図の場面は続けて 2 つまで。地図は位置と形が話の要のときだけ。数字はカードかチャート、人や物は写真かいらすとや。
- 写真は画面いっぱいに大きく、ゆっくり寄る (`photo_frame`)。写真は 1 章に 3 枚まで。ウィキメディア・コモンズの CC0、パブリックドメイン、CC BY だけ。CC BY-SA と NC は使わない。人の顔が分かる写真、商品のロゴやパッケージが主役の写真は使わない。API: `https://commons.wikimedia.org/w/api.php?action=query&prop=imageinfo&iiprop=url|extmetadata&iiurlwidth=1920&titles=File:...&format=json` (User-Agent は一般的な名前で、個人の情報を入れない)。見つからなければ、いらすとやか、カードで済ませる。
- いらすとや (https://www.irasutoya.com/): 1 章 3 点まで。PNG は `<repo>/tmp/.cache/irasutoya/` に置き、使った絵の URL を報告に書く。
- 動きには意味を: 弾ませるのは見てほしいものだけ。説明しない札は置かない。出し続ける札をカットで動かさない。
- 画面に章の番号、章の題、「山場」などの役割の言葉を出さない。小さな注釈を並べない。
- 主語を省かない (画面の字も)。「東 6166万人」でなく「電気の線の東 6166万人」。
- 数字は `common.man()` で「6166万人」「1億926万人」の形。割合は小数 1 桁。
- 場面の切り替えは 0.3〜0.5 秒のクロスフェードか、カメラの移動。黒の画面を挟まない。

## 進め方

- 実行は必ず上限を掛ける: `systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=300% -- uv run --no-project -q --with 'duckdb>=1.5.5' --with numpy --with pillow --with shapely python render.py` (body/chNN/ で)。3 章を同時に作るので、1 章 5 GB、CPU 3 コアまで。
- 先に `--stills` で 2.5 秒おきの一覧を作り、自分の目で見て直してから、mp4 を書き出す。書き出したら ffprobe で長さとコーデックを確かめる。確かめること: 字幕と出典の帯と札が重ならない、札の位置が場面で動かない、地図の場面が 3 つ続かない、線が名前を呼ぶ前に出ていない、画面の外に札が切れていない。
- 報告: mp4 と stills.jpg のパス、長さ、場面の一覧 (秒と型: 地図、写真、チャート、カード、動く図)、台本から変えた所とその理由、使った素材と出典、まだの所。
