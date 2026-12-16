# 本編の章の決めごと (章を作るサブエージェント向け)

本編は 9 章。1 章を 1 つのフォルダ `body/chNN/` で作り、章ごとに作り直せるようにする。章どうしは import しない。共有するのは `body/common.py` (読むだけ、書き換えない) と、この決めごと。santa-delivers-japan の body/ と同じ仕組み。

## 入力 (読むだけ、書き換えない)

- 台本: `../script.md` の自分の章と、冒頭の「全体の決めごと」。語り、画、数字と出典が書いてある。画の案は案なので、良くなるなら変えてよい (変えたら報告に書く)。語りと数字は変えない。
- 冒頭: `../opening/opening.md` (狙いと割り付け)、`../opening/compose.py` (見た目の元)、`../opening/candidates/opening.mp4`。本編の見た目は冒頭に合わせる。1 章は冒頭の最後 (「直径 44 km の空白は、どこ？」) から続く。
- 語りの音声: `out/chNN/voice.wav` と `out/chNN/lines.json`。`common.Chapter(n)` が読む: `ch.lines[i]["start"]`、`ch.end(i)`、`ch.at(i, "カナ")` で i 行目のアクセント句の頭の時刻 (カナは VOICEVOX の書き方。一覧は `ch.phrases[i]`、全行は `out/kana_all.txt`)。頭に 0.5 秒、終わりに 1.0 秒の無音がある。語りは四国めたん (ノーマル) で確定済み。VOICEVOX を呼ばない。
- 共有の部品 `body/common.py`:
  - 色: `SEA` (海)、`EMPTY` (誰も住んでいない陸、白)、`LIVED` (人が住む 1 km マス、赤茶)、`RED` (誰も住んでいない円の線だけ)、`YELLOW` (今指している物: 円が触れたマス、「0人」、シリーズの札)、`HILITE` (チャートで話している棒)、`GREY` (ほかの棒)、`WHITE`、`PALE`、`DARK`。
  - データ: `data("rank")` (全国、島ごと、47 都道府県の円。`prefectures_land["13"][0]` が東京都の 1 位。半径は `r_land_1km`)、`data("lowland")` (平野の円)、`data("contents")` (円の中の地名)、`data("farthest_islets")` (人から最も遠い陸)、`data("past_years")` (2005〜2020 年)、`data("road")` (静内中札内線の線と切れ目の両端)。`diameter(r)` は語りと同じ直径の言い方 ("44")。
  - 人の住むマスの地図 (冒頭と同じ見た目): `m = CellMap()`、`m.view(lon, lat, ppd)` で RGBA の 1 枚 (ppd は緯度 1 度あたりの px)。`CellMap.px(view, lon, lat)`、`CellMap.circle(d, view, lon, lat, r_km, label="直径 44 km")` で赤い円。`lerp_view(a, b, u)` で寄り引き。決まった構図 `JAPAN`、`HOKKAIDO`、`KANTO`。地図の範囲は北緯 30〜45.6 度、東経 128.4〜146.2 度 (沖ノ鳥島と硫黄島は外。7 章は `mesh_sw()` の全国の有人マスで自前の地図を描く)。`legend(d)` は冒頭の凡例。`pref_outline(27)` は都道府県の境界 (N03)。
  - 空中写真と標高の 3D (冒頭のレンダラー、重い): `aerial(chdir, name, duration, frm=cam(...), to=cam(...), overlays=[...])` で書き出し (同じショットなら書き出し済みを使う)、`aerial_frame(frames, t0, t)` で 1 枚 (レンダラーの出典の帯を切り落とす)。円は `circle_coords(lon, lat, r_km)` を `{"type": "line", "coords": ..., "color": "#ff2b2b", "width": 14}` で。線の `draw` は秒でなくカットの割合 (0〜1) で、-0.005 から始める。カメラの見本は `../opening/make_shots.py`。冒頭のカットの使い回しは `opening_cut("hidaka" | "jukai" | "alps" | "tokuyama")`。レンダラーは章どうしで順番待ちをする (ロックファイル)。寄りの場面だけに使う。
  - 冒頭の家具: `tag(d)` はシリーズの札「地理異変探索室」(2 章と 9 章だけ)。`zero_people(d)` は「この円の中、住人 0人」。`card(d, x, y, 題, 小さな行)` は冒頭のカード。
  - 字幕 `subtitles(d, t, ch)`、出典の帯 `credit_bar(d, credits(...))` と `CREDIT_*`、写真 `photo(ref)` と `photo_frame()`、いらすとや `irasutoya(name, height)` と `bob()`、文字 `text()`、`font()`、`ease()`、`ramp()`、`pop()`、`fade()`、`blend()`、新しいフレーム `canvas()`、書き出し `render(frame, ch, out)`、一覧 `contact_sheet()`。
- 数字: `../research/findings.md`、`../research/trivia.md` (雑学の出典と照合の印)、`../trial/out/*.json`。台本の数字と違ったら、台本ではなく報告に書く。
- 写真: Wikimedia Commons の CC0、パブリックドメイン、CC BY だけ。SA と NC は絶対に使わない。取り方と置き場は `.agents/skills/geo-video-materials/` (共有の置き場 `packages/pipeline/photos/photo_store.py`)。使った写真は自分の章のフォルダの `photos.md` に、ref、見えるもの、ライセンス、作者、URL を書く。CC BY の写真は出典の帯に「写真: 作者 / Wikimedia Commons (ライセンス)」。1 章で写真は 4 枚まで、1 カットに 2〜3 枚の候補から選ぶ。写真は中身を目で確かめる (Read で見る)。良い写真が無ければ写真なしでよい (地図とカードで描く)。
- イラスト: いらすとや (https://www.irasutoya.com/)。検索結果の画像 URL の `/s72-c/` を `/s600/` にすると大きな版。取った PNG は `<repo>/tmp/.cache/irasutoya/` に置き、使った絵の名前を `photos.md` に書く。動画 1 本で 20 点までなので、1 章で 2 点まで。

## 出力

- 書き出すスクリプト: `body/chNN/render.py` (雛形がある)。引数なしで `body/chNN/candidates/chNN.mp4` を書く (`common.render`)。`--stills 2` で `body/chNN/out/stills.jpg` (`common.contact_sheet`)。
- 動画: 1920x1080、30 fps、H.264 と MP3。長さは voice.wav と同じ (common.render がそうする)。
- 自分のフォルダの外のファイルを作らない、書き換えない (tmp/.cache への素材の保存は例外)。git の commit をしない。新しい .md を Write で作れないときは、雛形の `photos.md` を Edit で書く。

## 画面の決めごと

- 色は 1 色 1 意味 (common.py の定数を使う、16 進を直に書かない。レンダラーの線だけは "#ff2b2b"): 赤茶 `LIVED` は人が住むマスだけ、白 `EMPTY` は誰も住んでいない陸だけ、赤 `RED` は誰も住んでいない円の線だけ。道や川など新しい意味の線は赤を使わず、凡例を先に出す。チャートで話している棒は水色 `HILITE`、ほかは灰 `GREY`。
- 数は直径で言い、直径で書く (「直径 44 km」)。半径を画面に出さない。
- 場面の切り替え (クロスフェード) では、字幕と出典の帯を描いていない画どうしを重ね、重ねた後に 1 回だけ字幕と帯を描く。字幕のある画どうしを重ねると、字幕が 2 枚重なって読めなくなる (2 章で実際に起きた)。
- 使い回す背景 (キャッシュした地図など) には直に描かない。必ず `.copy()` してから描く。直に描くと、前のフレームの字幕や札が焼き付いて重なる (2 章で実際に起きた)。
- 字幕と出典の帯: フレームの最後に `subtitles(d, t, ch)` と `credit_bar(d, credits(...))` を描く。出典の帯は常に最下部 (y 1050〜1080)。字幕は帯の上 (y 900〜1015 を空けておく)。場面で使っている素材の出典を帯に書く (人のマスは `CREDIT_CENSUS`、陸は `CREDIT_LAND`、空中写真は `CREDIT_MAP`、道と地名は `CREDIT_OSM`、境界は `CREDIT_N03`、いらすとやは `CREDIT_IRASUTOYA`)。
- 場面の型を散らす: 人の住むマスの地図、空中写真の 3D、チャート、数字のカード、画面いっぱいの写真、いらすとや。地図の場面を 3 つ続けない。
- 写真は画面いっぱいに大きく、ゆっくり寄る (`photo_frame`)。写真を小さく並べるのは、並べる意味があるときだけ。
- 動きには意味を: 弾ませる (`pop`)、光らせるのは見てほしいものだけ。出し続ける札はカットで動かさない。説明しない札を置かない。
- 画面に章の番号、章の題、「山場」「まとめ」などの役割の言葉を出さない。小さな注釈を並べない。
- 主語を省かない (画面の字も)。「？」があれば「なぜ」は要らない。
- 「異変」という言葉は、現象と数字にだけ使う。町、集落の跡、島、住む人、福島の区域に向けない。
- チャートの軸は 0 から。棒の差は札で見せる。
- 地名を画面に出すときは、語りがその地名を言う瞬間に出す。
- 文字は大きく: 本文 40 px 以上、札の大きな数は 80〜120 px。フォントは common.font。
- 半透明の描き方: RGBA の画像に `ImageDraw.Draw(im, "RGBA")` で半透明の色を描くと、下の画と混ざらずに色が透明度ごと置き換わる。混ぜるのは次のどちらか。(a) 背景を `im = im.convert("RGB")` にしてから `ImageDraw.Draw(im, "RGBA")` で描く。(b) 透明な層 `Image.new("RGBA", (W, H), (0, 0, 0, 0))` に描いて `im.alpha_composite(層)` で重ねる。

## 進め方

- 実データを読む実行は、必ず `systemd-run --user --scope -q -p MemoryMax=3G -p MemorySwapMax=0 -p CPUQuota=200% -- uv run --no-project -q --with numpy --with pillow python render.py < /dev/null` のように上限を掛ける (ほかの章も同時に書き出している)。レンダラーを使う章は MemoryMax=6G。duckdb が要るときは `--with 'duckdb>=1.5.5'`。
- 裏で流した処理の終わりを `pgrep -f` で待たない。前景で流すか、PID を `tail --pid` で待つ。
- 止まった部分 (背景、地図) は一度だけ描いて使い回す (`CellMap.view` は 1 枚 1 秒ほどかかる。同じ構図ならキャッシュする)。1 章の書き出しは 15 分以内を目安にする。
- 書き出したら自分で確かめる: `--stills 2` の一覧を Read で見る。ffprobe で長さとコーデック。字幕と出典の帯が重ならないこと、文字が画面からはみ出さないこと、札の位置が場面で動かないこと、語りと画が合っていること (語りが「日高山脈」と言う所で札が出る、など)。
- 報告: mp4 のパス、長さ、場面の一覧 (秒と型)、台本から変えた所とその理由、使った素材と出典、まだの所。
