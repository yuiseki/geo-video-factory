# 本編の章の決めごと (章を作るサブエージェント向け)

本編は 10 章。1 章を 1 つのフォルダ `body/chNN/` で作り、章ごとに作り直せるようにする。章どうしは import しない。共有するのは `body/common.py` (読むだけ、書き換えない) と、この決めごと。前編 stack-tokyo-buildings の body/ と同じ仕組み。

## 入力 (読むだけ、書き換えない)

- 台本: `../script.md` の自分の章と、冒頭の「全体の決めごと」。語り、画、数字と出典が書いてある。画の案は案なので、良くなるなら変えてよい (変えたら報告に書く)。数字は変えない。
- 語りの音声: `out/chNN/voice.wav` と `out/chNN/lines.json`。`common.Chapter(n)` が読む: `ch.lines[i]["start"]`、`ch.end(i)`、`ch.at(i, "カナ")` で i 行目のアクセント句の頭の時刻 (カナは VOICEVOX の書き方。一覧は `ch.phrases[i]`、全行は `out/kana_all.txt`)。頭に 0.5 秒、終わりに 1.0 秒の無音がある。語りは四国めたん (ノーマル) で確定済み。VOICEVOX を呼ばない。
- 共有の部品 `body/common.py`:
  - 色と数: `ROAD` (4 種類の道の色)、`KINDS`、`AMBER`、`SPACE`、`YELLOW`、`GREY`、`KM`、`CUM_KM`、`TOTAL_KM`、`TOWER_KM`、`LAP_KM`。
  - 地球と月 (冒頭の最後と同じ構図と縮尺): `space_scene()` が背景、`space_labels(d)`、`road_line(d, [(色, km), ...], upto_km=...)` が地球から伸びる道の線 (月で折り返し、地球で折り返し、折り返すごとに 18 px 下へ。先端の座標を返す)、`km_to_xy(km)`、`tower_line(d)` (前編の塔)、`dots_to_moon(d, from_x)`。
  - 大きな地球: `big_earth()` が (画像, project(lon, lat) -> (x, y, 見えるか)) を返す。地球を何周するかの線に使う。
  - 日本の地図 (平面、軽い): `japan_map({"expressway": 1, "national": 0.5, ...})`、`lonlat_xy(lon, lat)`。冒頭の地図と同じ色と暗さ。
  - 日本の地図 (冒頭のレンダラー、3D の地球儀、重い): `map_assets(chdir)`、`render_map(shot_json, chdir)`。1,400 フレームで 11 分かかる。平面の地図で足りるときは使わない。
  - 左上の 4 種類の道の札: `kinds_panel(d, {kind: km}, highlight=kind)`。値の無い種類は灰色の「？」。
  - 字幕 `subtitles(d, t, ch)`、出典の帯 `credit_bar(d, credits(...))` と `CREDIT_*`、写真 `photo(ref)` と `photo_frame()`、いらすとや `irasutoya(name, height)` と `bob()`、カード `card()`、文字 `text()`、`font()`、`ease()`、`ramp()`、`kms()`、新しいフレーム `canvas()`、書き出し `render(frame, ch, out)`、一覧 `contact_sheet()`。
- 数字: `../research/findings.md`、`../trial/road_breakdown_mlit2025.json` (幅、路面、橋、トンネル、都道府県)、`../trial/paved_by_year_mlit2025.csv` (年ごとの道と舗装)、`../trial/road_lengths_osm_260831.csv` (OSM)。台本の数字と違ったら、台本ではなく報告に書く。
- 写真: Wikimedia Commons の CC0、パブリックドメイン、CC BY だけ。SA と NC は絶対に使わない。取り方と置き場は `.agents/skills/geo-video-materials/` (共有の置き場 `packages/pipeline/photos/photo_store.py`、`photo_store.put(row, data)`)。使った写真は自分の章のフォルダの `photos.md` に、ref、見えるもの、ライセンス、作者、URL を書く。CC BY の写真は出典の帯に「写真: 作者 / Wikimedia Commons (ライセンス)」。1 章で写真は 6 枚まで、1 カットに 2〜3 枚の候補から選ぶ。
- イラスト: いらすとや (https://www.irasutoya.com/)。取った PNG は `<repo>/tmp/.cache/irasutoya/` に置き、使った絵のページの URL を報告に書く。

## 出力

- 書き出すスクリプト: `body/chNN/render.py`。引数なしで `body/chNN/candidates/chNN.mp4` を書く (`common.render`)。`--stills 2` で `body/chNN/out/stills.jpg` (`common.contact_sheet`)。
- 動画: 1920x1080、30 fps、H.264 と MP3。長さは voice.wav と同じ (common.render がそうする)。
- 自分のフォルダの外のファイルを作らない、書き換えない (tmp/.cache への素材の保存は例外)。git の commit をしない。

## 画面の決めごと

- 色は 1 色 1 意味 (common.py の定数を使う、16 進を直に書かない): 高速道路は橙、国道は青、都道府県道は緑、市町村道は白 (`ROAD`)。前編の建物の塔は琥珀色 `AMBER`。宇宙の点線と地球と月の名前は `SPACE`。チャートで話している棒は黄 `YELLOW`、ほかは灰 `GREY`。道の色の 4 色を、道の種類以外の意味に使わない。 紫 `OSM_PURPLE` は地図に描かれた道 (OSM の歩道、登山道、林道) だけ、桃色 `PREF_PINK` は都道府県の道の長さの塗りだけ。黄 `YELLOW` は「いま話している物」(チャートの棒、話している線や輪) に広げる。新しい意味の色が要るときは、凡例を先に出す。
- 月までの距離を、数で書かない、言わない (持ち主)。「384,400 km」「38 万 km」も「月までの何 %」も出さない。地球と月の画で、線の届いた所を見せる。
- 字幕と出典の帯: フレームの最後に `subtitles(d, t, ch)` と `credit_bar(d, credits(...))` を描く。出典の帯は常に最下部 (y 1050〜1080)。字幕は帯の上。場面で使っている素材の出典を帯に書く (道の長さは `CREDIT_ROADS`、地球と月は `CREDIT_EARTH`、前編の塔が見えるときは `CREDIT_TOWER`、OSM の線の地図は `CREDIT_OSM`)。
- 地球と月の場面は冒頭の最後と同じ見た目 (`space_scene()`)。左上の 4 種類の道の札は冒頭の最後と同じ位置 (`kinds_panel`)。1〜3 章では、札を出し続け、場面が変わっても動かさない。
- 場面の型を散らす: 地球と月、大きな地球、日本の地図、チャート、数字のカード、画面いっぱいの写真、いらすとや。地球と月の場面と地図の場面は、続けて 3 つにしない。
- 写真は画面いっぱいに大きく、ゆっくり寄る (`photo_frame`)。写真を小さく並べるのは、並べる意味があるときだけ。
- 動きには意味を: 弾ませる、光らせるのは見てほしいものだけ。出し続ける札はカットで動かさない。説明しない札を置かない。いらすとやは `bob()` でゆっくり揺らしてよい。
- 画面に章の番号、章の題、「山場」「まとめ」などの役割の言葉を出さない。小さな注釈を並べない。
- 主語を省かない (画面の字も)。「？」があれば「なぜ」は要らない。
- チャートの軸は 0 から。棒の差は札で見せる。
- 答えを先に見せない: 台本が「どこでしょうか」と問う間は、答えの棒や札を伏せる。
- 文字は大きく: 本文 40 px 以上、札の大きな数は 80〜120 px。フォントは common.font。
- 描くときは `ImageDraw.Draw(im, "RGBA")` で作る。RGBA の画像に `ImageDraw.Draw(im)` で半透明の色を書くと、混ざらずに透明度ごと置き換わり、フェードが効かない。

## 進め方

- 実データを読む実行は、必ず `systemd-run --user --scope -q -p MemoryMax=3G -p MemorySwapMax=0 -p CPUQuota=200% -- uv run --no-project -q --with numpy --with pillow python render.py` のように上限を掛ける (ほかの章も同時に書き出している)。
- 止まった部分 (背景、地図、地球) は一度だけ描いて使い回す。1 章の書き出しは 10 分以内を目安にする。
- 書き出したら自分で確かめる: `--stills 2` の一覧を Read で見る。ffprobe で長さとコーデック。字幕と出典の帯が重ならないこと、文字が画面からはみ出さないこと、札の位置が場面で動かないこと、語りと画が合っていること (語りが「剥がして」と言う所で剥がれる、など)。
- 報告: mp4 のパス、長さ、場面の一覧 (秒と型)、台本から変えた所とその理由、使った素材と出典、まだの所。
