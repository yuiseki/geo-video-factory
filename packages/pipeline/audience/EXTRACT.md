# BADM の観測から、分かったことを取り出す手順

たまった観測 (`tmp/.cache/badm/`) を読み、「何が分かったか」「次に何を変えるか」を書くための手順。観測を集める側の手順は [STUDIO_OBSERVER.md](STUDIO_OBSERVER.md)、式と仮定は [README.md](README.md) にある。

1 日 1 回、朝に行う。計算は 1 分ほどで終わる。

## 守ること

- 観測の記録 (`snapshots/`、`public/`、`videos.json`) は読むだけで、書き換えない。おかしい値を見つけたら報告する。
- Studio の数字と、この手順の出力を git に入れない。リポジトリは公開されている。
- `audience.decide` に `--write` を付けない。付けると長編の予定表が書き換わる。予定を変えるのは企画の担当だけ。
- 数字を手で計算し直したり、記憶で補ったりしない。報告の数字は、全部下の出力から写す。

## 1. 要素の付いていない動画に、要素を付ける

要素 (道すじ、新幹線、東京など) の無い動画は、結果が出ていても学習に入らない。手順 2 の `next.md` の「公開済みの動画に要素を付ける」に、動画の ID と題が出る。

- Shorts は `projects/_release/_shorts/features.tsv`、長編は `projects/_release/long-features.tsv` に、「ID、タブ、要素」で足す。長編は 3 列目に「公開」と書く。
- 公開の前に `企画/作品` の名前で足してある行があれば、要素は変えずに、名前だけを ID に替える。同じ動画を 2 行にしない。
- 要素は、題と中身だけで決める。**再生回数を見てから決めない、変えない。** 既にある要素だけを使い、新しく作らない。
- Shorts は `projects/_release/_shorts/themes.tsv` にも、ID、題材、題を足す。題材は、既にある名前から選ぶ。
- 足したら、手順 2 をもう 1 度流す。

## 2. 計算する

リポジトリの直下で、そのまま流す。

```sh
cd "$(git rev-parse --show-toplevel)"
D=$PWD/tmp/.cache/badm; REL=$PWD/projects/_release
O=$D/extract/$(TZ=Asia/Tokyo date +%Y%m%dT%H%M); mkdir -p "$O"
export OPENBLAS_NUM_THREADS=1
run() { systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% -- "$@" </dev/null; }

{ date -Iseconds; git rev-parse HEAD; ls "$D/snapshots" | tail -1; ls "$D/public" | tail -1; } > "$O/inputs.txt"
run python3 scripts/shorts_rank.py > "$O/ranks.txt" & a=$!
run python3 scripts/shorts_boed.py fit > "$O/elements.txt" & b=$!
(cd packages/pipeline && run .venv/bin/python -m audience.long_reach --data "$D") > "$O/long.txt" & c=$!
(cd packages/pipeline && run .venv/bin/python -m audience.decide --data "$D" --release "$REL" --seed 1 --out "$O/next.md") & d=$!
for p in $a $b $c $d; do wait $p || echo "失敗した計算があります (PID $p)"; done
wc -l "$O"/*
```

`inputs.txt` に、計算した時刻、コードの版、使った最後の記録が残る。乱数の種は固定なので、記録とコードと要素の表が同じなら、同じ答えになる。失敗した計算があれば、その出力は使わない。

## 3. 読む

4 つの問いに、この順で答える。

**どの動画が伸びたか** → `ranks.txt`

- 公開 48 時間後の再生回数で比べる。SR は 10,000 回以上、R は 5,000 回以上、HN は 2,000 回以上、N はそれ未満。
- 「48 時間の値がまだ無い回」は途中の値なので、順位を付けない。
- 100 回未満は、題材が弱いのではなく、配信されなかったと読む。

**何が効いていそうか** → `elements.txt`

- 1 行目の「要素あり」が「要素なし」より 0 に近いことを確かめる。逆なら、要素で説明するのをやめ、そう報告する。
- 幅の下の端が 1 倍より上なら「伸ばす側らしい」、上の端が 1 倍より下なら「抑える側らしい」。幅が 1 倍をまたぐ要素は「まだ分からない」。
- 3 本以下の要素は、値が大きくても結論にしない。
- 前の回の `elements.txt` と比べ、動いた要素だけを書く。

**長編は、見せてもらえていないのか、押されていないのか、すぐ離れたのか** → `long.txt`

- 表示回数が少ない: 配信の問題。題やサムネイルの良し悪しは、まだ言えない。
- 表示が 500 回以上で、クリック率の幅の上の端が目標より下: 題とサムネイルを直す候補。
- クリック率は足りているのに、冒頭 30 秒の維持率か平均視聴時間が目標より下: 冒頭を直す候補。
- 流入元ごとに読む。全体のクリック率は、関連動画の割合が増えるだけで下がる。目標は `tmp/.cache/badm/kpi.md` にある。

**次に何を作ると良いか** → `next.md`

- 「次に作る Shorts の型」は、前進 (伸びる見込み) と学び (結果が次の選択を変える価値) の和で並ぶ。学びの大きい型は、当たるという意味ではない。
- 「どれだけ確かか」を必ず一緒に写す。最良の確率が 50% に届かない長編は、「1 位」と言い切らない。

## 4. 間違えやすい読み方

- 要素の力は、一緒に出た傾向で、原因ではない。「道すじ」と「鉄道」は同じ動画に付くことが多く、分けきれていない。
- 1 本の大当たりから、題材全体の強さを決めない。
- 公開からの時間が違う再生回数を比べない。
- 記録なしと 0 は違う。記録なしを 0 と書かない。
- Studio の登録者の内訳は一部しか出ない。動画ごとの登録の合計は、チャンネルの登録者数に届かない。

## 5. 報告の形

`$O/report.md` に、次の形で書く。A4 で 1 枚まで。

```markdown
# BADM から分かったこと (日時、使った最後の記録)

## 新しく分かったこと (3 つまで)
- 言えること / 根拠の数字と、その出どころのファイル / 確かさ: 高い・ふつう・低い

## 前の回から変わった見方
- 要素や型の名前: 前の値 → いまの値。変わった理由として考えられる動画

## まだ分からないこと
- 分からないこと / あと何が何本あれば分かるか

## 次に変えることの提案 (1 つ)
- 変えること / 結果がどうなったら、この見方を捨てるか

## 記録の問題
- 要素の無い動画、おかしい値、欠けている記録
```

確かさは、「高い」は幅が 1 倍や目標をまたがず、隠した日の試験でも要素ありが勝っているとき。「ふつう」は幅はまたがないが、本数が 10 本未満のとき。ほかは「低い」とする。

## 過去の時点でやり直す

日次の報告と長編の表は、`--as-of` より後の記録を除いて計算できる。`shorts_rank.py`、`shorts_boed.py`、`audience.decide` は、いまの記録だけで計算する。

```sh
cd packages/pipeline
.venv/bin/python -m audience.long_reach --data ../../tmp/.cache/badm --as-of 2026-12-27T21:00:00+09:00
.venv/bin/python -m audience.badm --data ../../tmp/.cache/badm --as-of 2026-12-27T21:00:00+09:00 --seed 0
```
