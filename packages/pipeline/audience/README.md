# audience: BADM (Bayesian Audience Discovery Model)

再生数、高評価、登録を、最終目的ではなく、潜在需要を推定するための観測として扱う。目的は、長編の総再生時間 4,000 時間と登録者 1,000 人の両方に、できるだけ早く届くことである。考え方はお嬢様の構想メモ (BADM) による。ここに実装したのは、その第 1 段の共役分布による日次の更新である。

## 第 1 段でできること

- 率の事後分布を、動画ごと、タグごと、形式 (長編と Shorts) ごとに出す。
  - Beta-Binomial を使う率: 長編のクリック率 (分母はインプレッション)、Shorts のスワイプされずに見られた割合 (分母は再生)。
  - Gamma-Poisson を使う率: 高評価率とコメント率 (分母は、長編は再生、Shorts はスワイプされずに見た人)、登録率 (分母は再生)、Shorts から長編への流入率 (分母は、その長編を元にした Shorts の再生)。
- 公開から 1 時間たっても 10 回未満の Short は「未配信」とする。推薦がまだ配っていないだけと見なし、人の反応の率から外す。
- Shorts を公開日 (JST) ごとに公開の順に並べ、何本目まで配信されたかを出す。1 日の推薦予算の仮説を確かめるためである。
- 目標までのペースを出す。期限が 30 日、180 日、365 日のとき、1 日に要る長編の再生、再生時間、登録者を出す。
- 企画の候補を Thompson sampling で並べる。目標への寄与は、再生時間と登録者のうち遅れているほうを重く数える。
  - 長編で試していないタグは、事前分布ではなく、長編全体をまとめた事後分布を借りる。

## まだ入っていないもの

- 推薦の露出の負の二項モデル、未配信の確率 Z の推定、階層モデルの係数。
- 題、サムネ、尺の効果。
- 視聴時間の分布。いまは長編の加重平均を使っている。

## データの置き場と形

リポジトリは公開なので、Studio の数字は git に入れない。置き場は `tmp/.cache/badm/` (無視される) とする。

- `videos.json`: 動画の一覧。
  - 項目は `id`、`format` (`long` か `short`)、`published_at` (ISO 8601、時差つき)、`duration_s`、`tags`、`title`。
  - Shorts には、元の長編の `source_long` も書く。
- `snapshots/<YYYY-MM-DDTHHMM>.json`: Studio を読んだ 1 回分。
  - 形は `{taken_at, channel: {subscribers, watch_hours_12m}, videos: {id: {...}}}`。
  - 値はどれも公開からの累積である。
  - 長編の値: `views`、`impressions`、`ctr`、`avg_view_s`、`likes`、`comments`、`subs_gained`、`from_shorts`。
  - Shorts の値: `views`、`stayed_rate`、`avg_view_s`、`likes`、`comments`、`subs_gained`。
  - Studio に出なかった値は書かない。0 と書くと、0 件の観測として数えてしまう。
- `candidates.json`: 企画の候補。項目は `slug`、`format`、`tags`。

事後分布は、事前分布に最新の累積値を足したものである。これは日ごとの差分で更新するのと同じで、同じ再生を二度数えない。Studio で値が訂正されたら、新しい値に置き換わるだけである。

## タグ

構想メモの分類に、`visual3d` を足して使う。

- `transport` (鉄道、交通)
- `city` (都市、建築)
- `history` (歴史、文化)
- `nature` (自然地理)
- `anomaly` (異常、矛盾)
- `human` (人間による地理の制約の克服)
- `myth` (常識を覆す事実)
- `thought` (思考実験)
- `quantitative` (定量的な発見)
- `visual3d` (3D の仕掛け)

## 毎日の流れ

1. Studio が見られるエージェントが、上の形で `snapshots/` に 1 ファイルを足す。
2. 新しく公開した動画を `videos.json` に、新しい企画を `candidates.json` に足す。
3. 報告を書き出す。

```
cd packages/pipeline
python3 -m audience.badm --data ../../tmp/.cache/badm --out ../../tmp/.cache/badm/report-$(date +%Y%m%d).md
```
