# 本編の章の決めごと (章を作るサブエージェント向け)

本編は 9 章。1 章を 1 つのフォルダ `body/chNN/` で作り、章ごとに作り直せるようにする。章どうしは import しない。共有するのは `body/common.py` (読むだけ、書き換えない) と、この決めごと。roads-to-the-moon の body/ と同じ仕組み。

## 入力 (読むだけ、書き換えない)

- 台本: `../script.md` の自分の章と、冒頭の「全体の決めごと」。語り、画、数字と出典が書いてある。画の案は案なので、良くなるなら変えてよい (変えたら報告に書く)。語りと数字は変えない。
- 冒頭: `../opening.md` (狙いと割り付け) と `../opening/candidates/opening.mp4`。本編の見た目は冒頭に合わせる。1 章は冒頭の最後 (3 つの謎の札、その下の沖縄本島と大東島の地図) から続く。
- 語りの音声: `out/chNN/voice.wav` と `out/chNN/lines.json`。`common.Chapter(n)` が読む: `ch.lines[i]["start"]`、`ch.end(i)`、`ch.at(i, "カナ")` で i 行目のアクセント句の頭の時刻 (カナは VOICEVOX の書き方。一覧は `ch.phrases[i]`、全行は `out/kana_all.txt`)。頭に 0.5 秒、終わりに 1.0 秒の無音がある。語りは四国めたん (ノーマル) で確定済み。VOICEVOX を呼ばない。
- 共有の部品 `body/common.py`:
  - 色と数: `YELLOW` (子どものいるマス)、`RED` (サンタの道)、`HILITE` (いま話している棒や物)、`GREY`、`WHITE`、`PALE`、`DARK`。`SQUARES`、`CHILDREN`、`ROAD_KM`、`LAP_KM`、`MOON_KM`、`NIGHT_H`、`SPEED_KMH`。
  - データ: `data("legs")` (区間の長さの区分、いちばん長い区間)、`data("places")` (地名ごとの道の順番、km、時刻)、`data("pref_route")` (都道府県ごとのマス、子ども、出入りの回数、時刻)、`data("route_pref")` (マスごとの都道府県)、`data("top_cells")` (子どもの多いマス)。作り直しは `body/prep_data.py`。
  - サンタの道: `route()` が (経度, 緯度, 子ども, 道の上の km) の numpy 配列 (道の順)。`order_at_km(km)`。
  - 平面の地図 (軽い、たいていの地図はこれで足りる): `FlatMap(lon_c, lat_c, km_across)`。`.base()` は夜の Blue Marble (冒頭の暗さ)、`.children()` は子どものいるマスの黄色の光 (寄ると 1 マスずつの四角になる)、`.road(d, upto=i, start=j, width=)` はサンタの道 (赤)、`.xy(lon, lat)`。`japan()` は日本全体 (与那国島から北海道、小笠原まで入る)。`pref_outline(13)` は都道府県の境界 (N03)。平面の地図の背景は 40 km より寄ると粗い。空中写真が要る寄りは冒頭のレンダラーを使う。
  - 冒頭の家具: `mysteries(d, answers={1: "…"}, highlight=k)` は冒頭の最後と同じ 3 つの謎の札 (位置と見た目も同じ)。`road_counter(d, km)` は冒頭の左上の「サンタの道 … km」。`legend(d)` は冒頭の右上の凡例。`santa(width)` はいらすとやのソリのサンタ (右向き)。
  - 地球: `big_earth()` が (画像, project(lon, lat) -> (x, y, 見えるか))。`earth_and_moon()` が地球と月を同じ縮尺で (画像, km_to_x)。
  - 冒頭のレンダラー (3D の地球儀と地理院の空中写真、重い): `map_assets(chdir)` で冒頭の層 (`assets/opening/children.png`、`squares.png`、`dim.png`。bbox は `../opening/shots/opening.json`) をつなぎ、`render_map(shot_json, chdir)` で書き出す。ショットの書き方は `../opening/make_opening_shot.py` を見本にする。レンダラーは章どうしで順番待ちをする (ロックファイル)。使うのは寄りの場面だけにする。
  - 字幕 `subtitles(d, t, ch)`、出典の帯 `credit_bar(d, credits(...))` と `CREDIT_*`、写真 `photo(ref)` と `photo_frame()`、いらすとや `irasutoya(name, height)` と `bob()`、カード `card()`、文字 `text()`、`font()`、`ease()`、`ramp()`、`pop()`、`fade()`、`kms()`、新しいフレーム `canvas()`、書き出し `render(frame, ch, out)`、一覧 `contact_sheet()`。
- 数字: `../research/findings.md`、`../research/trivia.md` (雑学の出典と照合の印)、`body/data/*.json`。台本の数字と違ったら、台本ではなく報告に書く。
- 写真: Wikimedia Commons の CC0、パブリックドメイン、CC BY だけ。SA と NC は絶対に使わない。取り方と置き場は `.agents/skills/geo-video-materials/` (共有の置き場 `packages/pipeline/photos/photo_store.py`)。使った写真は自分の章のフォルダの `photos.md` に、ref、見えるもの、ライセンス、作者、URL を書く。CC BY の写真は出典の帯に「写真: 作者 / Wikimedia Commons (ライセンス)」。1 章で写真は 6 枚まで、1 カットに 2〜3 枚の候補から選ぶ。写真は中身を目で確かめる (Read で見る)。
- イラスト: いらすとや (https://www.irasutoya.com/)。検索結果の画像 URL の `/s72-c/` を `/s600/` にすると大きな版。取った PNG は `<repo>/tmp/.cache/irasutoya/` に置き、使った絵の名前を `photos.md` に書く。動画 1 本で 20 点までなので、1 章で 3 点まで。

## 出力

- 書き出すスクリプト: `body/chNN/render.py` (雛形がある)。引数なしで `body/chNN/candidates/chNN.mp4` を書く (`common.render`)。`--stills 2` で `body/chNN/out/stills.jpg` (`common.contact_sheet`)。
- 動画: 1920x1080、30 fps、H.264 と MP3。長さは voice.wav と同じ (common.render がそうする)。
- 自分のフォルダの外のファイルを作らない、書き換えない (tmp/.cache への素材の保存は例外)。git の commit をしない。新しい .md を Write で作れないときは、雛形の `photos.md` を Edit で書く。

## 画面の決めごと

- 色は 1 色 1 意味 (common.py の定数を使う、16 進を直に書かない): 黄 `YELLOW` は子どものいるマスだけ、赤 `RED` はサンタの道 (と謎の札の番号) だけ。チャートで話している棒は水色 `HILITE`、ほかは灰 `GREY`。新しい意味の色が要るときは、凡例を先に出す。
- クリスマスの装い (持ち主、2026-12-18): 背景はモミの深緑の夜 (`DARK`、`canvas()` は左上に緑、右上にワイン色のほのかな光を入れた `night()`)、札の縁は霜の柊の緑 (120, 160, 146)。上端の電飾と柊は `decor.py` が通しの全体に重ね (join.sh)、章では描かない。上端 (y 0〜34) を空けておく。雪は降らせない。地図、チャート、図の中身は真面目に描き、データの色 (黄、赤、水色、灰) は季節で変えない。
- 字幕と出典の帯: フレームの最後に `subtitles(d, t, ch)` と `credit_bar(d, credits(...))` を描く。出典の帯は常に最下部 (y 1050〜1080)。字幕は帯の上 (y 900〜1010 を空けておく)。場面で使っている素材の出典を帯に書く (子どものマスは `CREDIT_CENSUS`、サンタの道は `CREDIT_ROUTE`、Blue Marble は `CREDIT_EARTH`、レンダラーの空中写真は `CREDIT_MAP`、境界は `CREDIT_N03`、いらすとやは `CREDIT_IRASUTOYA`)。
- 謎の札 (`mysteries`) は冒頭と同じ位置と見た目。謎を回収する章 (1、4、6) では、章の頭で問いの札を強め、答えを語りが言った瞬間に答えの枠を埋める (答えを先に見せない)。
- 場面の型を散らす: 日本の地図、寄りの空中写真、大きな地球、チャート、数字のカード、画面いっぱいの写真、いらすとや。地図の場面を 3 つ続けない。
- 写真は画面いっぱいに大きく、ゆっくり寄る (`photo_frame`)。写真を小さく並べるのは、並べる意味があるときだけ。
- 動きには意味を: 弾ませる (`pop`)、光らせるのは見てほしいものだけ。出し続ける札はカットで動かさない。説明しない札を置かない。いらすとやは `bob()` でゆっくり揺らしてよい。
- 画面に章の番号、章の題、「山場」「まとめ」などの役割の言葉を出さない。小さな注釈を並べない。
- 主語を省かない (画面の字も)。「？」があれば「なぜ」は要らない。
- チャートの軸は 0 から。棒の差は札で見せる。
- 地名を画面に出すときは、語りがその地名を言う瞬間に出す。
- 文字は大きく: 本文 40 px 以上、札の大きな数は 80〜120 px。フォントは common.font。
- 半透明の描き方: RGBA の画像に `ImageDraw.Draw(im, "RGBA")` で半透明の色を描くと、下の画と混ざらずに色が透明度ごと置き換わる (書き出しで RGB にすると不透明に見える)。混ぜるのは次のどちらか。(a) 背景を `im = im.convert("RGB")` にしてから `ImageDraw.Draw(im, "RGBA")` で描く (RGB の画像なら混ざる)。(b) 透明な層 `Image.new("RGBA", (W, H), (0, 0, 0, 0))` に描いて `im.alpha_composite(層)` で重ねる。`common.mysteries(veil=True)` や `card()` の半透明も同じ。

## 進め方

- 実データを読む実行は、必ず `systemd-run --user --scope -q -p MemoryMax=3G -p MemorySwapMax=0 -p CPUQuota=200% -- uv run --no-project -q --with numpy --with pillow python render.py` のように上限を掛ける (ほかの章も同時に書き出している)。レンダラーを使う章は MemoryMax=6G。
- 裏で流した処理の終わりを `pgrep -f` で待たない。前景で流すか、PID を `tail --pid` で待つ。
- 止まった部分 (背景、地図、地球) は一度だけ描いて使い回す。1 章の書き出しは 10 分以内を目安にする。
- 書き出したら自分で確かめる: `--stills 2` の一覧を Read で見る。ffprobe で長さとコーデック。字幕と出典の帯が重ならないこと、文字が画面からはみ出さないこと、札の位置が場面で動かないこと、語りと画が合っていること (語りが「母島」と言う所で母島の札が出る、など)。
- 報告: mp4 のパス、長さ、場面の一覧 (秒と型)、台本から変えた所とその理由、使った素材と出典、まだの所。
