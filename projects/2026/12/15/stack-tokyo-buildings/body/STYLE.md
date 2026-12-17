# 本編の章の決めごと (章を作るサブエージェント向け)

本編は 9 章。1 章を 1 つのフォルダ `body/chNN/` で作り、章ごとに作り直せるようにする。章どうしは import しない。共有するのは `body/common.py` (読むだけ、書き換えない) と、この決めごと。結び (10 章) は持ち主の指示で保留なので作らない。

## 入力 (読むだけ、書き換えない)

- 台本: `../script.md` の自分の章。語り、画、数字と出典が書いてある。画の案は案なので、良くなるなら変えてよい (変えたら報告に書く)。数字は変えない。
- 語りの音声: `out/chNN/voice.wav` と `out/chNN/lines.json`。`common.Chapter(n)` が読む: `ch.lines[i]["start"]`、`ch.at(i, "カナ")` で i 行目のアクセント句の頭の時刻 (カナは VOICEVOX の書き方、`ch.phrases[i]` で一覧)。頭に 0.5 秒、終わりに 1.0 秒の無音がある。語りは確定済み。VOICEVOX を呼ばない。
- 共有の部品 `body/common.py`: 色、字幕 `subtitles()`、出典の帯 `credit_bar()` と `credits()`、塔の場面 `tower_scene(height_m, colour=...)` と左上の札 `tower_hud()`、塔だけを描く `draw_tower()`、用途の色 `use_colour`、空 `sky()`、地球 `earth()` と月 `moon()` と `sphere()`、点線 `dotted()` `dashed_h()`、写真 `photo(ref)` と `photo_frame()`、いらすとや `irasutoya(name, height)` と `bob()`、カード `card()`、書き出し `render(frame, ch, out)`、一覧 `contact_sheet()`。冒頭 (`../opening/compose.py`) と同じ絵になる。
- 塔のデータ: `common.tower_data()` (h、w、u、top。冒頭と同じ並び順)。`common.stacked_at(m)` は高さ m に届く棟数。
- 上から見た 23 区の点の地図、街並み: `../thumbnails/thumbs.py` の `load()`、本編用 `building_views.py` の `dots()`、`city()` (冒頭と同じ絵)。区のコードは CSV の `city_code` 列 (共有キャッシュ `<repo>/tmp/.cache/plateau-heights/2025/<区のコード>.csv`、列 gml_id, city_code, height_m, storeys_above, usage, roof_area_m2, lon, lat)。
- 数字: `../trial/stack_summary_2025.json`、`../trial/height_hist_2025.json`、`../trial/tower_seed1_milestones.json`、`../research/findings.md`。台本の数字と違ったら、台本ではなく報告に書く。
- 写真: `../photos.md` の ref。`common.photo(ref)` で開く。CC BY の写真は出典の帯に「写真: 作者 / Wikimedia Commons (ライセンス)」、切り抜いたら「切り抜き」と添える。
- イラスト: いらすとや (https://www.irasutoya.com/)。1 作品 20 点まで。取った PNG は `<repo>/tmp/.cache/irasutoya/` に置き、使った絵のページの URL を報告に書く。

## 出力

- 書き出すスクリプト: `body/chNN/render.py`。引数なしで `body/chNN/candidates/chNN.mp4` を書く (`common.render`)。`--stills 2` で `body/chNN/out/stills.jpg` (`common.contact_sheet`)。
- 動画: 1920x1080、30 fps、H.264 と MP3。長さは voice.wav と同じ (common.render がそうする)。
- 自分のフォルダの外のファイルを作らない、書き換えない (tmp/.cache への素材の保存は例外)。git の commit をしない。

## 画面の決めごと

- 色は 1 色 1 意味 (common.py の定数を使う、16 進を直に書かない): 珊瑚色 CORAL は建物と塔。水色 SPACE は宇宙の入口、衛星の軌道、宇宙の距離の点線。白は比べる物 (東京タワー、物差し) と文字。灰 GREY はチャートのほかの棒。赤 RED は 4 章と 5 章の「31 m の壁」の線だけ。2 章の用途の色 (USE_COLOURS) は 2 章だけで、凡例を先に出す。
- 字幕と出典の帯: フレームの最後に `subtitles(d, t, ch)` と `credit_bar(d, credits(...))` を描く。出典の帯は常に最下部 (y 1050〜1080)。字幕は帯の上。場面で使っている素材の出典を帯に書く (建物の場面は `CREDIT_BUILDINGS`、地球と月は `CREDIT_EARTH`)。
- 塔の場面は冒頭と同じ見た目: 夜の空、宇宙の入口の水色の点線、地面は y=900、塔の中心は x=840、左上の札 (`tower_hud`)。冒頭から続く 1 章では、左上の札を冒頭と同じ位置に出し続ける。
- 場面の型を散らす: 塔、地球と宇宙、チャート、数字のカード、画面いっぱいの写真、いらすとや。塔と宇宙の場面 (地図も同じ扱い) は続けて 2 つまで。
- 写真は画面いっぱいに大きく、ゆっくり寄る (`photo_frame`)。縦長はぼかした同じ写真を左右に敷く (photo_frame がする)。写真を小さく並べるのは、並べる意味があるときだけ。
- 動きには意味を: 弾ませる、ポップさせるのは見てほしいものだけ。出し続ける札は場面が変わっても動かさない。説明しない札を置かない。いらすとやは `bob()` でゆっくり揺らしてよい。
- 画面に章の番号、章の題、「山場」「まとめ」などの役割の言葉を出さない。小さな注釈を並べない。
- 主語を省かない (画面の字も)。
- チャートの軸は 0 から。棒の差は札で見せる。話している棒だけ強める (珊瑚色)、ほかは灰。
- 答えを先に見せない: 台本が「どの区でしょうか」と問う間は、答えの棒や札を伏せる。月は 9 章まで出さない (1 章の最後の「最後にお見せします」で月を見せない)。
- 文字は大きく: 本文 40 px 以上、札の大きな数は 80〜120 px。フォントは common.font。
- 描くときは `ImageDraw.Draw(im, "RGBA")` で作る。RGBA の画像に `ImageDraw.Draw(im)` で半透明の色を書くと、混ざらずに透明度ごと置き換わり、文字や札のフェードが効かない。
- 場面の境: 1 章の終わりと 2 章の頭は塔、7 章の終わりと 8 章の頭の 2 場面は地球と宇宙。隣の章との境で、塔と宇宙と地図の場面が 3 つ続かないようにする。

## 進め方

- 実データを読む実行は、必ず `systemd-run --user --scope -q -p MemoryMax=4G -p MemorySwapMax=0 -p CPUQuota=300% -- python3 render.py` のように上限を掛ける。
- 1 フレームの描き方が重いとき (塔の何十万棟を毎フレーム描くなど) は、止まった部分を一度だけ描いて使い回す。1 章の書き出しは 10 分以内を目安にする。
- 書き出したら自分で確かめる: `--stills 2` の一覧を Read で見る。ffprobe で長さとコーデック。字幕と出典の帯が重ならないこと、文字が画面からはみ出さないこと、札の位置が場面で動かないこと、塔と宇宙の場面が 3 つ続かないこと。
- 報告: mp4 のパス、長さ、場面の一覧 (秒と型)、台本から変えた所とその理由、使った素材と出典、まだの所。
