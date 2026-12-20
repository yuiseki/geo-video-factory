# christmas-timezone
- 段階: Production (通し v0.2 を MacBook で書き出した。章番号なし、字は 28 px 以上、クリスマスの装い。お嬢様の視聴確認の前)
- 判断: Go
- 理由: 暦を丸一日進めた島が世界の25日を延ばしたのは15分。旧首位の夏時間まで掘れる。冒頭43秒（1080p 30fps、VOICEVOX 四国めたん標準速度）に続く本編台本 `script.md`（全 7 章、語り 116 行・5,070 字、11 分超構成）およびリテイク容易な章分割パイプライン `body/{common.py,narration.py,split_chapters.py,join.sh,build_all.sh,ch01..ch07/render.py}` を作成し、全 7 章 21 枚の仮キーフレーム目視検品とレイアウト修正・配色監査（0 findings）を完了した。
- 確かめた成果物: idea.md、../backlog.md、research/{findings.md,calendar_span.py,test_calendar_span.py,result.txt}、opening/{narration.py,compose.py,opening.md,credits.txt,candidates/opening.mp4}、script.md、body/{.gitignore,common.py,narration.py,split_chapters.py,join.sh,build_all.sh,ch01..ch07/render.py}
- 未解決の課題: 通し v0.2 はお嬢様が未確認。冒頭 43 秒 (opening/compose.py) は組み直しておらず小さい字が残る。第 3 章は白と銀だけで地味、左下が空く場面がある。第 4、5、7 章の最初の数秒は左側が空く。Packaging (`titles.md` 6 案以上、`thumbs.md`、サムネイル 6 案) は未着手。概要欄と出典の一覧が無い。
- 次の役割と作業: お嬢様が `projects/_release/2026-12/2026-12-25-christmas-timezone/video.mp4` を通しで見る。指摘を受けて映像制作者が章ごとに作り込む。書き出しは MacBook の `.venv/bin/python` で行う (homebrew の python3 には PIL が無く、`body/build_all.sh` はそのままでは動かない)。

## 履歴
- 2026-12-18 Ideation Go 日本の夕食を起点に世界の25日を追う問いを選んだ。
- 2026-12-18 Selection Go 三日付だけを売りにする案は棄却。暦の変更で世界のクリスマスが何分延びたかを軸に採択。
- 2026-12-18 Exploration Go 1994年48時間45分、1995年と2026年49時間。代表地点表2種類と境界時刻を検証し、5章の材料を確認。
- 2026-12-19 Prototyping Go 冒頭 43.00 秒プロトタイプ v0.1（1080p 30fps, VOICEVOX 四国めたん標準速度, ナレーションのみ -14 LUFS, 配色監査 0 findings, 全 5 カット目視検品済み）を作成。
- 2026-12-19 Production Go `projects/_ideas/christmas-timezone` から `projects/2026/12/18/christmas-timezone` へ `git mv` で卒業。本編台本 `script.md`（全 7 章、語り 116 行・5,070 字）を作成し、`yomiyasu`・`nihongo`・`natural-japanese` で推敲・検証済み。
- 2026-12-19 Production Go リテイク容易な章分割パイプライン `body/{common.py,narration.py,split_chapters.py,join.sh,build_all.sh,ch01..ch07/render.py}` を作成。全 7 章の仮キーフレーム 21 枚を目視検品し、4 か所（ch02 ガント軸、ch03/ch05 地図余白・数直線ラベル、ch07 チャタム緯度）を修正。配色監査 0 findings 通過。

## 編集判断

- 先行調査（12月18日）。docs/research/video-references/channels/*/videos_20261215.json の36一覧・1,390件で「日付変更線|クリスマス|49時間|４９時間|3つの日付|三つの日付」は題に0件。YouTube を yt-dlp で「クリスマス 地球 何時間 時差」「世界 一日 49時間 日付変更線」「地球 3つの日付 同時」「クリスマス 15分 キリバス チャタム諸島 1995」各上位最大12件まで検索。[三日付の先行](https://www.youtube.com/watch?v=-13LdWG9Uj8) は約31万再生。三日付は途中の観察に留める。クリスマスの新旧比較と一致する題はこの範囲で未発見。
- 自局は12〜14日の ab-result.md が空で成績からの推定は保留。../ordinariness/2026-12-15-christmas.md の発想調査も視聴実績とは区別。23日の国内の雪、24日の日本の配送経路、26日の地名集計と続けて見ても、世界の時計を巻き戻す遊びが間に入る。福岡回は季節を選ばない。25日の枠は変更していない。
- 全国の夕食時に「この瞬間もまだイブの家がある」と話せる。地球の輪郭に日付が三つ並ぶ形を置ける。地図上の島は小さいため拡大が必要。時計を同期し同じ海で新旧の先頭が入れ替わる瞬間は動画向き。地図と時刻計算で試せ、全世界の境界を精密に描く費用は不要。
- 24時間ずらすと世界でも一日延びるのか。旧首位との僅差を夕食の支度の長さに置き換えられたら強い。暦の算数、国の事情、夏時間で予想を二度崩せるかを通過条件にした。
- 2026-12-20 Production 通し v0.1: MacBook (M4 Max) で本編の語り 116 行を VOICEVOX 0.26.2 の四国めたん ノーマルで合成し、全行のカナを読んだ。ひらがなへの読み替えが句の区切りを壊していた (「島は」がハ、「協定世界時プラス」が語の途中で切れる) ので、島の名と協定世界時、標準時は読み替えをやめて VOICEVOX に漢字のまま読ませ、「時間帯」(オビ)、「海の上」(ウワ)、「日本が」(ニッポン) を直した (0 fail)。7 章を 4 並列で書き出し、冒頭と結合した通しは 16 分 6 秒 (965.77 秒、1920x1080 30 fps、H.264 と MP3、-14.5 LUFS、True Peak -2.0 dBFS)。母艦の公開枠 `projects/_release/2026-12/2026-12-25-christmas-timezone/video.mp4` に置いた。
- 2026-12-20 Production 通し v0.2: お嬢様が v0.1 を見て「章番号を消してクリスマスの装飾がつけば良さそう」「小さい字がやたらと多いのはなんとかしたい」。見出しから章番号の札と英語の副題を外して題を 50 px にし、字幕は 40 px 固定で長い行を 2 行に折り返し、出典の帯を 20 px にした (`body/common.py`)。上端の電飾と角の柊を 20 秒のループで通し全体に重ねた (`body/decor.py`、`body/join.sh`。赤は 25 日、青は 24 日、緑は 26 日の意味なので、電飾は白、銀、淡いピンクだけ)。7 章の画面は、字を 28 px 以上、同時に出す札を 2〜3 個までにして、語りに合わせて札を入れ替える作りに組み直した (章の担当はサブエージェント 2 本、取りまとめ役が各章の静止画を確かめた)。赤、青、緑は日付だけに使う。第 1 章の時計は 19:00 で止めて「夜7時59分まで」の行で進める形に変わった。日付変更線の南側を、チャタム諸島が線の西側に来る形に直した (共通部品と冒頭)。通しは 16 分 6 秒 (965.77 秒、-14.5 LUFS)、公開枠の video.mp4 を差し替えた。母艦での試し描きは `/usr/bin/python3` と `logs/christmas-timezone/still.py` (anaconda の python3 は tzdata が古く落ちることがある)。
